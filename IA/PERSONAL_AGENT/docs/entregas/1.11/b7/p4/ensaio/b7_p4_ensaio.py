"""Ensaio [C] dos comandos do roteiro (plano 1.11-b7, P4; C012, P4.3), numa cópia `git archive HEAD`.

Um `pwsh -NoProfile -Command -` faz o papel do `pwsh` do operador: cada comando chega como uma linha digitada e vai para
o Get-History dele. Porta de teste 8599; `.env` fictício (DSN em loopback sem listener, sem credencial, sem
ORACLE_SANDBOX); sem VPN e sem MODELO. O pwsh começa com o ambiente real (L1); o LOCALAPPDATA muda só dentro dele, e o
`streamlit` do roteiro é uma função que chama o Python pelo caminho completo (sys.executable).
Sequência: lançador -> subida -> sessão com o k do arquivo (e a linha do AJ13) -> recarga sem k -> parada pelo (2) do
aborto do 9b -> arquivo e variável apagados e conferidos -> nova conexão recusada (servidor parado; nova subida sem o
lançador; nova subida com o lançador: k antigo recusado, k novo aceito) -> parada e limpeza -> histórico.
O valor do token só fica na memória deste processo; nenhuma saída o grava. Uso: python -I b7_p4_ensaio.py <raiz> <pasta>"""
import asyncio
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import threading
import time
import urllib.request
from pathlib import Path

import websockets
from streamlit.proto.BackMsg_pb2 import BackMsg
from streamlit.proto.ForwardMsg_pb2 import ForwardMsg

RAIZ, PASTA = Path(sys.argv[1]), Path(sys.argv[2])
PORTA = 8599
ORIGEM = f"http://127.0.0.1:{PORTA}"
if PASTA.exists():
    shutil.rmtree(PASTA)
COPIA, LAD, LOGDIR, SAIDA = PASTA / "copia", PASTA / "localappdata", PASTA / "logdir", PASTA / "saida"
for p in (COPIA, LAD, LOGDIR, SAIDA):
    p.mkdir(parents=True)
ARQ = LAD / "AgentDBA" / "run" / "web_entrada.url"
HIST_PSRL = SAIDA / "ConsoleHost_history.txt"
r = {}

tar = subprocess.run(["git", "archive", "HEAD"], cwd=RAIZ, capture_output=True, check=True).stdout
with tarfile.open(fileobj=io.BytesIO(tar)) as t:
    t.extractall(COPIA, filter="data")
r["base"] = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=RAIZ, capture_output=True, text=True).stdout.strip()
(COPIA / ".env").write_text(f"ORACLE_DSN=127.0.0.1:1/NADA_B7\nAGENTDBA_LOG_DIR={LOGDIR}\n", encoding="utf-8")

env = {k: v for k, v in os.environ.items()
       if k.upper() not in ("ORACLE_SANDBOX", "AGENTDBA_WEB_TOKEN") and not k.upper().startswith("STREAMLIT_")
       and not k.upper().startswith(("ORACLE_", "EMAIL_", "GEMINI_", "OPS_KILL_"))}
env["PYTHONDONTWRITEBYTECODE"] = "1"

# ---- pwsh do ensaio ----------------------------------------------------------------------------------------------
ps = subprocess.Popen([shutil.which("pwsh"), "-NoProfile", "-NoLogo", "-Command", "-"], cwd=COPIA, env=env,
                      stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                      encoding="utf-8", errors="replace")
saida_ps = []
threading.Thread(target=lambda: [saida_ps.append(l.rstrip("\n")) for l in ps.stdout], daemon=True).start()
n_marca = [0]


def digita(linha):
    ps.stdin.write(linha + "\n")
    ps.stdin.flush()


def espera_marca(limite=120):
    n_marca[0] += 1
    marca = f"MARCA_ENSAIO_{n_marca[0]}"
    digita(f"Write-Output '{marca}'")
    fim = time.time() + limite
    while time.time() < fim:
        if marca in saida_ps:
            return saida_ps[saida_ps.index(marca) - 3:saida_ps.index(marca)]
        time.sleep(0.3)
    raise RuntimeError(f"sem {marca}")


def saude(limite=150):
    fim = time.time() + limite
    while time.time() < fim:
        try:
            with urllib.request.urlopen(f"{ORIGEM}/_stcore/health", timeout=2) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(1)
    return False


async def _sessao(query, limite=120):
    textos = []
    async with websockets.connect(f"ws://127.0.0.1:{PORTA}/_stcore/stream", origin=ORIGEM,
                                  subprotocols=["streamlit", "xsrfensaio"], max_size=None, open_timeout=30) as ws:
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
            if fm.HasField("delta"):
                textos.append(str(fm.delta))
            if fm.HasField("script_finished"):
                break
    corpo = "\n".join(textos)
    return {"app": "Agente DBA Local" in corpo, "recusa": "Entrada da Web recusada" in corpo,
            "aj13": "Log de aprova" in corpo}


def sessao(query):
    try:
        return asyncio.run(_sessao(query))
    except OSError as e:
        return {"conexao_recusada": True, "erro": type(e).__name__}


def k_do_arquivo():
    return re.search(r"\?k=([A-Za-z0-9_-]{43})", ARQ.read_text(encoding="ascii")).group(1)


def parar_pelo_dono_do_listener():
    """(2) do aborto do 9b: o dono do listener, conferido pela linha de comando, e Stop-Process; depois sem listener."""
    cmd = (f"$c = Get-NetTCPConnection -State Listen -LocalPort {PORTA} -ErrorAction Stop; "
           "foreach ($id in ($c.OwningProcess | Sort-Object -Unique)) { "
           "$p = Get-CimInstance Win32_Process -Filter \"ProcessId = $id\"; "
           "if ($p.Name -eq 'python.exe' -and $p.CommandLine -match 'app\\.py') { Stop-Process -Id $id; 'parado' } "
           "else { 'OUTRO PROCESSO: nao parado' } }; Start-Sleep -Seconds 2; "
           f"$e = $null; Get-NetTCPConnection -State Listen -LocalPort {PORTA} -ErrorAction SilentlyContinue "
           "-ErrorVariable e; 'categoria=' + ($e.CategoryInfo.Category -join ',')")
    out = subprocess.run([shutil.which("pwsh"), "-NoProfile", "-NonInteractive", "-Command", cmd], env=env,
                         capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    return [l for l in out.splitlines() if l.strip()]


SUBIDA = "streamlit run app.py --server.address 127.0.0.1 --server.port 8599"
tokens = []
try:
    # Preparação do ensaio (fora do roteiro): LOCALAPPDATA de scratch e o `streamlit` pelo Python de caminho completo.
    digita(f"$env:LOCALAPPDATA = '{LAD}'")
    digita(f"function streamlit {{ & '{sys.executable}' -m streamlit @args }}")
    digita(f"try {{ Set-PSReadLineOption -HistorySavePath '{HIST_PSRL}' -HistorySaveStyle SaveIncrementally; "
           "'psreadline=ok' } catch { 'psreadline=' + $_.Exception.GetType().Name }")
    r["preparacao"] = espera_marca()

    # (1) lançador e (2) subida, no mesmo pwsh
    digita(r". .\tools\preparar_entrada_web.ps1")
    r["lancador_saida"] = espera_marca()[-1:]
    digita(f"{SUBIDA} > j9_web_stdout.txt")
    r["1_servidor_de_pe"] = saude()
    tokens.append(k_do_arquivo())
    # (3) abertura pelo arquivo, (4) linha do AJ13; recarga sem k
    r["3_sessao_com_k_do_arquivo"] = sessao(f"k={tokens[0]}")
    r["3_recarga_sem_k"] = sessao("")
    # (5) parada
    r["5_parada"] = parar_pelo_dono_do_listener()
    r["5_antes_da_remocao"] = espera_marca()
    digita("Test-Path Env:AGENTDBA_WEB_TOKEN")
    r["5_variavel_no_pwsh_antes_do_remove"] = espera_marca()[-1:]
    digita(r'Remove-Item -LiteralPath "$env:LOCALAPPDATA\AgentDBA\run\web_entrada.url"')
    digita("Remove-Item Env:AGENTDBA_WEB_TOKEN")
    digita(r'Test-Path -LiteralPath "$env:LOCALAPPDATA\AgentDBA\run\web_entrada.url"')
    digita("Test-Path Env:AGENTDBA_WEB_TOKEN")
    r["5_conferencias_arquivo_e_variavel"] = espera_marca()[-2:]
    # nova conexão: (a) servidor parado
    r["6a_conexao_com_servidor_parado"] = sessao(f"k={tokens[0]}")
    # (b) nova subida sem o lançador, no mesmo pwsh: toda sessão para, inclusive com o k antigo
    digita(f"{SUBIDA} > j9_web_stdout_2.txt")
    r["6b_servidor_de_pe"] = saude()
    r["6b_k_antigo_sem_lancador"] = sessao(f"k={tokens[0]}")
    r["6b_parada"] = parar_pelo_dono_do_listener()
    espera_marca()
    # (c) nova subida com o lançador: token novo; k antigo recusado, k novo aceito
    digita(r". .\tools\preparar_entrada_web.ps1")
    espera_marca()
    digita(f"{SUBIDA} > j9_web_stdout_3.txt")
    r["6c_servidor_de_pe"] = saude()
    tokens.append(k_do_arquivo())
    r["6c_token_novo_diferente"] = tokens[0] != tokens[1]
    r["6c_k_antigo"] = sessao(f"k={tokens[0]}")
    r["6c_k_novo_do_arquivo"] = sessao(f"k={tokens[1]}")
    r["6c_parada"] = parar_pelo_dono_do_listener()
    espera_marca()
    digita(r'Remove-Item -LiteralPath "$env:LOCALAPPDATA\AgentDBA\run\web_entrada.url"')
    digita("Remove-Item Env:AGENTDBA_WEB_TOKEN")
    digita(r'(Test-Path -LiteralPath "$env:LOCALAPPDATA\AgentDBA\run\web_entrada.url"), (Test-Path Env:AGENTDBA_WEB_TOKEN) -join ","')
    r["6c_conferencias_finais"] = espera_marca()[-1:]
    # Histórico: Get-History do pwsh do ensaio e o arquivo do PSReadLine desta sessão (scratch), alimentado pelas
    # mesmas linhas via AddToHistory, porque com o stdin redirecionado o PSReadLine não lê o que se digita.
    digita(f"(Get-History).CommandLine | Set-Content -LiteralPath '{SAIDA / 'get_history.txt'}' -Encoding utf8")
    digita("try { foreach ($h in Get-History) { [Microsoft.PowerShell.PSConsoleReadLine]::AddToHistory($h.CommandLine) }; "
           "'addtohistory=ok' } catch { 'addtohistory=' + $_.Exception.GetType().Name }")
    r["historico"] = espera_marca()[-1:]
    digita("exit")
    ps.wait(timeout=60)
finally:
    if ps.poll() is None:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(ps.pid)], capture_output=True)

time.sleep(1)
(SAIDA / "pwsh_saida.txt").write_text("\n".join(saida_ps) + "\n", encoding="utf-8")
for nome in ("j9_web_stdout.txt", "j9_web_stdout_2.txt", "j9_web_stdout_3.txt"):
    if (COPIA / nome).exists():
        shutil.copyfile(COPIA / nome, SAIDA / nome)
alvos = [p for p in SAIDA.iterdir() if p.is_file()] + [p for p in LOGDIR.rglob("*") if p.is_file()] + \
        [p for p in (COPIA / "auditoria_oracle.log", COPIA / "data" / "logs" / "auditoria_oracle.log") if p.exists()]
r["arquivos_varridos"] = sorted(str(p.relative_to(PASTA)) for p in alvos)
r["token_em_algum_arquivo"] = [str(p.relative_to(PASTA)) for p in alvos
                               if any(t.encode() in p.read_bytes() for t in tokens)]
r["psreadline_historico_existe"] = HIST_PSRL.exists()
r["get_history_linhas"] = len((SAIDA / "get_history.txt").read_text(encoding="utf-8-sig").splitlines()) \
    if (SAIDA / "get_history.txt").exists() else None
r["tokens_lidos"] = len(tokens)
tokens.clear()
(COPIA / ".env").unlink()
(SAIDA / "resultado.json").write_text(json.dumps(r, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(r, indent=1, ensure_ascii=False))
