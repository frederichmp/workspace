"""P2 do plano 1.11-b13-b15-b16 (B13, a e b; C017, A6): o Streamlit 1.67 recusa o handshake por Origin?

Cópia `git archive <base>` no scratchpad, servidor em 127.0.0.1:8599, interpretador sys.executable (INC1 do B7),
.env fictício (sem credencial, sem ORACLE_SANDBOX), sem lançador nem token: a checagem do B7 para toda sessão
(falha fechado), e a sonda mede só o handshake, o new_session e se o app.py rodou.
Instrumentação declarada, só na cópia: a 1ª linha do app.py da cópia acrescenta uma linha a MARCA_EXEC.txt a cada
execução do script (os imports das linhas 9-32 vêm logo depois).
Matriz: 3 configurações x 6 origens (3 hostis da loopback, 2 do operador, 1 fora da loopback como controle do harness).
Nada imprime caminho: o main_script_path vira booleano (presente ou não).
Uso: python -I b13_p2_sonda_origin.py <raiz> <pasta_trabalho> <base>"""
import asyncio
import io
import json
import os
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

RAIZ, TRAB, BASE = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
COPIA, SAIDA = TRAB / "copia", TRAB / "saida"
PORTA = 8599
if TRAB.exists():
    shutil.rmtree(TRAB)
COPIA.mkdir(parents=True)
SAIDA.mkdir()
tar = subprocess.run(["git", "archive", BASE], cwd=RAIZ, capture_output=True, check=True).stdout
with tarfile.open(fileobj=io.BytesIO(tar)) as t:
    t.extractall(COPIA, filter="data")
assert not (COPIA / ".env").exists()
(COPIA / ".env").write_text("ORACLE_DSN=127.0.0.1:1/NADA_B13\nMODEL_NAME=sentinela-b13\nAGENT_NAME=sentinela-b13\n",
                            encoding="utf-8")
MARCA = COPIA / "MARCA_EXEC.txt"
app = (COPIA / "app.py").read_text(encoding="utf-8")
instr = ("import pathlib as _b13p; _b13p.Path(__file__).with_name('MARCA_EXEC.txt').open('a').write('x\\n')  "
         "# instrumentação da sonda B13 (só na cópia)\n")
(COPIA / "app.py").write_text(instr + app, encoding="utf-8")
PRODUCAO = (COPIA / ".streamlit" / "config.toml").read_text(encoding="utf-8")
CONFIGS = {
    "c1_producao": PRODUCAO,
    "c2_cors_8599": ('[server]\naddress = "127.0.0.1"\nheadless = true\nenableCORS = true\n'
                     'corsAllowedOrigins = ["http://127.0.0.1:8599", "http://localhost:8599"]\n'
                     'enableXsrfProtection = true\nenableAgentApi = false\n\n[browser]\ngatherUsageStats = false\n'),
    "c3_cors_8599_hosts_8599": ('[server]\naddress = "127.0.0.1"\nheadless = true\nenableCORS = true\n'
                                'corsAllowedOrigins = ["http://127.0.0.1:8599", "http://localhost:8599"]\n'
                                'allowedHosts = ["127.0.0.1:8599", "localhost:8599"]\n'
                                'enableXsrfProtection = true\nenableAgentApi = false\n\n[browser]\n'
                                'gatherUsageStats = false\n'),
}
ORIGENS = [
    ("hostil", "http://localhost:9999"), ("hostil", "http://127.0.0.1:9999"), ("hostil", "http://0.0.0.0:9999"),
    ("operador", "http://127.0.0.1:8599"), ("operador", "http://localhost:8599"),
    ("controle_harness", "http://example.invalid"),
]


def env_base():
    env = {k: v for k, v in os.environ.items()
           if k.upper() not in ("ORACLE_SANDBOX", "AGENTDBA_WEB_TOKEN") and not k.upper().startswith(
               ("STREAMLIT_", "ORACLE_", "EMAIL_", "GEMINI_", "OPS_KILL_"))}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def saude(limite=120):
    fim = time.time() + limite
    while time.time() < fim:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORTA}/_stcore/health", timeout=2) as r:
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


def marcas():
    return len(MARCA.read_text().splitlines()) if MARCA.exists() else 0


async def tentar(origin, limite=60):
    r = {"aceito": False, "new_session": False, "main_script_path_presente": False, "erro": None}
    try:
        async with websockets.connect(f"ws://127.0.0.1:{PORTA}/_stcore/stream", origin=origin,
                                      subprotocols=["streamlit", "xsrfsonda"], max_size=None,
                                      open_timeout=30) as ws:
            r["aceito"] = True
            msg = BackMsg()
            msg.rerun_script.query_string = ""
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
                    r["new_session"] = True
                    r["main_script_path_presente"] = bool(fm.new_session.main_script_path)
                if fm.HasField("script_finished"):
                    break
    except Exception as exc:  # recusa do handshake ou queda
        r["erro"] = type(exc).__name__ + (f" {exc.response.status_code}" if getattr(exc, "response", None) else "")
    return r


resultado = {"base": BASE, "porta": PORTA, "matriz": {}}
for nome, toml in CONFIGS.items():
    (COPIA / ".streamlit" / "config.toml").write_text(toml, encoding="utf-8")
    with open(SAIDA / f"{nome}_stdout.txt", "wb") as so, open(SAIDA / f"{nome}_stderr.txt", "wb") as se:
        proc = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "app.py", "--server.address", "127.0.0.1",
                                 "--server.port", str(PORTA)], cwd=COPIA, env=env_base(), stdout=so, stderr=se)
        try:
            linha = {"servidor_de_pe": saude()}
            for papel, origin in ORIGENS:
                antes = marcas()
                r = asyncio.run(tentar(origin))
                time.sleep(2)
                r["app_rodou"] = marcas() > antes
                r["papel"] = papel
                linha[origin] = r
                print(nome, origin, r, flush=True)
        finally:
            matar(proc)
    resultado["matriz"][nome] = linha
(COPIA / ".env").unlink()
(SAIDA / "resultado.json").write_text(json.dumps(resultado, indent=1, ensure_ascii=False), encoding="utf-8")
print("FIM")
