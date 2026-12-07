"""E1.7 do plano 1.11-b7: com a aba do operador (A) ainda conectada, outra conexão (C, Origin hostil) apresenta
o id de A. Registra: (1) se A é desconectada; (2) o que C recebe ANTES de mandar o 1º rerun_script; (3) o que C
recebe depois do rerun. Uso: python -I sonda_e17.py <pasta_p1>. Sem LOCALAPPDATA trocado; interpretador por
sys.executable; token de teste gerado aqui e passado só no ambiente do servidor de teste (127.0.0.1:8599)."""
import asyncio
import json
import os
import secrets
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import websockets
from streamlit.proto.BackMsg_pb2 import BackMsg
from streamlit.proto.ForwardMsg_pb2 import ForwardMsg

P1 = Path(sys.argv[1])
SONDA = P1 / "sonda"
SAIDA = P1 / "saida_e17"
SAIDA.mkdir(exist_ok=True)
TOKEN = secrets.token_urlsafe(32)
env = {k: v for k, v in os.environ.items()
       if k.upper() not in ("ORACLE_SANDBOX",) and not k.upper().startswith("STREAMLIT_")}
env["AGENTDBA_WEB_TOKEN"] = TOKEN
env["PYTHONDONTWRITEBYTECODE"] = "1"


def tipos(fm):
    return [f.name for f, _ in fm.ListFields() if f.name not in ("hash", "metadata")]


async def ler(ws, segundos):
    msgs = []
    fim = time.time() + segundos
    while time.time() < fim:
        try:
            dados = await asyncio.wait_for(ws.recv(), timeout=max(0.2, fim - time.time()))
        except asyncio.TimeoutError:
            break
        except websockets.ConnectionClosed as exc:
            msgs.append({"fechada": True, "codigo": exc.rcvd.code if exc.rcvd else None})
            break
        fm = ForwardMsg()
        fm.ParseFromString(dados)
        item = {"tipos": tipos(fm)}
        if fm.HasField("new_session"):
            item["session_id"] = fm.new_session.initialize.session_id
        if fm.HasField("delta"):
            item["tem_texto_aut"] = "ESTADO_AUT" in str(fm.delta)
        msgs.append(item)
    return msgs


async def rerun(ws, query):
    m = BackMsg()
    m.rerun_script.query_string = query
    await ws.send(m.SerializeToString())


async def principal():
    r = {}
    url = "ws://127.0.0.1:8599/_stcore/stream"
    async with websockets.connect(url, origin="http://127.0.0.1:8599", subprotocols=["streamlit", "xsrfsonda"],
                                  max_size=None) as a:
        await rerun(a, f"k={TOKEN}")
        msgs_a = await ler(a, 20)
        sid_a = next((m["session_id"] for m in msgs_a if "session_id" in m), None)
        r["A_autenticou"] = any(m.get("tem_texto_aut") for m in msgs_a)
        async with websockets.connect(url, origin="http://localhost:9999",
                                      subprotocols=["streamlit", "xsrfsonda", sid_a], max_size=None) as c:
            antes = await ler(c, 8)
            r["C_antes_do_rerun"] = [{k: v for k, v in m.items() if k != "session_id"} | (
                {"session_id_igual_A": m["session_id"] == sid_a} if "session_id" in m else {}) for m in antes]
            r["C_antes_tem_delta"] = any("delta" in m.get("tipos", []) for m in antes)
            r["C_antes_tem_texto_aut"] = any(m.get("tem_texto_aut") for m in antes)
            msgs_a2 = await ler(a, 3)
            r["A_depois_da_retomada"] = msgs_a2
            r["A_foi_desconectada"] = any(m.get("fechada") for m in msgs_a2) or a.state.name != "OPEN"
            await rerun(c, "")
            depois = await ler(c, 20)
            r["C_depois_do_rerun_tem_texto_aut"] = any(m.get("tem_texto_aut") for m in depois)
            r["C_session_id_igual_A"] = any(m.get("session_id") == sid_a for m in antes + depois)
    return r


with open(SAIDA / "stdout.txt", "wb") as so, open(SAIDA / "stderr.txt", "wb") as se:
    proc = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "sonda_app.py", "--server.address",
                             "127.0.0.1", "--server.port", "8599"], cwd=SONDA, env=env, stdout=so, stderr=se)
    try:
        fim = time.time() + 120
        while time.time() < fim:
            try:
                with urllib.request.urlopen("http://127.0.0.1:8599/_stcore/health", timeout=2) as resp:
                    if resp.status == 200:
                        break
            except Exception:
                time.sleep(1)
        resultado = asyncio.run(principal())
    finally:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)
        proc.wait(timeout=30)
saidas = (SAIDA / "stdout.txt").read_bytes() + (SAIDA / "stderr.txt").read_bytes()
resultado["token_no_stdout_ou_stderr"] = TOKEN.encode() in saidas
resultado["aviso_reconnecting_no_log"] = b"already connected" in saidas
(SAIDA / "resultado_e17.json").write_text(json.dumps(resultado, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(resultado, indent=1, ensure_ascii=False))
