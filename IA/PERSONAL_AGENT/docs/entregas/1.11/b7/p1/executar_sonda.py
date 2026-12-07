"""Executor das sondas do P1 do plano 1.11-b7. Uso: python -I executar_sonda.py <pasta_p1> <caminho_lancador_no_repo>

Parte A (lançador, H1, H2): pwsh faz dot-source do lançador provisório (caminho real do repositório, sem
-ExecutionPolicy) e sobe o sonda_app.py em 127.0.0.1:8599. Parte B (H3): sobe o app.py da cópia de 39bab8a em
127.0.0.1:8598, com .env fictício (DSN em loopback sem listener; sem credencial; sem ORACLE_SANDBOX).
Nada imprime o token: o resultado só traz booleanos, ids comparados e nomes.
"""
import asyncio
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
import uuid
from pathlib import Path

import websockets
from streamlit.proto.BackMsg_pb2 import BackMsg
from streamlit.proto.ForwardMsg_pb2 import ForwardMsg

P1 = Path(sys.argv[1])
LANCADOR = Path(sys.argv[2])
SONDA = P1 / "sonda"
COPIA = P1 / "copia"
LOCALAPP = P1 / "localappdata"
LOGDIR = P1 / "logdir"
SAIDA = P1 / "saida"
SAIDA.mkdir(exist_ok=True)
resultado = {}


def env_base():
    env = {k: v for k, v in os.environ.items() if k.upper() not in ("ORACLE_SANDBOX", "AGENTDBA_WEB_TOKEN")}
    env = {k: v for k, v in env.items() if not k.upper().startswith("STREAMLIT_")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def saude(porta, limite=120):
    fim = time.time() + limite
    while time.time() < fim:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{porta}/_stcore/health", timeout=2) as r:
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(1)
    return False


def get(porta, caminho):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{porta}{caminho}", timeout=10) as r:
            return r.status
    except Exception as exc:
        return type(exc).__name__


def matar(proc):
    subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)
    try:
        proc.wait(timeout=30)
    except Exception:
        pass


async def sessao(porta, origin, query, existente=None, limite=90):
    protos = ["streamlit", "xsrfsonda"] + ([existente] if existente else [])
    textos, sid = [], None
    async with websockets.connect(f"ws://127.0.0.1:{porta}/_stcore/stream", origin=origin,
                                  subprotocols=protos, max_size=None, open_timeout=30) as ws:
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
    return sid, ("ESTADO_AUT" in corpo), ("ESTADO_NAO" in corpo), corpo


# ---------- Parte A: lançador, H1 e H2 ----------
shutil.copy(COPIA / ".streamlit" / "config.toml", SONDA / ".streamlit_config_copia.toml")
(SONDA / ".streamlit").mkdir(exist_ok=True)
shutil.copy(COPIA / ".streamlit" / "config.toml", SONDA / ".streamlit" / "config.toml")
arquivo = LOCALAPP / "AgentDBA" / "run" / "web_entrada.url"
resultado["A_arquivo_antes_do_lancador"] = arquivo.exists()
envA = env_base()
envA["LOCALAPPDATA"] = str(LOCALAPP)
# Interpretador pelo caminho completo: com LOCALAPPDATA trocado, o alias `python` do Python Install Manager
# não acha o runtime e baixa outro (incidente da 1ª tentativa do P1, reparado com `py install --refresh`).
cmdA = (f". '{LANCADOR}'; "
        f"& '{sys.executable}' -m streamlit run sonda_app.py --server.address 127.0.0.1 --server.port 8599")
with open(SAIDA / "A_stdout.txt", "wb") as so, open(SAIDA / "A_stderr.txt", "wb") as se:
    procA = subprocess.Popen(["pwsh", "-NoProfile", "-Command", cmdA], cwd=SONDA, env=envA, stdout=so, stderr=se)
    try:
        resultado["A_servidor_de_pe"] = saude(8599)
        resultado["A_arquivo_existe_antes_da_1a_sessao"] = arquivo.exists()
        linhas = arquivo.read_text(encoding="ascii").splitlines() if arquivo.exists() else []
        resultado["A_formato_arquivo"] = (len(linhas) == 2 and linhas[0] == "[InternetShortcut]"
                                          and linhas[1].startswith("URL=http://127.0.0.1:8501/?k="))
        tok = linhas[1].split("?k=", 1)[1] if resultado["A_formato_arquivo"] else ""
        resultado["A_token_43_chars"] = len(tok) == 43
        reg = SONDA / "sonda_registro.jsonl"
        if reg.exists():
            reg.unlink()
        sa, aut_a, nao_a, _ = asyncio.run(sessao(8599, "http://127.0.0.1:8599", f"k={tok}"))
        resultado["A1_sessao_com_k_certo_autentica"] = aut_a and not nao_a
        sb, aut_b, nao_b, _ = asyncio.run(sessao(8599, "http://localhost:9999", "", existente=str(uuid.uuid4())))
        resultado["A2_origin_hostil_conecta"] = sb is not None
        resultado["A2_id_aleatorio_cria_sessao_nova"] = (sb is not None and sb != sa)
        resultado["A2_id_aleatorio_nao_autentica"] = nao_b and not aut_b
        sc, aut_c, nao_c, _ = asyncio.run(sessao(8599, "http://localhost:9999", "", existente=sa))
        resultado["A3_id_da_sessao_autenticada_retoma"] = (sc == sa)
        resultado["A3_retomada_herda_autenticacao"] = aut_c
        sd, aut_d, nao_d, _ = asyncio.run(sessao(8599, "http://localhost:9999", f"k={tok}&k={tok}"))
        resultado["A4_k_repetido_conta_dois"] = None
        regs = [json.loads(x) for x in reg.read_text(encoding="utf-8").splitlines()] if reg.exists() else []
        resultado["A_registros"] = [{k: v for k, v in r.items()} for r in regs]
        resultado["A4_k_repetido_conta_dois"] = any(r["n_k"] == 2 for r in regs)
        resultado["H1_origin_hostil_visivel_em_st_context_headers"] = any(
            r["origin"] == "http://localhost:9999" for r in regs)
        resultado["H1_origin_propria_visivel"] = any(r["origin"] == "http://127.0.0.1:8599" for r in regs)
        resultado["A_token_presente_no_app"] = all(r["token_presente"] for r in regs) if regs else False
    finally:
        matar(procA)
    saidas_a = (SAIDA / "A_stdout.txt").read_bytes() + (SAIDA / "A_stderr.txt").read_bytes()
    resultado["A_token_no_stdout_ou_stderr"] = bool(tok) and tok.encode() in saidas_a
    resultado["A_stdout_traz_caminho_do_arquivo"] = b"Entrada da Web:" in saidas_a
    tok = None

# ---------- Parte B: H3 com o app.py da cópia ----------
(COPIA / ".env").write_text(
    "ORACLE_DSN=127.0.0.1:1/NADA_B7\nMODEL_NAME=sentinela-b7\nAGENT_NAME=sentinela-b7\n"
    f"AGENTDBA_LOG_DIR={LOGDIR}\n", encoding="utf-8")
envB = env_base()
SENT = {"antes": "SENTINELAB7ANTES", "sessao": "SENTINELAB7SESSAO", "depois": "SENTINELAB7DEPOIS"}
with open(SAIDA / "B_stdout.txt", "wb") as so, open(SAIDA / "B_stderr.txt", "wb") as se:
    procB = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "app.py", "--server.address", "127.0.0.1",
                              "--server.port", "8598"], cwd=COPIA, env=envB, stdout=so, stderr=se)
    try:
        resultado["B_servidor_de_pe"] = saude(8598)
        resultado["B_get_antes"] = get(8598, f"/?k={SENT['antes']}")
        sid, _, _, corpo = asyncio.run(sessao(8598, "http://127.0.0.1:8598", f"k={SENT['sessao']}", limite=240))
        resultado["B_sessao_abriu"] = sid is not None
        resultado["B_sessao_renderizou"] = len(corpo) > 0
        resultado["B_get_depois"] = get(8598, f"/?k={SENT['depois']}")
        time.sleep(3)
    finally:
        matar(procB)
alvos = {
    "stdout": SAIDA / "B_stdout.txt",
    "stderr": SAIDA / "B_stderr.txt",
    "auditoria_raiz": COPIA / "auditoria_oracle.log",
    "auditoria_data": COPIA / "data" / "logs" / "auditoria_oracle.log",
}
for p in LOGDIR.rglob("*"):
    if p.is_file():
        alvos["logdir_" + p.name] = p
achados = {}
for nome, p in alvos.items():
    conteudo = p.read_bytes() if p.exists() else b""
    achados[nome] = {k: (v.encode() in conteudo) for k, v in SENT.items()}
    achados[nome]["existe"] = p.exists()
resultado["H3_sentinela_por_destino"] = achados
cfg = subprocess.run([sys.executable, "-m", "streamlit", "config", "show"], cwd=COPIA, env=envB,
                     capture_output=True, text=True, encoding="utf-8", errors="replace")
linhas_cfg = cfg.stdout.splitlines()
for i, l in enumerate(linhas_cfg):
    if l.strip().startswith("gatherUsageStats ="):
        resultado["H3_gatherUsageStats_efetivo"] = l.strip()
    if l.strip().startswith("level =") and any("[logger]" in x for x in linhas_cfg[max(0, i - 40):i]):
        resultado.setdefault("H3_logger_level_efetivo", l.strip())
(COPIA / ".env").unlink()
(SAIDA / "resultado.json").write_text(json.dumps(resultado, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps({k: v for k, v in resultado.items() if k != "A_registros"}, indent=1, ensure_ascii=False))
