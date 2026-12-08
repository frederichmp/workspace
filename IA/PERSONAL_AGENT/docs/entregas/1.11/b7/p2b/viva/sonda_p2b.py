"""Sonda viva do P2'' do plano 1.11-b7 (emenda E2', E2'.5) contra o servidor real, em cópias no scratchpad.

Nova: git archive HEAD (1d76cf8) + app.py do working tree (checagem antes do carga-env).
Antiga (controle negativo): git archive HEAD, app.py de 1d76cf8 (checagem depois do carga-env).
Cada cópia sobe duas vezes, sempre pelo lançador real (dot-source no mesmo pwsh) e pelo comando de subida com porta
de teste. LOCALAPPDATA é trocado só DENTRO do pwsh (o pwsh começa com o ambiente real, L1); o Python é chamado pelo
caminho completo (sys.executable). Nada toca VPN nem MODELO.
- subida "falha": o .env da cópia é um DIRETÓRIO. O carga-env falha fixo ("NaoEArquivoRegular", "reinicie o
  processo") sem nenhuma mudança de código: é a falha injetada do E2'.5 (a) e (b).
- subida "ok": .env fictício válido (DSN em loopback sem listener, sem credencial, sem ORACLE_SANDBOX). A 1ª conexão
  do processo é a hostil: prova se o basicConfig (que cria o auditoria_oracle.log da cópia) rodou para ela.
Uso: python -I sonda_p2b.py <raiz_projeto> <pasta_viva>"""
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
# Nada disto pode chegar a um cliente recusado (E2'.5 a): caminho, traceback, nome de variável, texto da carga.
PROIBIDOS_RECUSADA = ("Users", "AppData", "Temp", "Traceback", 'File "', "RuntimeError", "Carga do .env",
                      "NaoEArquivoRegular", "_ESTADO", "_FALHA", "AGENTDBA", "ORACLE", "LOCALAPPDATA", "app.py")
resultado = {}


def copia(nome, com_app_novo):
    destino = VIVA / nome
    if destino.exists():
        shutil.rmtree(destino)
    destino.mkdir(parents=True)
    tar = subprocess.run(["git", "archive", "HEAD"], cwd=RAIZ, capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(tar)) as t:
        t.extractall(destino, filter="data")
    if com_app_novo:
        shutil.copyfile(RAIZ / "app.py", destino / "app.py")
    return destino


def preparar_env(destino, modo):
    env = destino / ".env"
    if env.is_dir():
        env.rmdir()
    elif env.exists():
        env.unlink()
    for log in (destino / "auditoria_oracle.log", destino / "data" / "logs" / "auditoria_oracle.log"):
        if log.exists():
            log.unlink()
    if modo == "falha":
        env.mkdir()
    else:
        logdir = VIVA / f"logdir_{destino.name}"
        logdir.mkdir(exist_ok=True)
        env.write_text(f"ORACLE_DSN=127.0.0.1:1/NADA_B7\nAGENTDBA_LOG_DIR={logdir}\n", encoding="utf-8")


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


async def sessao(porta, origin, query, limite=120):
    textos, excecoes, caminho_script = [], [], None
    async with websockets.connect(f"ws://127.0.0.1:{porta}/_stcore/stream", origin=origin,
                                  subprotocols=["streamlit", "xsrfsonda"], max_size=None, open_timeout=30) as ws:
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
                caminho_script = fm.new_session.main_script_path or None
            if fm.HasField("delta"):
                textos.append(str(fm.delta))
                if fm.delta.HasField("new_element") and fm.delta.new_element.HasField("exception"):
                    e = fm.delta.new_element.exception
                    excecoes.append({"type": e.type, "message": e.message, "linhas_trace": len(e.stack_trace)})
            if fm.HasField("script_finished"):
                break
    corpo = "\n".join(textos)
    return {"app": MARCA_APP in corpo, "recusa": MARCA_RECUSA in corpo, "excecoes": excecoes,
            "proibidos_no_conteudo": [p for p in PROIBIDOS_RECUSADA if p in corpo],
            "new_session_traz_caminho_do_script": bool(caminho_script)}


def rodar(porta, origin, query):
    return asyncio.run(sessao(porta, origin, query))


def subir(destino, porta, rotulo):
    lad = VIVA / f"localappdata_{rotulo}"
    if lad.exists():
        shutil.rmtree(lad)
    cmd = (f"$env:LOCALAPPDATA = '{lad}'; . '{destino / 'tools' / 'preparar_entrada_web.ps1'}'; "
           f"& '{sys.executable}' -m streamlit run app.py --server.address 127.0.0.1 --server.port {porta}")
    so = open(SAIDA / f"{rotulo}_stdout.txt", "wb")
    se = open(SAIDA / f"{rotulo}_stderr.txt", "wb")
    proc = subprocess.Popen([shutil.which("pwsh"), "-NoProfile", "-NonInteractive", "-Command", cmd], cwd=destino,
                            env=env_base(), stdout=so, stderr=se)
    de_pe = saude(porta)
    arq = lad / "AgentDBA" / "run" / "web_entrada.url"
    token = re.search(r"\?k=([A-Za-z0-9_-]{43})", arq.read_text(encoding="ascii")).group(1)
    return proc, (so, se), de_pe, token


def descer(proc, arquivos):
    matar(proc)
    for f in arquivos:
        f.close()


def logs_de_auditoria(destino):
    return [str(p.relative_to(destino)) for p in (destino / "auditoria_oracle.log",
                                                   destino / "data" / "logs" / "auditoria_oracle.log") if p.exists()]


def tracebacks_no_servidor(rotulo):
    """Tracebacks gravados pelo servidor. Com logger.enableRich, o Streamlit 1.67 imprime no STDOUT (Console do rich);
    sem ele, no stderr (logger streamlit). Conta nos dois."""
    t = (SAIDA / f"{rotulo}_stdout.txt").read_bytes() + (SAIDA / f"{rotulo}_stderr.txt").read_bytes()
    return t.count(b"Traceback (most recent call last)")


def cenario(prefixo, destino, porta_falha, porta_ok):
    r = {}
    # --- subida "falha": .env diretório ---
    preparar_env(destino, "falha")
    rot = f"{prefixo}_falha"
    proc, arqs, de_pe, token = subir(destino, porta_falha, rot)
    try:
        r["falha_servidor_de_pe"] = de_pe
        r["falha_recusada_origin_hostil_sem_k"] = rodar(porta_falha, HOSTIL, "")
        r["falha_recusada_origin_certa_sem_k"] = rodar(porta_falha, f"http://127.0.0.1:{porta_falha}", "")
        time.sleep(2)
        r["falha_tracebacks_no_servidor_depois_das_recusadas"] = tracebacks_no_servidor(rot)
        r["falha_autenticada"] = rodar(porta_falha, f"http://127.0.0.1:{porta_falha}", f"k={token}")
        time.sleep(2)
    finally:
        descer(proc, arqs)
    r["falha_tracebacks_no_servidor_no_fim"] = tracebacks_no_servidor(rot)
    r["falha_token_no_stdout_ou_stderr"] = token.encode() in (
        (SAIDA / f"{rot}_stdout.txt").read_bytes() + (SAIDA / f"{rot}_stderr.txt").read_bytes())
    # --- subida "ok": .env válido, 1ª conexão do processo é a hostil ---
    preparar_env(destino, "ok")
    rot = f"{prefixo}_ok"
    proc, arqs, de_pe, token = subir(destino, porta_ok, rot)
    try:
        r["ok_servidor_de_pe"] = de_pe
        r["ok_logs_antes_de_conexao"] = logs_de_auditoria(destino)
        r["ok_1a_conexao_hostil"] = rodar(porta_ok, HOSTIL, "")
        time.sleep(2)
        r["ok_logs_depois_da_hostil"] = logs_de_auditoria(destino)
        r["ok_tracebacks_no_servidor_depois_da_hostil"] = tracebacks_no_servidor(rot)
        r["ok_autenticada"] = rodar(porta_ok, f"http://127.0.0.1:{porta_ok}", f"k={token}")
        time.sleep(2)
        r["ok_logs_depois_da_autenticada"] = logs_de_auditoria(destino)
    finally:
        descer(proc, arqs)
    r["ok_token_no_stdout_ou_stderr"] = token.encode() in (
        (SAIDA / f"{rot}_stdout.txt").read_bytes() + (SAIDA / f"{rot}_stderr.txt").read_bytes())
    preparar_env(destino, "falha")  # tira o .env fictício válido da cópia
    (destino / ".env").rmdir()
    return r


resultado["nova"] = cenario("nova", copia("copia_nova", True), 8596, 8595)
resultado["antiga_1d76cf8"] = cenario("antiga", copia("copia_antiga", False), 8594, 8593)
(SAIDA / "resultado.json").write_text(json.dumps(resultado, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(resultado, indent=1, ensure_ascii=False))
