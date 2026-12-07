"""Sonda viva do P2' do plano 1.11-b7 (E1.4 e E1.5) contra o servidor real, em cópias no scratchpad.

Nova: git archive HEAD + app.py e lançador do working tree; sobe pelo lançador real (dot-source no mesmo pwsh) e
`streamlit run app.py --server.address 127.0.0.1 --server.port 8598`. LOCALAPPDATA trocado só DENTRO do pwsh (o pwsh é
iniciado com o ambiente real, L1); o Python é chamado pelo caminho completo (sys.executable).
Antiga (controle negativo): git archive HEAD (app.py igual ao de a3b62ad), porta 8597, sem lançador.
.env fictício: DSN em loopback sem listener, sem credencial e sem ORACLE_SANDBOX. Nada toca VPN nem MODELO.
Uso: python -I sonda_p2.py <raiz_projeto> <pasta_viva>"""
import asyncio
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time
import urllib.request
from pathlib import Path

import websockets
from streamlit.proto.BackMsg_pb2 import BackMsg
from streamlit.proto.ForwardMsg_pb2 import ForwardMsg

RAIZ, VIVA = Path(sys.argv[1]), Path(sys.argv[2])
SAIDA = VIVA / "saida"
SAIDA.mkdir(parents=True, exist_ok=True)
HOSTIL = "http://localhost:9999"
MARCA_APP = "Agente DBA Local"
MARCA_RECUSA = "Entrada da Web recusada"
resultado = {}


def copia(nome, incluir):
    destino = VIVA / nome
    if destino.exists():
        shutil.rmtree(destino)
    destino.mkdir(parents=True)
    tar = subprocess.run(["git", "archive", "HEAD"], cwd=RAIZ, capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(tar)) as t:
        t.extractall(destino, filter="data")
    for rel in incluir:
        shutil.copyfile(RAIZ / rel, destino / rel)
    logdir = VIVA / f"logdir_{nome}"
    logdir.mkdir(exist_ok=True)
    (destino / ".env").write_text(f"ORACLE_DSN=127.0.0.1:1/NADA_B7\nAGENTDBA_LOG_DIR={logdir}\n", encoding="utf-8")
    return destino


def env_base():
    env = {k: v for k, v in os.environ.items()
           if k.upper() not in ("ORACLE_SANDBOX", "AGENTDBA_WEB_TOKEN") and not k.upper().startswith("STREAMLIT_")
           and not k.upper().startswith(("ORACLE_", "EMAIL_", "GEMINI_", "OPS_KILL_"))}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def saude(porta, limite=150):
    fim = time.time() + limite
    while time.time() < fim:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{porta}/_stcore/health", timeout=2) as r:
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(1)
    return False


def matar(proc):
    subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)
    try:
        proc.wait(timeout=30)
    except Exception:
        pass


async def sessao(porta, origin, query, existente=None, limite=120):
    protos = ["streamlit", "xsrfsonda"] + ([existente] if existente else [])
    textos, sid = [], None
    async with websockets.connect(f"ws://127.0.0.1:{porta}/_stcore/stream", origin=origin, subprotocols=protos,
                                  max_size=None, open_timeout=30) as ws:
        msg = BackMsg()
        msg.rerun_script.query_string = query
        await ws.send(msg.SerializeToString())
        fim = time.time() + limite
        while time.time() < fim:
            try:
                dados = await asyncio.wait_for(ws.recv(), timeout=max(1, fim - time.time()))
            except asyncio.TimeoutError:
                break
            fm = ForwardMsg()
            fm.ParseFromString(dados)
            if fm.HasField("new_session"):
                sid = fm.new_session.initialize.session_id
            if fm.HasField("delta"):
                textos.append(str(fm.delta))
            if fm.HasField("script_finished"):
                break
    corpo = "\n".join(textos)
    return {"sid": sid, "app": MARCA_APP in corpo, "recusa": MARCA_RECUSA in corpo}


def rodar(porta, origin, query, existente=None):
    return asyncio.run(sessao(porta, origin, query, existente))


# ---------- Nova: lançador + app.py do P2' ----------
nova = copia("copia_nova", ["app.py", "tools/preparar_entrada_web.ps1"])
lad = VIVA / "localappdata"
if lad.exists():
    shutil.rmtree(lad)
arq = lad / "AgentDBA" / "run" / "web_entrada.url"
cmd = (f"$env:LOCALAPPDATA = '{lad}'; . '{nova / 'tools' / 'preparar_entrada_web.ps1'}'; "
       f"& '{sys.executable}' -m streamlit run app.py --server.address 127.0.0.1 --server.port 8598")
with open(SAIDA / "nova_stdout.txt", "wb") as so, open(SAIDA / "nova_stderr.txt", "wb") as se:
    proc = subprocess.Popen([shutil.which("pwsh"), "-NoProfile", "-NonInteractive", "-Command", cmd], cwd=nova,
                            env=env_base(), stdout=so, stderr=se)
    token = None
    try:
        resultado["nova_servidor_de_pe"] = saude(8598)
        token = re.search(r"\?k=([A-Za-z0-9_-]{43})", arq.read_text(encoding="ascii")).group(1)
        a = rodar(8598, "http://127.0.0.1:8598", f"k={token}")
        resultado["N1_k_certo_origin_certa_libera"] = a["app"] and not a["recusa"]
        s = rodar(8598, "http://127.0.0.1:8598", "")
        resultado["N2_sem_k_para"] = s["recusa"] and not s["app"]
        h = rodar(8598, HOSTIL, "", existente=a["sid"])
        resultado["E14_retomada_hostil_mesma_sessao"] = h["sid"] == a["sid"] if h["sid"] else "sem new_session"
        resultado["E14_retomada_hostil_para"] = h["recusa"] and not h["app"]
        hk = rodar(8598, HOSTIL, f"k={token}")
        resultado["N3_hostil_mesmo_com_k_para"] = hk["recusa"] and not hk["app"]
        legit = rodar(8598, "http://127.0.0.1:8598", "", existente=a["sid"])
        resultado["E15_reconexao_legitima_mesma_sessao"] = legit["sid"] == a["sid"] if legit["sid"] else "sem new_session"
        resultado["E15_reconexao_legitima_segue_autenticada"] = legit["app"] and not legit["recusa"]
    finally:
        matar(proc)
saidas = (SAIDA / "nova_stdout.txt").read_bytes() + (SAIDA / "nova_stderr.txt").read_bytes()
resultado["nova_token_no_stdout_ou_stderr"] = bool(token) and token.encode() in saidas
resultado["nova_stdout_traz_caminho"] = b"Entrada da Web:" in saidas
logs = [p for p in (VIVA / "logdir_copia_nova").rglob("*") if p.is_file()] + \
       [p for p in (nova / "auditoria_oracle.log", nova / "data" / "logs" / "auditoria_oracle.log") if p.exists()]
resultado["nova_token_em_log"] = bool(token) and any(token.encode() in p.read_bytes() for p in logs)
token = None

# ---------- Antiga (controle negativo): app.py de HEAD, igual ao de a3b62ad ----------
antiga = copia("copia_antiga", [])
with open(SAIDA / "antiga_stdout.txt", "wb") as so, open(SAIDA / "antiga_stderr.txt", "wb") as se:
    proc = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "app.py", "--server.address", "127.0.0.1",
                             "--server.port", "8597"], cwd=antiga, env=env_base(), stdout=so, stderr=se)
    try:
        resultado["antiga_servidor_de_pe"] = saude(8597)
        a0 = rodar(8597, "http://127.0.0.1:8597", "")
        h0 = rodar(8597, HOSTIL, "", existente=a0["sid"])
        resultado["CN_antiga_retomada_hostil_mesma_sessao"] = h0["sid"] == a0["sid"] if h0["sid"] else "sem new_session"
        resultado["CN_antiga_retomada_hostil_ve_o_app"] = h0["app"] and not h0["recusa"]
    finally:
        matar(proc)
for c in (nova, antiga):
    (c / ".env").unlink()
(SAIDA / "resultado.json").write_text(json.dumps(resultado, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(resultado, indent=1, ensure_ascii=False))
