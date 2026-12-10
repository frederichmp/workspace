"""Fases 2 e 3 (D1/D2, B4, C1, C2a, R-F2-1): a carga do .env nas entradas (src/main.py e app.py).

REGRA DE SEGURANÇA (incidente 01:27): o .env fictício com ORACLE_SANDBOX=1 só é lido DENTRO DE SUBPROCESSO
sem credenciais (nenhuma chave ORACLE_/EMAIL_/GEMINI_ herdada). O processo do pytest nunca tem
ORACLE_SANDBOX alterada. O .env real nunca é lido: no filho, o helper tests/_guarda_env.py redireciona
open/io.open/os.stat de RAIZ/.env para o arquivo fictício e recusa (LeituraEnvRealBloqueada) qualquer DotEnv do
real; load_dotenv e dotenv_values chamados com caminho (b0ce169) também vão ao fictício, e com stream (fase 4)
passam intactos. Todo teste afirma `leituras_reais == []`.
O filho sempre imprime o JSON, mesmo quando a entrada levanta exceção. Nenhum teste lê ou grava o estado
privado das entradas (`_personal_agent_estado_env`): tudo é observado de fora, em subprocesso.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from tests import _entrada_web as _ew

RAIZ = Path(__file__).resolve().parent.parent
_PREFIXOS = ("ORACLE_", "EMAIL_", "GEMINI_")

_SCRIPT = r"""
import json, logging, os, socket, sys, traceback
raiz, entrada, env_ficticio, cfg_json = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
cfg = json.loads(cfg_json)
sys.path.insert(0, raiz)
sys.path.insert(0, os.path.join(raiz, "src"))

import dotenv
import dotenv.main

chamadas = []          # load_dotenv: (caminho recebido, override)
chamadas_values = []   # dotenv_values: (caminho recebido)

import builtins
import io as _io

from tests._guarda_env import instalar, mesmo_arquivo, LeituraEnvRealBloqueada  # noqa: F401  (raiz no sys.path)

_original = dotenv.load_dotenv
_original_values = dotenv.dotenv_values


def _wrapper(dotenv_path=None, *args, **kwargs):
    # H1 (fase 4): com stream, os argumentos passam intactos (a produção já leu o fictício pelo open
    # redirecionado); sem stream (b0ce169), o caminho continua trocado pelo fictício.
    com_stream = kwargs.get("stream") is not None
    chamadas.append({
        "caminho": None if dotenv_path is None else str(dotenv_path),
        "stream": com_stream,
        "override": kwargs["override"] if "override" in kwargs else "AUSENTE",
        "src_oracle_dba_importado": "src.tools.oracle_dba" in sys.modules,
    })
    kwargs.setdefault("override", False)
    return _original(dotenv_path if com_stream else env_ficticio, *args, **kwargs)


def _wrapper_values(dotenv_path=None, *args, **kwargs):
    com_stream = kwargs.get("stream") is not None
    chamadas_values.append({"caminho": None if dotenv_path is None else str(dotenv_path), "stream": com_stream})
    return _original_values(dotenv_path if com_stream else env_ficticio, *args, **kwargs)


dotenv.load_dotenv = _wrapper
dotenv.dotenv_values = _wrapper_values

# H2/H3 (fase 4): contagem das leituras efetivas do fictício (toda abertura cujo alvo final é o fictício,
# redirecionada pelo helper ou direta) e injeções de falha configuráveis, uma vez cada. Instalado ANTES do
# helper, para que as aberturas redirecionadas também passem por aqui. Só caminho e contagem; nunca conteúdo.
class InterrupcaoSimulada(BaseException):
    pass


injecoes = cfg.get("injecoes", {})
disparos = {}
run_atual = [0]
leituras_efetivas = []  # índice do run de cada leitura efetiva do fictício
_open_base = builtins.open


def _open_contado(file, *args, **kwargs):
    if mesmo_arquivo(file, env_ficticio):
        leituras_efetivas.append(run_atual[0])
        falha = injecoes.get("leitura")
        if falha and not disparos.get("leitura"):
            disparos["leitura"] = True
            if falha == "BaseException":
                raise InterrupcaoSimulada("interrupção simulada na leitura")
            raise PermissionError(13, "lock simulado na leitura")
    return _open_base(file, *args, **kwargs)


builtins.open = _open_contado
_io.open = _open_contado

if injecoes.get("putenv"):
    _putenv_base = os.putenv

    def _putenv(chave, valor):
        if not disparos.get("putenv") and str(chave).upper() == injecoes["putenv"].upper():
            disparos["putenv"] = True
            raise OSError("putenv simulado")
        return _putenv_base(chave, valor)

    os.putenv = _putenv

if injecoes.get("unsetenv"):
    _unsetenv_base = os.unsetenv

    def _unsetenv(chave):
        if not disparos.get("unsetenv") and str(chave).upper() == injecoes["unsetenv"].upper():
            disparos["unsetenv"] = True
            raise OSError("unsetenv simulado")
        return _unsetenv_base(chave)

    os.unsetenv = _unsetenv
# Guarda do .env real (open/io.open/os.stat redirecionados ao fictício; DotEnv do real bloqueado). Os wrappers
# acima ainda redirecionam load_dotenv/dotenv_values; setattr simples basta (o processo é descartável).
registro = instalar(setattr, os.path.join(raiz, ".env"), env_ficticio)
leituras_reais = registro.leituras_env_reais  # qualquer leitura de RAIZ/.env (DotEnv, open, io.open)

capturados = []


eventos = []  # ordem de basicConfig e dos WARNINGs (D6.3b)


class _Captura(logging.Handler):
    def emit(self, record):
        capturados.append((record.levelname, record.getMessage()))
        if record.levelname == "WARNING":
            eventos.append(["WARNING", record.getMessage()])


if cfg.get("pre_importar_src"):
    # Cenário A3a: a cópia src.tools.oracle_dba é importada antes da entrada (e antes da carga do .env).
    import src.tools.oracle_dba  # noqa: F401

if cfg.get("raiz_em_error"):
    # C3: a raiz já configurada em ERROR antes da entrada (o log de WARNING fica suprimido).
    logging.basicConfig(level=logging.ERROR)
_basic_original = logging.basicConfig


def _basic_wrapper(*a, **k):
    eventos.append(["basicConfig"])
    return _basic_original(*a, **k)


logging.basicConfig = _basic_wrapper
raiz_log = logging.getLogger()
raiz_log.addHandler(_Captura())
if not cfg.get("raiz_em_error"):
    raiz_log.setLevel(logging.INFO)  # handlers existentes: basicConfig vira no-op, sem FileHandler novo


def _sem_rede(*a, **k):
    raise OSError("rede neutralizada no teste")


socket.create_connection = _sem_rede

por_run = []       # um item por run: estado do ambiente e exceções depois do run
excecoes_harness = []


aberturas_por_run = []  # por run: aberturas redirecionadas de open/io.open (só caminho original e tipo)
stats_por_run = []      # por run: quantos os.stat do .env real foram redirecionados ao fictício
_aberturas_vistas = 0
_stats_vistos = 0


def _aberturas_do_run():
    global _aberturas_vistas
    novas = [a for a in registro.aberturas_redirecionadas if a["tipo"] in ("open", "io.open")][_aberturas_vistas:]
    _aberturas_vistas += len(novas)
    return novas


def _stats_do_run():
    global _stats_vistos
    novos = [a for a in registro.aberturas_redirecionadas if a["tipo"] == "stat"][_stats_vistos:]
    _stats_vistos += len(novos)
    return len(novos)


_SENTINELA_TOKEN = cfg.get("token_sentinela")


def _categoria_token(valor):
    # Plano 1.11-b14-b18 (B14): só a categoria do AGENTDBA_WEB_TOKEN, nunca o valor.
    if valor is None:
        return "AUSENTE"
    if valor == "":
        return "VAZIO"
    return "SENTINELA" if _SENTINELA_TOKEN and valor == _SENTINELA_TOKEN else "OUTRO"


def _estado(excecoes):
    return {
        "token_categoria": _categoria_token(os.environ.get("AGENTDBA_WEB_TOKEN")),  # B14
        "sandbox": os.environ.get("ORACLE_SANDBOX", "AUSENTE"),
        "sentinela": os.environ.get("SENTINELA_FASE2", "AUSENTE"),
        "sentinela_fase3": os.environ.get("SENTINELA_FASE3", "AUSENTE"),
        "sentinela_tardia": os.environ.get("SENTINELA_TARDIA_FASE3", "AUSENTE"),
        "oracle_dsn_do_shell": os.environ.get("ORACLE_DSN") == "dsn_shell_ficticio",  # nunca imprime o valor
        "excecoes": excecoes,
        "warning_tela": [],
        "erro_tela": [],  # plano 1.11-b7, P2'': textos de st.error (a recusa da entrada da Web)
        "tela_texto": "",
    }


try:
    ats = []
    if entrada == "web":
        from streamlit.testing.v1 import AppTest
        # Plano 1.11-b7, P2' (troca de harness, declarada): conexão com Host e Origin de loopback e o k certo na 1ª
        # URL de cada sessão. A variável e o arquivo de entrada vêm do pai (_rodar), com LOCALAPPDATA no tmp_path.
        from tests import _entrada_web as _ew
        # P2'' (emenda E2'): "conexao_web" escolhe a conexão; o padrão "operador" é o de sempre. "hostil" = Origin de
        # outra origem e sem k; "sem_k" = Host e Origin de loopback, sem k. As duas são recusadas pela checagem.
        _conexao_web = cfg.get("conexao_web", "operador")
        _ew.instalar_contexto(
            setattr,
            _ew.cabecalhos_hostis() if _conexao_web == "hostil" else _ew.cabecalhos_loopback(),
        )
        _token_web = os.environ.get(_ew.VARIAVEL_TOKEN)
        for _ in range(cfg.get("sessoes", 1)):
            _at = AppTest.from_file(os.path.join(raiz, "app.py"), default_timeout=30)
            if _token_web is not None and _conexao_web == "operador":
                _at.query_params["k"] = _token_web
            ats.append(_at)
    for i in range(cfg.get("runs", 1)):
        run_atual[0] = i
        excecoes = []
        if entrada == "cli":
            sys.modules.pop("main", None)  # reimport: simula nova subida da entrada no mesmo processo
            try:
                import main  # noqa: F401
            except Exception as exc:
                excecoes.append(type(exc).__name__ + ": " + str(exc))
            except InterrupcaoSimulada as exc:  # só nas configurações com injeção BaseException
                excecoes.append(type(exc).__name__ + ": " + str(exc))
        else:
            for at in ats:
                try:
                    at.run()
                except Exception as exc:
                    excecoes.append("harness " + type(exc).__name__ + ": " + str(exc))
                excecoes.extend(type(e).__name__ + ": " + str(e.value) for e in at.exception)
        estado = _estado(excecoes)
        for at in ats:
            estado["warning_tela"].extend(str(w.value) for w in at.warning)
            estado["erro_tela"].extend(str(e.value) for e in at.error)
            estado["tela_texto"] += repr(at.main) + repr(at.sidebar)
        por_run.append(estado)
        aberturas_por_run.append(_aberturas_do_run())
        stats_por_run.append(_stats_do_run())
        apos = cfg.get("apos_run", {}).get(str(i))
        if apos is not None:
            with _open_base(env_ficticio, "wb") as f:  # gravação do harness: não conta como leitura
                f.write(bytes.fromhex(apos))
except Exception as exc:  # erro do harness: aparece no JSON em vez de derrubar o filho
    excecoes_harness.append(type(exc).__name__ + ": " + str(exc) + " | " + traceback.format_exc()[-400:])

def _destino_log(nome):
    modulo = sys.modules.get(nome)
    try:
        return None if modulo is None else str(modulo._caminho_log_efetivo(None))  # só resolve; nunca grava
    except Exception as exc:
        return "erro " + type(exc).__name__

def _token_no_filho():
    # Plano 1.11-b7, P2''' (emenda E2''): um filho com o ambiente herdado responde só o booleano (nunca o valor).
    import subprocess
    r = subprocess.run([sys.executable, "-c", "import os, sys; sys.stdout.write(str('AGENTDBA_WEB_TOKEN' in os.environ))"],
                       capture_output=True, text=True, timeout=60)
    return r.stdout.strip()

def _categoria_token_no_filho():
    # Plano 1.11-b14-b18 (B14): um neto com o ambiente herdado devolve só a categoria (nunca o valor).
    import subprocess
    codigo = ("import os, sys; v = os.environ.get('AGENTDBA_WEB_TOKEN'); s = sys.argv[1]; "
              "sys.stdout.write('AUSENTE' if v is None else 'VAZIO' if v == '' else 'SENTINELA' if s and v == s else 'OUTRO')")
    r = subprocess.run([sys.executable, "-c", codigo, _SENTINELA_TOKEN or ""], capture_output=True, text=True,
                       timeout=60)
    return r.stdout.strip()

final = _estado([])
print("\n" + json.dumps({
    "sandbox": final["sandbox"],
    "sentinela": final["sentinela"],
    "sentinela_fase3": final["sentinela_fase3"],
    "sentinela_tardia": final["sentinela_tardia"],
    "ops_kill_pkg_versao": os.environ.get("OPS_KILL_PKG_VERSAO", "AUSENTE"),  # fase 2 (K1-T11): não é segredo
    "por_run": por_run,
    "oracle_dsn_do_shell": final["oracle_dsn_do_shell"],
    "log_total": [m for n, m in capturados],
    "eventos": eventos,
    "gemini_key_igual": None if sys.modules.get("tools.gemini_router") is None
        else sys.modules["tools.gemini_router"].GEMINI_API_KEY == "chave_ficticia_d63",  # só booleano
    "avisos": [m for n, m in capturados if n == "WARNING"],
    "chamadas": chamadas,
    "chamadas_values": chamadas_values,
    "leituras_reais": leituras_reais,
    "aberturas_por_run": aberturas_por_run,
    "stats_por_run": stats_por_run,
    "leituras_efetivas_por_run": [leituras_efetivas.count(i) for i in range(cfg.get("runs", 1))],
    "disparos": disparos,
    "excecoes_harness": excecoes_harness,
    "destino_log": {"src": _destino_log("src.tools.oracle_dba"), "tools": _destino_log("tools.oracle_dba")},
    "token_web_no_environ": "AGENTDBA_WEB_TOKEN" in os.environ,  # plano 1.11-b7, P2': só o booleano
    "token_web_no_filho": _token_no_filho() if cfg.get("checar_filho") else None,  # P2''': "True"/"False"
    "token_categoria": final["token_categoria"],  # plano 1.11-b14-b18 (B14): só a categoria
    "token_categoria_filho": _categoria_token_no_filho() if cfg.get("checar_filho_categoria") else None,
}))
"""

MENSAGEM_FALHA_CARGA = "Carga do .env falhou"


def _rodar(
    entrada, tmp_path, conteudo_env, sandbox_shell=None, runs=1, sessoes=1, apos_run=None,
    sem_log_dir=False, pre_importar_src=False, env_extra=None, raiz_em_error=False,
    ficticio_tipo="arquivo", injecoes=None, conexao_web="operador", checar_filho=False,
    token_sentinela=None, checar_filho_categoria=False,
):
    """Roda a entrada em subprocesso. `conteudo_env` e os valores de `apos_run` ({índice_do_run: conteúdo})
    aceitam str ou bytes; `apos_run` regrava o fictício depois do run indicado (alteração em disco).
    `sem_log_dir` tira AGENTDBA_LOG_DIR do ambiente do filho; `pre_importar_src` importa
    src.tools.oracle_dba antes da entrada; `env_extra` acrescenta variáveis ao ambiente do filho (depois do
    filtro de prefixos); `raiz_em_error` chama logging.basicConfig(level=ERROR) antes da entrada; `conexao_web`
    (só Web; plano 1.11-b7, P2'') é "operador" (padrão), "hostil" ou "sem_k"; `checar_filho` (P2''') faz o filho
    abrir, no fim, um neto com o ambiente herdado e devolver em token_web_no_filho se o AGENTDBA_WEB_TOKEN chegou."""
    assert conexao_web in ("operador", "hostil", "sem_k"), conexao_web
    def _bytes(c):
        return c if isinstance(c, bytes) else c.encode("utf-8")

    env_ficticio = tmp_path / "ficticio.env"
    if ficticio_tipo == "arquivo":
        env_ficticio.write_bytes(_bytes(conteudo_env))
    elif ficticio_tipo == "diretorio":  # fase 4, Achado 3: .env que não é arquivo regular
        env_ficticio.mkdir()
    else:
        assert ficticio_tipo == "ausente", ficticio_tipo  # fase 4, P1: .env ausente
    cfg = {
        "injecoes": injecoes or {},  # fase 4 (H3): {"leitura": "PermissionError"|"BaseException", "putenv": nome, "unsetenv": nome}
        "runs": runs,
        "sessoes": sessoes,
        "pre_importar_src": pre_importar_src,
        "raiz_em_error": raiz_em_error,
        "apos_run": {str(i): _bytes(c).hex() for i, c in (apos_run or {}).items()},
        "conexao_web": conexao_web,
        "checar_filho": checar_filho,
        # Plano 1.11-b14-b18 (B14): valor fictício do AGENTDBA_WEB_TOKEN posto no .env ou no pai, só para o filho
        # classificar o que ficou no ambiente (AUSENTE, VAZIO, SENTINELA, OUTRO); nunca é impresso.
        "token_sentinela": token_sentinela,
        "checar_filho_categoria": checar_filho_categoria,
    }
    env = {k: v for k, v in os.environ.items() if not k.startswith(_PREFIXOS)}
    if sem_log_dir:
        env.pop("AGENTDBA_LOG_DIR", None)
    else:
        env["AGENTDBA_LOG_DIR"] = str(tmp_path / "log")
    env["SCRIPTS_REGISTRY_PATH"] = str(RAIZ / "registry" / "test_scripts.yaml")
    env.pop("OPS_KILL_PKG_VERSAO", None)  # fase 2 (K1-T11): o filho só a recebe por env_extra ou pelo .env
    if sandbox_shell is not None:
        env["ORACLE_SANDBOX"] = sandbox_shell
    if entrada == "web":
        # Plano 1.11-b7, P2' (troca de harness, declarada): token do lançador e arquivo de entrada no tmp_path. Como o
        # LOCALAPPDATA do filho muda, o filho é sys.executable (caminho completo), nunca python/py pelo alias (L1).
        localappdata = tmp_path / "localappdata"
        env["LOCALAPPDATA"] = str(localappdata)
        env[_ew.VARIAVEL_TOKEN] = _ew.novo_token()
        _ew.gravar_arquivo(localappdata, env[_ew.VARIAVEL_TOKEN])
    env.update(env_extra or {})
    env["PYTHONIOENCODING"] = "utf-8"
    res = subprocess.run(
        [sys.executable, "-c", _SCRIPT, str(RAIZ), entrada, str(env_ficticio), json.dumps(cfg)],
        capture_output=True, text=True, encoding="utf-8", env=env, timeout=180, cwd=str(RAIZ),
    )
    ultima = (res.stderr.strip().splitlines() or [""])[-1]
    assert res.returncode == 0, f"subprocesso falhou (returncode={res.returncode}): {ultima}"
    dados = json.loads(res.stdout.strip().splitlines()[-1])
    assert dados["excecoes_harness"] == [], f"erro do harness: {dados['excecoes_harness']}"
    dados["stderr"] = res.stderr
    dados["token_web"] = env.get(_ew.VARIAVEL_TOKEN)  # plano 1.11-b7, P2': para o teste conferir que não vazou
    dados["stdout_resto"] = "\n".join(res.stdout.strip().splitlines()[:-1])  # tudo menos o JSON final
    return dados


def _falha_fixa(excecoes):
    return any(MENSAGEM_FALHA_CARGA in e for e in excecoes)


# Fase 4 (decisao_fase4.md §1): as duas mensagens começam com MENSAGEM_FALHA_CARGA.
MENSAGEM_NOVA_TENTATIVA = "Nova tentativa na próxima subida"
MENSAGEM_REINICIE = "reinicie o processo"


def _unica_abertura_e_do_env_real(dados):
    """D3: em todo o processo, uma única abertura (open/io.open) do .env, e ela é de RAIZ/.env."""
    aberturas = [a for run in dados["aberturas_por_run"] for a in run]
    return (
        len(aberturas) == 1
        and Path(aberturas[0]["caminho"]) == RAIZ / ".env"
        and sum(dados["leituras_efetivas_por_run"]) == 1
    )


def _com(excecoes, *trechos):
    return any(all(t in e for t in trechos) for e in excecoes)


@pytest.mark.parametrize("entrada", ["cli", "web"])
def test_oracle_sandbox_do_env_descartada(entrada, tmp_path):
    dados = _rodar(entrada, tmp_path, "ORACLE_SANDBOX=1\nSENTINELA_FASE2=1\n")
    resumo = f"sandbox={dados['sandbox']}, avisos={dados['avisos']}, chamadas={dados['chamadas']}"
    assert dados["sentinela"] == "1", resumo  # prova que o .env fictício foi carregado
    assert dados["sandbox"] == "AUSENTE", resumo
    descartes = [a for a in dados["avisos"] if "ORACLE_SANDBOX" in a and "DESCARTADA" in a]
    assert len(descartes) == 1, resumo
    assert len(dados["chamadas"]) == 1, resumo
    chamada = dados["chamadas"][0]
    # D3 (fase 4): a carga recebe o texto por stream; o caminho lido é provado pela única abertura registrada.
    assert chamada["caminho"] is None and chamada["stream"] is True, resumo
    assert _unica_abertura_e_do_env_real(dados), resumo
    assert chamada["override"] is False, resumo
    assert dados["leituras_reais"] == []


@pytest.mark.parametrize("entrada", ["cli", "web"])
def test_oracle_sandbox_do_shell_prevalece(entrada, tmp_path):
    dados = _rodar(entrada, tmp_path, "ORACLE_SANDBOX=1\n", sandbox_shell="0")
    resumo = f"sandbox={dados['sandbox']}, avisos={dados['avisos']}"
    assert dados["sandbox"] == "0", resumo
    assert not [a for a in dados["avisos"] if "DESCARTADA" in a], resumo
    assert dados["leituras_reais"] == []


def test_b4_web_chave_nova_entre_reruns_nao_entra(tmp_path):
    """B4: chave acrescentada ao .env entre dois reruns do AppTest não entra no processo."""
    dados = _rodar(
        "web", tmp_path, "SENTINELA_FASE3=1\n", runs=2,
        apos_run={0: "SENTINELA_FASE3=1\nSENTINELA_TARDIA_FASE3=1\n"},
    )
    resumo = f"por_run={dados['por_run']}, chamadas={dados['chamadas']}"
    assert dados["sentinela_tardia"] == "AUSENTE", resumo
    assert len(dados["chamadas"]) == 1, resumo
    assert dados["leituras_reais"] == []


_ENV_COM_NUL = b"ORACLE_SANDBOX=1\nSENTINELA_FASE3=1\nVALOR_NUL_FICTICIO=a\x00b\n"


@pytest.mark.parametrize("entrada", ["cli", "web"])
def test_c1_nul_nao_deixa_oracle_sandbox(entrada, tmp_path):
    """C1: .env com byte NUL: a carga aborta e ORACLE_SANDBOX do arquivo não fica no processo (2 tentativas)."""
    dados = _rodar(entrada, tmp_path, _ENV_COM_NUL, runs=2)
    resumo = f"por_run={dados['por_run']}, chamadas={dados['chamadas']}"
    assert len(dados["por_run"]) == 2, resumo
    assert [r["sandbox"] for r in dados["por_run"]] == ["AUSENTE", "AUSENTE"], resumo
    assert all(_falha_fixa(r["excecoes"]) for r in dados["por_run"]), resumo
    assert len(dados["chamadas"]) == 1, resumo
    assert dados["leituras_reais"] == []


@pytest.mark.parametrize("entrada", ["web", "cli"])
def test_c2a_rerun_apos_falha_nao_promove_a_shell(entrada, tmp_path):
    """C2a: depois de falha por NUL, tirar a linha NUL e repetir não promove ORACLE_SANDBOX a 'do shell'."""
    dados = _rodar(
        entrada, tmp_path, _ENV_COM_NUL, runs=2,
        apos_run={0: b"ORACLE_SANDBOX=1\nSENTINELA_FASE3=1\n"},
    )
    resumo = f"por_run={dados['por_run']}, chamadas={dados['chamadas']}"
    assert len(dados["por_run"]) == 2, resumo
    assert dados["por_run"][1]["sandbox"] == "AUSENTE", resumo
    assert _falha_fixa(dados["por_run"][1]["excecoes"]), resumo  # fail-closed: o run 2 mantém o erro fixo
    assert len(dados["chamadas"]) == 1, resumo
    assert dados["leituras_reais"] == []


def test_r_f2_1_duas_sessoes_uma_carga(tmp_path):
    """R-F2-1: duas instâncias de AppTest no mesmo processo carregam o .env uma única vez.

    A intercalação entre threads não é testável de forma determinística; fica fechada por construção
    (lock e retrato único) e isso é declarado no GOVERNANCA_LOG.
    """
    dados = _rodar("web", tmp_path, "ORACLE_SANDBOX=1\nSENTINELA_FASE3=1\n", sessoes=2)
    resumo = f"sandbox={dados['sandbox']}, chamadas={dados['chamadas']}, por_run={dados['por_run']}"
    assert len(dados["chamadas"]) == 1, resumo
    assert dados["sandbox"] == "AUSENTE", resumo
    assert dados["leituras_reais"] == []


@pytest.mark.parametrize("entrada", ["cli", "web"])
def test_a3_src_tools_antes_da_entrada_mesmo_destino(entrada, tmp_path):
    """A3a: src.tools.oracle_dba importada antes da entrada resolve o mesmo destino de log que tools.oracle_dba.

    O filho não tem AGENTDBA_LOG_DIR no ambiente; o fictício o define. Só resolve o destino, nunca grava o
    log (em d05577e a cópia src aponta para C:/AgentDBA/logs e uma gravação criaria a pasta real).
    """
    dir_env = tmp_path / "dir_env"
    esperado = dir_env / "kill_approval.log"
    agentdba_existia = Path("C:/AgentDBA").exists()
    dados = _rodar(
        entrada, tmp_path, f"AGENTDBA_LOG_DIR={dir_env.as_posix()}\n",
        sem_log_dir=True, pre_importar_src=True,
    )
    destinos = dados["destino_log"]
    resumo = f"destino_log={destinos}, esperado={esperado}, chamadas={dados['chamadas']}"
    assert destinos["src"] is not None and Path(destinos["src"]) == esperado, resumo
    assert destinos["tools"] is not None and Path(destinos["tools"]) == esperado, resumo
    assert [c["src_oracle_dba_importado"] for c in dados["chamadas"]] == [True], resumo  # cenário do A3a
    assert not dir_env.exists()
    assert Path("C:/AgentDBA").exists() == agentdba_existia
    assert dados["leituras_reais"] == []


# Contrato de produção (decisao_fase3.md, P1 e P3c). Textos fixos, sem valor do .env.
_TEXTO_DESCARTE = (
    "ORACLE_SANDBOX encontrada no .env foi DESCARTADA: só vale quando definida pelo operador no shell. "
    "Remova a chave do .env."
)
_PREFIXO_SOMBREADAS = "Variáveis do .env ignoradas porque o ambiente já as define com outro valor: "
_PREFIXO_CLI = "[Sistema]: AVISO: "


@pytest.mark.parametrize("entrada", ["cli", "web"])
def test_b3_nomes_sombreados_sem_valores(entrada, tmp_path):
    """B3: chave do .env sombreada pelo ambiente com outro valor é avisada só pelo nome, nunca pelo valor."""
    dados = _rodar(
        entrada, tmp_path,
        "ORACLE_DSN=dsn_arquivo_ficticio\nSENTINELA_IGUAL=igual\nSENTINELA_FASE3=1\n",
        env_extra={"ORACLE_DSN": "dsn_shell_ficticio", "SENTINELA_IGUAL": "igual"},
    )
    resumo = f"avisos={dados['avisos']}, stderr={dados['stderr']!r}, por_run={dados['por_run']}"
    sombreados = [a for a in dados["avisos"] if "ORACLE_DSN" in a]
    assert len(sombreados) == 1, resumo
    assert "SENTINELA_IGUAL" not in sombreados[0], resumo
    assert _PREFIXO_SOMBREADAS in sombreados[0] and "DESCARTADA" not in sombreados[0], resumo
    log_total = "\n".join(dados["log_total"])
    tela = dados["por_run"][0]["tela_texto"]
    assert "dsn_" not in log_total and "dsn_" not in dados["stdout_resto"], resumo
    assert "dsn_" not in dados["stderr"] and "dsn_" not in tela, resumo
    assert dados["oracle_dsn_do_shell"] is True, resumo  # o valor do shell prevaleceu
    if entrada == "cli":
        assert _PREFIXO_CLI + _PREFIXO_SOMBREADAS in dados["stderr"], resumo
        assert "ORACLE_DSN" in dados["stderr"].split(_PREFIXO_SOMBREADAS, 1)[-1], resumo
    else:
        assert any("ORACLE_DSN" in w and _PREFIXO_SOMBREADAS in w for w in dados["por_run"][0]["warning_tela"]), resumo
    assert len(dados["chamadas_values"]) == 1, resumo
    # D3 (fase 4): dotenv_values recebe o texto por stream; o caminho lido é provado pela única abertura.
    assert dados["chamadas_values"][0]["caminho"] is None and dados["chamadas_values"][0]["stream"] is True, resumo
    assert _unica_abertura_e_do_env_real(dados), resumo
    assert dados["leituras_reais"] == []


def test_c3_cli_aviso_em_stderr(tmp_path):
    """C3: o descarte de ORACLE_SANDBOX aparece uma vez no stderr da CLI, além do log."""
    dados = _rodar("cli", tmp_path, "ORACLE_SANDBOX=1\nSENTINELA_FASE3=1\n")
    resumo = f"stderr={dados['stderr']!r}, avisos={dados['avisos']}"
    assert dados["stderr"].count(_PREFIXO_CLI + _TEXTO_DESCARTE) == 1, resumo
    assert dados["sandbox"] == "AUSENTE", resumo
    assert dados["leituras_reais"] == []


def test_c3_cli_aviso_com_raiz_em_error(tmp_path):
    """C3: com o logger raiz em ERROR (WARNING suprimido) o aviso ainda chega ao stderr da CLI."""
    dados = _rodar("cli", tmp_path, "ORACLE_SANDBOX=1\nSENTINELA_FASE3=1\n", raiz_em_error=True)
    resumo = f"stderr={dados['stderr']!r}, avisos={dados['avisos']}"
    assert _TEXTO_DESCARTE in dados["stderr"], resumo
    assert dados["sandbox"] == "AUSENTE", resumo
    assert dados["leituras_reais"] == []


def test_c3_web_st_warning_em_todo_rerun(tmp_path):
    """C3: na Web o aviso de descarte é um st.warning visível em todo rerun, não só no primeiro."""
    dados = _rodar("web", tmp_path, "ORACLE_SANDBOX=1\nSENTINELA_FASE3=1\n", runs=2)
    resumo = f"por_run={[r['warning_tela'] for r in dados['por_run']]}"
    assert len(dados["por_run"]) == 2, resumo
    for run in dados["por_run"]:
        assert any(_TEXTO_DESCARTE in w for w in run["warning_tela"]), resumo
    assert dados["sandbox"] == "AUSENTE", resumo
    assert dados["leituras_reais"] == []


@pytest.mark.parametrize("entrada", ["cli", "web"])
def test_d63_valor_lido_no_import_prova_carga_antes_dos_imports(entrada, tmp_path):
    """D6.3a (I1): a carga do .env vem antes dos imports de `tools.*`.

    O fictício tem GEMINI_API_KEY; tools.gemini_router lê a chave no import. Só o booleano
    (igual/diferente) é registrado: a chave nunca é impressa.
    """
    dados = _rodar(entrada, tmp_path, "GEMINI_API_KEY=chave_ficticia_d63\nSENTINELA_FASE3=1\n")
    resumo = f"gemini_key_igual={dados['gemini_key_igual']}, sentinela_fase3={dados['sentinela_fase3']}"
    assert dados["gemini_key_igual"] is True, resumo
    assert dados["sentinela_fase3"] == "1", resumo  # o fictício foi carregado
    assert dados["leituras_reais"] == []


@pytest.mark.parametrize("entrada", ["cli", "web"])
def test_d63_warning_de_descarte_depois_do_basicconfig(entrada, tmp_path):
    """D6.3b (I3/D2): o WARNING de descarte de ORACLE_SANDBOX é emitido depois de logging.basicConfig."""
    dados = _rodar(entrada, tmp_path, "ORACLE_SANDBOX=1\nSENTINELA_FASE3=1\n")
    eventos = dados["eventos"]
    resumo = f"eventos={eventos}"
    idx_warn = [i for i, e in enumerate(eventos) if e[0] == "WARNING" and "DESCARTADA" in e[1]]
    idx_basic = [i for i, e in enumerate(eventos) if e[0] == "basicConfig"]
    assert len(idx_warn) == 1, resumo
    assert idx_basic and idx_basic[0] < idx_warn[0], resumo
    assert dados["leituras_reais"] == []


# --- Fase 4 (docs/entregas/isolamento_env/fase4/decisao_fase4.md §4; Achados 1 e 3; P1 = B) ---------------------
# Toda injeção é conferida antes da asserção principal (H4). ORACLE_SANDBOX=1 só no fictício, lido pelo filho
# sem credenciais. Os valores fictícios de "segredo" só existem para provar que não vazam.

_PREFIXO_MALFORMADAS = "Linhas do .env com erro de sintaxe foram ignoradas. Quantidade: "


@pytest.mark.parametrize("entrada", ["cli", "web"])
def test_f4a_oserror_antes_da_escrita_permite_nova_tentativa(entrada, tmp_path):
    """(a) Achado 1: PermissionError na 1ª leitura não trava o processo; a subida seguinte carrega o .env."""
    dados = _rodar(
        entrada, tmp_path, "ORACLE_SANDBOX=1\nSENTINELA_FASE2=1\n", runs=2,
        injecoes={"leitura": "PermissionError"},
    )
    runs = dados["por_run"]
    resumo = f"por_run={[r['excecoes'] for r in runs]}, disparos={dados['disparos']}, chamadas={dados['chamadas']}"
    assert dados["disparos"].get("leitura") is True, resumo  # H4
    assert _com(runs[0]["excecoes"], MENSAGEM_FALHA_CARGA, "PermissionError", MENSAGEM_NOVA_TENTATIVA), resumo
    assert runs[1]["excecoes"] == [], resumo  # nova tentativa bem-sucedida
    assert runs[1]["sentinela"] == "1", resumo
    assert [r["sandbox"] for r in runs] == ["AUSENTE", "AUSENTE"], resumo
    descartes = [a for a in dados["avisos"] if "DESCARTADA" in a]
    assert len(descartes) == 1, resumo  # aviso uma vez, na tentativa que deu certo
    if entrada == "cli":
        assert dados["stderr"].count(_PREFIXO_CLI + _TEXTO_DESCARTE) == 1, resumo
    else:
        assert any(_TEXTO_DESCARTE in w for w in runs[1]["warning_tela"]), resumo
    assert len(dados["chamadas"]) == 1, resumo
    assert dados["leituras_efetivas_por_run"] == [1, 1], resumo
    assert dados["leituras_reais"] == []


@pytest.mark.parametrize("entrada", ["cli", "web"])
def test_f4b_uma_unica_leitura_do_env(entrada, tmp_path):
    """(b) Achado 1: o .env é lido uma vez por processo (B3 e carga usam o mesmo texto)."""
    dados = _rodar(entrada, tmp_path, "SENTINELA_FASE3=1\n", runs=2)
    resumo = f"leituras={dados['leituras_efetivas_por_run']}, chamadas={dados['chamadas']}"
    assert dados["sentinela_fase3"] == "1", resumo
    assert dados["leituras_efetivas_por_run"] == [1, 0], resumo
    assert [(c["caminho"], c["stream"]) for c in dados["chamadas"]] == [(None, True)], resumo
    assert dados["leituras_reais"] == []


@pytest.mark.parametrize("entrada", ["cli", "web"])
def test_f4c_env_diretorio_fail_closed(entrada, tmp_path):
    """(c) Achado 3: .env que não é arquivo regular aborta até reiniciar (sem nova tentativa)."""
    dados = _rodar(entrada, tmp_path, "", runs=2, ficticio_tipo="diretorio")
    runs = dados["por_run"]
    resumo = f"por_run={[r['excecoes'] for r in runs]}, stats={dados['stats_por_run']}"
    for run in runs:
        assert _com(run["excecoes"], MENSAGEM_FALHA_CARGA, "NaoEArquivoRegular", MENSAGEM_REINICIE), resumo
    assert dados["stats_por_run"][1] == 0, resumo  # o run 2 não tenta de novo
    assert dados["chamadas"] == [] and dados["leituras_efetivas_por_run"] == [0, 0], resumo
    assert dados["leituras_reais"] == []


def test_f4c2_env_ausente_nova_tentativa(tmp_path):
    """(c') P1 = B: .env ausente não sobe sem chaves; cada subida tenta de novo."""
    dados = _rodar("cli", tmp_path, "", runs=2, ficticio_tipo="ausente")
    runs = dados["por_run"]
    resumo = f"por_run={[r['excecoes'] for r in runs]}, stats={dados['stats_por_run']}"
    for run in runs:
        assert _com(run["excecoes"], MENSAGEM_FALHA_CARGA, "FileNotFoundError", MENSAGEM_NOVA_TENTATIVA), resumo
    assert dados["stats_por_run"][1] >= 1, resumo  # o run 2 tentou de novo
    assert dados["chamadas"] == [] and dados["leituras_efetivas_por_run"] == [0, 0], resumo
    assert dados["leituras_reais"] == []


@pytest.mark.parametrize("entrada", ["cli", "web"])
def test_f4c2b_env_ausente_preserva_sandbox_do_shell(entrada, tmp_path):
    """(c'') T2 (registro_pos_merge): com .env ausente, a ORACLE_SANDBOX herdada do shell não é removida (o valor
    do shell vale; bloco carga-env) e cada subida tenta de novo. Sentinela "0", só no ambiente do subprocesso: o
    bloco testa só a presença da chave, então "0" exercita o mesmo ramo que "1"."""
    dados = _rodar(entrada, tmp_path, "", sandbox_shell="0", runs=2, ficticio_tipo="ausente")
    runs = dados["por_run"]
    resumo = f"por_run={[(r['sandbox'], r['excecoes']) for r in runs]}, stats={dados['stats_por_run']}"
    assert len(runs) == 2, resumo
    for run in runs:
        assert _com(run["excecoes"], MENSAGEM_FALHA_CARGA, "FileNotFoundError", MENSAGEM_NOVA_TENTATIVA), resumo
        assert run["sandbox"] == "0", resumo
        assert not [w for w in run["warning_tela"] if "DESCARTADA" in w], resumo
    assert dados["sandbox"] == "0", resumo
    assert not [a for a in dados["avisos"] if "DESCARTADA" in a], resumo
    assert dados["stats_por_run"][1] >= 1, resumo  # o run 2 tentou de novo
    assert dados["chamadas"] == [] and dados["leituras_efetivas_por_run"] == [0, 0], resumo
    assert dados["leituras_reais"] == []


@pytest.mark.parametrize("entrada", ["cli", "web"])
def test_f4d_linhas_malformadas_so_contagem(entrada, tmp_path):
    """(d) Achado 3: linhas malformadas não abortam; aviso só com a contagem, sem o conteúdo."""
    dados = _rodar(
        entrada, tmp_path,
        "SENTINELA_FASE3=1\nLINHA MALFORMADA_FICTICIA texto_secreto_ficticio\n"
        'CHAVE_ABERTA="segredo_ficticio_aberto\n',
        runs=2,
    )
    runs = dados["por_run"]
    resumo = f"avisos={dados['avisos']}, stderr={dados['stderr']!r}, por_run={[r['excecoes'] for r in runs]}"
    assert [r["excecoes"] for r in runs] == [[], []], resumo
    assert dados["sentinela_fase3"] == "1", resumo
    malformadas = [a for a in dados["avisos"] if _PREFIXO_MALFORMADAS in a]
    assert malformadas == [_PREFIXO_MALFORMADAS + "2"], resumo
    tela = "".join(r["tela_texto"] + "".join(r["warning_tela"]) for r in runs)
    saidas = "\n".join(dados["log_total"]) + dados["stderr"] + dados["stdout_resto"] + tela
    assert "secreto" not in saidas and "segredo" not in saidas, "conteúdo de linha malformada vazou"
    if entrada == "cli":
        assert dados["stderr"].count(_PREFIXO_CLI + _PREFIXO_MALFORMADAS + "2") == 1, resumo
    else:
        for run in runs:
            assert _PREFIXO_MALFORMADAS + "2" in run["warning_tela"], resumo
    assert dados["leituras_reais"] == []


@pytest.mark.parametrize("entrada", ["cli", "web"])
def test_f4e_escrita_parcial_fail_closed(entrada, tmp_path):
    """(e) Achado 1: OSError depois de começar a escrever em os.environ trava até reiniciar."""
    dados = _rodar(
        entrada, tmp_path, "SENTINELA_FASE2=1\nSENTINELA_FASE3=1\n", runs=2,
        injecoes={"putenv": "SENTINELA_FASE3"},
    )
    runs = dados["por_run"]
    resumo = f"por_run={[r['excecoes'] for r in runs]}, disparos={dados['disparos']}"
    assert dados["disparos"].get("putenv") is True, resumo  # H4
    assert runs[0]["sentinela"] == "1", resumo  # a 1ª chave já tinha sido escrita (escrita parcial)
    assert _com(runs[1]["excecoes"], MENSAGEM_FALHA_CARGA, MENSAGEM_REINICIE), resumo
    assert runs[1]["sentinela_fase3"] == "AUSENTE", resumo  # o run 2 não recarregou
    assert dados["leituras_efetivas_por_run"] == [1, 0], resumo
    assert len(dados["chamadas"]) == 1, resumo
    assert dados["leituras_reais"] == []


@pytest.mark.parametrize("entrada", ["cli", "web"])
def test_f4g_ok_so_depois_do_descarte(entrada, tmp_path):
    """(g) R2: falha ao remover ORACLE_SANDBOX do arquivo não deixa o estado "ok"; o run 2 continua recusado."""
    dados = _rodar(
        entrada, tmp_path, "ORACLE_SANDBOX=1\nSENTINELA_FASE2=1\n", runs=2,
        injecoes={"unsetenv": "ORACLE_SANDBOX"},
    )
    runs = dados["por_run"]
    resumo = f"por_run={[r['excecoes'] for r in runs]}, disparos={dados['disparos']}"
    assert dados["disparos"].get("unsetenv") is True, resumo  # H4
    assert runs[0]["excecoes"], resumo  # o run 1 falhou no descarte
    assert _com(runs[1]["excecoes"], MENSAGEM_FALHA_CARGA, MENSAGEM_REINICIE), resumo
    assert dados["leituras_reais"] == []


def test_f4h_interrupcao_fica_fail_closed(tmp_path):
    """(h) BaseException durante a leitura deixa "falhou" (interrompida), sem nova tentativa."""
    dados = _rodar("cli", tmp_path, "SENTINELA_FASE3=1\n", runs=2, injecoes={"leitura": "BaseException"})
    runs = dados["por_run"]
    resumo = f"por_run={[r['excecoes'] for r in runs]}, disparos={dados['disparos']}"
    assert dados["disparos"].get("leitura") is True, resumo  # H4
    assert _com(runs[0]["excecoes"], "InterrupcaoSimulada"), resumo
    assert _com(runs[1]["excecoes"], MENSAGEM_FALHA_CARGA, "interrompida", MENSAGEM_REINICIE), resumo
    assert dados["sentinela_fase3"] == "AUSENTE", resumo
    assert dados["leituras_efetivas_por_run"] == [1, 0], resumo
    assert dados["leituras_reais"] == []


_MARCA_INICIO = b"# >>> carga-env"
_MARCA_FIM = b"# <<< carga-env"


def _bloco_carga_env(caminho):
    """Bytes do bloco carga-env, marcadores incluídos. Exige exatamente um par, na ordem, com conteúdo."""
    linhas = caminho.read_bytes().splitlines(keepends=True)
    inicios = [i for i, linha in enumerate(linhas) if linha.startswith(_MARCA_INICIO)]
    fins = [i for i, linha in enumerate(linhas) if linha.startswith(_MARCA_FIM)]
    assert len(inicios) == 1 and len(fins) == 1, f"{caminho.name}: marcadores >>> {len(inicios)}, <<< {len(fins)}"
    assert inicios[0] + 1 < fins[0], f"{caminho.name}: bloco carga-env vazio ou fora de ordem"
    return b"".join(linhas[inicios[0]:fins[0] + 1])


def test_t1_bloco_carga_env_identico_nas_entradas():
    """T1 (registro_pos_merge): o bloco carga-env é idêntico, byte a byte (fim de linha incluído), em app.py e
    src/main.py, como o comentário do próprio bloco afirma. Só lê os dois arquivos: sem subprocesso, sem .env e
    sem ORACLE_SANDBOX."""
    bloco_app = _bloco_carga_env(RAIZ / "app.py")
    bloco_main = _bloco_carga_env(RAIZ / "src" / "main.py")
    if bloco_app != bloco_main:
        a, m = bloco_app.splitlines(keepends=True), bloco_main.splitlines(keepends=True)
        i = next((k for k, (x, y) in enumerate(zip(a, m)) if x != y), min(len(a), len(m)))
        pytest.fail(f"bloco carga-env divergente: primeira diferença na linha {i + 1} do bloco "
                    f"(app.py {len(a)} linhas, src/main.py {len(m)} linhas)")


TEXTO_KILL_DESCARTADA = (
    "OPS_KILL_PKG_VERSAO encontrada no .env foi DESCARTADA: o encerramento de sessão só é habilitado pelo ambiente "
    "da sessão. Remova a chave do .env."
)
TEXTO_KILL_HABILITADO = (
    "Encerramento de sessão HABILITADO nesta subida por OPS_KILL_PKG_VERSAO no ambiente (shell ou perfil do "
    "Windows). Confira se é intencional."
)


_CANAL = {"cli": "CLI", "web": "WEB"}


def _contagem_aviso_k6(dados, entrada, texto):
    """(no log local, na saída da entrada): stderr da CLI com o prefixo, ou st.warning da Web em cada run.
    AJ9 (plano 1.11-ensaio-geral-ajustes, expectativa alterada de propósito com autorização do responsável): no log,
    o aviso de habilitado leva o canal da entrada; a saída (stderr e tela) continua com o texto puro."""
    texto_log = texto
    if texto == TEXTO_KILL_HABILITADO:
        texto_log = texto + " Canal: " + _CANAL[entrada]
    no_log = dados["avisos"].count(texto_log)
    if entrada == "cli":
        na_saida = dados["stderr"].count(f"[Sistema]: AVISO: {texto}")
    else:
        na_saida = sum(run["warning_tela"].count(texto) for run in dados["por_run"])
    return no_log, na_saida


def _rodar_k6(entrada, tmp_path, nome, conteudo_env, shell=None):
    pasta = tmp_path / nome
    pasta.mkdir()
    extra = {} if shell is None else {"OPS_KILL_PKG_VERSAO": shell}
    dados = _rodar(entrada, pasta, conteudo_env, env_extra=extra)
    assert dados["leituras_reais"] == []
    return dados


@pytest.mark.parametrize("entrada", ["cli", "web"])
def test_k1_t11_gate_vem_do_env_e_o_shell_desliga(entrada, tmp_path):
    """K1-T11, L22, invertido pelo D1 (fase 2, K6-T4; expectativa alterada, declarada em decisao_c1.md §8.5 e no
    plano 9.9.4): um .env com OPS_KILL_PKG_VERSAO=2 e o shell sem a variável dão AUSENTE e o aviso de descarte (só o
    ambiente da sessão habilita); com o shell em "0" (sentinela), fica "0", sem aviso de habilitado nem de descarte."""
    dados = _rodar_k6(entrada, tmp_path, "sem_shell", "OPS_KILL_PKG_VERSAO=2\nSENTINELA_FASE2=1\n")
    assert dados["sentinela"] == "1", "o .env fictício não foi carregado"
    assert dados["ops_kill_pkg_versao"] == "AUSENTE", dados["avisos"]
    assert _contagem_aviso_k6(dados, entrada, TEXTO_KILL_DESCARTADA) == (1, 1)
    assert _contagem_aviso_k6(dados, entrada, TEXTO_KILL_HABILITADO) == (0, 0)

    dados = _rodar_k6(entrada, tmp_path, "shell_zero", "OPS_KILL_PKG_VERSAO=2\n", shell="0")
    assert dados["ops_kill_pkg_versao"] == "0", dados["avisos"]
    assert _contagem_aviso_k6(dados, entrada, TEXTO_KILL_DESCARTADA) == (0, 0)
    assert _contagem_aviso_k6(dados, entrada, TEXTO_KILL_HABILITADO) == (0, 0)


@pytest.mark.parametrize("entrada", ["cli", "web"])
@pytest.mark.parametrize("conteudo_env", ["OPS_KILL_PKG_VERSAO=\n", "SENTINELA_FASE2=1\n"], ids=["env_declara", "env_sem_chave"])
def test_k6_t4_aviso_de_subida_com_o_kill_habilitado(entrada, tmp_path, conteudo_env):
    """K6-T4, D1 e P4 (assinatura de produção, nas duas entradas; mata M_K6_SEM_AVISO_* e M_K6_ENV_HABILITA): com o
    shell em "2", o kill sobe habilitado e há um aviso fixo de subida (no log e na saída da entrada), declare o .env
    a chave ou não (a variável esquecida no perfil do Windows); nenhum aviso de descarte."""
    dados = _rodar_k6(entrada, tmp_path, "shell_dois", conteudo_env, shell="2")
    assert dados["ops_kill_pkg_versao"] == "2", dados["avisos"]
    assert _contagem_aviso_k6(dados, entrada, TEXTO_KILL_HABILITADO) == (1, 1)
    assert _contagem_aviso_k6(dados, entrada, TEXTO_KILL_DESCARTADA) == (0, 0)


def test_k6_t4_web_aviso_de_habilitado_em_todo_rerun(tmp_path):
    """K6-T4, P4 na Web: o aviso de subida habilitada aparece em todo rerun da sessão (como os da carga, C3)."""
    dados = _rodar("web", tmp_path, "SENTINELA_FASE2=1\n", runs=2, env_extra={"OPS_KILL_PKG_VERSAO": "2"})
    assert [run["warning_tela"].count(TEXTO_KILL_HABILITADO) for run in dados["por_run"]] == [1, 1]
    assert dados["avisos"].count(TEXTO_KILL_HABILITADO + " Canal: WEB") == 1  # no log, uma vez por processo (AJ9)


# --- Plano 1.11-ensaio-geral-ajustes, passo 3 (AJ9): o canal no log do aviso de kill habilitado ---------------------


@pytest.mark.parametrize("entrada", ["cli", "web"])
def test_aj9_canal_certo_no_log_do_aviso_de_habilitado(entrada, tmp_path):
    """AJ9: a linha do log do aviso de subida habilitada traz o canal da entrada (" Canal: CLI" ou " Canal: WEB"),
    uma vez por processo e sem outra variante; o texto da tela e o do stderr não mudam (a constante é a mesma)."""
    dados = _rodar_k6(entrada, tmp_path, "aj9", "SENTINELA_FASE2=1\n", shell="2")
    assert dados["ops_kill_pkg_versao"] == "2", dados["avisos"]
    esperado = TEXTO_KILL_HABILITADO + " Canal: " + _CANAL[entrada]
    variantes = [a for a in dados["avisos"] if a.startswith(TEXTO_KILL_HABILITADO)]
    assert variantes == [esperado], variantes
    if entrada == "cli":
        assert dados["stderr"].count(f"[Sistema]: AVISO: {TEXTO_KILL_HABILITADO}\n") == 1
        assert "Canal:" not in dados["stderr"]
    else:
        assert [run["warning_tela"].count(TEXTO_KILL_HABILITADO) for run in dados["por_run"]] == [1]
        assert not any("Canal:" in w for run in dados["por_run"] for w in run["warning_tela"])


# AJ13 (plano 1.11-aj13-b7; C002, AJ2): a linha de diagnóstico do destino do log de aprovação vem depois da
# carga do .env nas duas entradas. O filho não tem AGENTDBA_LOG_DIR no ambiente; o fictício o define. Se a
# linha fosse montada antes da carga, mostraria o padrão do código.
_PREFIXO_AJ13 = "Log de aprovação de kill: "


@pytest.mark.parametrize("entrada", ["cli", "web"])
def test_aj13_destino_do_log_depois_da_carga(entrada, tmp_path):
    dir_env = tmp_path / "dir_env_aj13"
    esperado = f"{_PREFIXO_AJ13}{dir_env / 'kill_approval.log'} (origem: AGENTDBA_LOG_DIR; arquivo existe: não)"
    dados = _rodar(
        entrada, tmp_path,
        f"AGENTDBA_LOG_DIR={dir_env.as_posix()}\nSEGREDO_FICTICIO_AJ13=valor_unico_aj13_entrada\n",
        sem_log_dir=True,
    )
    tela = "".join(r["tela_texto"] for r in dados["por_run"])
    resumo = (f"stderr={dados['stderr']!r}, log_total={dados['log_total']}, "
              f"excecoes={[r['excecoes'] for r in dados['por_run']]}")
    assert [r["excecoes"] for r in dados["por_run"]] == [[]], resumo
    assert esperado in dados["log_total"], resumo
    if entrada == "cli":
        assert dados["stderr"].count("[Sistema]: " + esperado) == 1, resumo
    # Web: a ordem fica provada pela linha INFO acima, que sai da mesma variável que o caption da barra lateral
    # mostra (_DESTINO_LOG_APROVACAO). Limite declarado (C002, AJ2): o tela_texto do harness é o repr do
    # AppTest, que não traz o texto dos captions; o caption é conferido em test_aj13_destino_log.py.
    saidas = "\n".join(dados["log_total"]) + dados["stderr"] + dados["stdout_resto"] + tela
    assert "valor_unico_aj13_entrada" not in saidas, "valor do .env vazou na linha de diagnóstico"
    assert not dir_env.exists(), "o diagnóstico criou a pasta do log"
    assert dados["leituras_reais"] == []


# ---- plano 1.11-b14-b18 (B14): AGENTDBA_WEB_TOKEN fora do ambiente na carga parcial e na CLI ----------------------
# Residuais 5 e 6 do §9.5 do plano 1.11-b7; decisão C026 DEC1 e DEC2 ("OPC_A (Recomendado)"): marcador vazio antes
# do # >>> carga-env e pop depois do # <<< carga-env, nas duas entradas, sem tocar o bloco (T1). O harness devolve só a
# categoria do valor (AUSENTE, VAZIO, SENTINELA, OUTRO), nunca o valor.

_TOKEN_DO_ENV_B14 = "B14env" + "y" * 37  # formato de token (43); fictício e diferente do token do lançador
_TOKEN_DO_PAI_B14 = "B14pai" + "z" * 37


@pytest.mark.parametrize("entrada,origem", [("cli", "env"), ("web", "env"), ("cli", "pai")])
def test_b14_carga_parcial_nao_deixa_o_token_no_ambiente(entrada, origem, tmp_path):
    """B14 (residuais 5 e 6 do 1.11-b7): a carga para no meio depois de escrever parte do .env (escrita parcial,
    fail-closed). Nenhum AGENTDBA_WEB_TOKEN vindo do .env, ou herdado do pai na CLI, fica no ambiente do processo nem
    chega a um neto; sobra no máximo o marcador vazio."""
    sentinela = _TOKEN_DO_ENV_B14 if origem == "env" else _TOKEN_DO_PAI_B14
    linha_token = f"AGENTDBA_WEB_TOKEN={_TOKEN_DO_ENV_B14}\n" if origem == "env" else ""
    dados = _rodar(
        entrada, tmp_path, linha_token + "SENTINELA_FASE2=1\nSENTINELA_FASE3=1\n", runs=2,
        injecoes={"putenv": "SENTINELA_FASE3"}, token_sentinela=sentinela, checar_filho_categoria=True,
        env_extra={"AGENTDBA_WEB_TOKEN": _TOKEN_DO_PAI_B14} if origem == "pai" else None,
    )
    runs = dados["por_run"]
    resumo = (f"categorias={[r['token_categoria'] for r in runs]}, final={dados['token_categoria']}, "
              f"neto={dados['token_categoria_filho']}, excecoes={[r['excecoes'] for r in runs]}, "
              f"disparos={dados['disparos']}")
    assert dados["disparos"].get("putenv") is True, resumo
    assert runs[0]["sentinela"] == "1", resumo  # a escrita parcial aconteceu (a 1ª sentinela entrou)
    assert _com(runs[1]["excecoes"], MENSAGEM_FALHA_CARGA, MENSAGEM_REINICIE), resumo
    for categoria in [r["token_categoria"] for r in runs] + [dados["token_categoria"], dados["token_categoria_filho"]]:
        assert categoria in ("AUSENTE", "VAZIO"), resumo
    assert sentinela not in dados["stdout_resto"] and sentinela not in dados["stderr"], resumo
    assert not any(sentinela in m for m in dados["log_total"]), resumo
    assert dados["leituras_reais"] == []


@pytest.mark.parametrize("origem", ["env", "pai"])
def test_b14_cli_tira_o_token_do_ambiente(origem, tmp_path):
    """B14 (residual 6 do 1.11-b7; C026, DEC2): na CLI, com a carga "ok", o AGENTDBA_WEB_TOKEN vindo do .env
    (proibido pelo OPERACAO) ou herdado do pai sai do ambiente e não chega a um neto. A CLI não usa a variável."""
    sentinela = _TOKEN_DO_ENV_B14 if origem == "env" else _TOKEN_DO_PAI_B14
    linha_token = f"AGENTDBA_WEB_TOKEN={_TOKEN_DO_ENV_B14}\n" if origem == "env" else ""
    dados = _rodar(
        "cli", tmp_path, linha_token + "SENTINELA_FASE2=1\n", token_sentinela=sentinela,
        checar_filho_categoria=True,
        env_extra={"AGENTDBA_WEB_TOKEN": _TOKEN_DO_PAI_B14} if origem == "pai" else None,
    )
    run = dados["por_run"][0]
    resumo = (f"categoria={run['token_categoria']}, final={dados['token_categoria']}, "
              f"neto={dados['token_categoria_filho']}, excecoes={run['excecoes']}")
    assert run["excecoes"] == [] and run["sentinela"] == "1", resumo  # a carga entregou o resto do .env
    assert (run["token_categoria"], dados["token_categoria"], dados["token_categoria_filho"]) == (
        "AUSENTE", "AUSENTE", "AUSENTE"), resumo
    assert sentinela not in dados["stdout_resto"] and sentinela not in dados["stderr"], resumo
    assert dados["leituras_reais"] == []


@pytest.mark.parametrize("entrada", ["cli", "web"])
def test_b14_aviso_cita_o_nome_do_token_do_env_sem_o_valor(entrada, tmp_path):
    """B14, efeito declarado do plano: com o marcador, um AGENTDBA_WEB_TOKEN no .env passa a ser "sombreado" e o
    aviso B3 cita o nome da chave, nunca o valor; a variável não fica no ambiente."""
    dados = _rodar(entrada, tmp_path, f"AGENTDBA_WEB_TOKEN={_TOKEN_DO_ENV_B14}\nSENTINELA_FASE2=1\n",
                   token_sentinela=_TOKEN_DO_ENV_B14)
    run = dados["por_run"][0]
    resumo = f"avisos={dados['avisos']}, excecoes={run['excecoes']}, final={dados['token_categoria']}"
    assert run["excecoes"] == [] and run["sentinela"] == "1", resumo
    sombreados = [a for a in dados["avisos"] if _PREFIXO_SOMBREADAS in a]
    assert len(sombreados) == 1 and "AGENTDBA_WEB_TOKEN" in sombreados[0], resumo
    saidas = ("\n".join(dados["log_total"]) + dados["stderr"] + dados["stdout_resto"]
              + "".join(r["tela_texto"] for r in dados["por_run"]))
    assert _TOKEN_DO_ENV_B14 not in saidas, "valor do token do .env vazou"
    assert dados["token_categoria"] == "AUSENTE", resumo
    assert dados["leituras_reais"] == []
