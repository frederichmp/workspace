"""Plano 1.11-b7, P2' (B7; emenda E1): entrada da Web com token por processo e checagem a cada rerun.

- AppTest (fixture `montar_web` do tests/test_fluxo_web.py): sessão sem k válido, sem token carregado ou com Origin
  fora da origem de loopback para no st.stop(), sem widget, aviso, reconciliador, ferramenta nem traceback; com o k
  certo, o fluxo segue, a query string fica limpa e a marca vai para uma chave que nenhum widget usa.
- E1.4: a retomada da sessão autenticada vinda de outra Origin, com o botão de aprovar clicado, para sem decidir nada.
- E1.5: a reconexão legítima (mesma sessão, Origin certa, sem k) segue autenticada e decide.
- Subprocesso (`_rodar` do tests/test_carga_env_entrada.py): o token não vai ao stdout, ao stderr nem ao log, e sai do
  os.environ depois da leitura.
- Lançador tools/preparar_entrada_web.ps1 nos dois motores (pwsh 7 e Windows PowerShell 5.1). Motor ausente é falha,
  não skip (C006, X1). O LOCALAPPDATA é trocado DENTRO do motor, nunca no processo que o inicia (L1).
- L1: harness que troca LOCALAPPDATA nunca chama python/py/pip pelo nome.
- P2'' (emenda E2'): a checagem vem antes da carga do .env; a conexão recusada não dispara a carga, o basicConfig
  nem os imports do projeto, e não recebe a exceção de uma carga que falha. As cenas de recusa passam
  espera_carga=False ao montar_web (C010, E2'.8): o teardown exige que a carga do .env não rodou.
- P2''' (emenda E2''): um AGENTDBA_WEB_TOKEN vindo do .env sai do ambiente do app e dos filhos, sem trocar o token
  do processo nem derrubar a entrada.
"""
import ast
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from tests import _entrada_web as _ew
from tests.fakes_oracle import _linha_alvo
from tests.test_fluxo_web import (  # noqa: F401  (fixtures do harness da Web)
    _ate_painel_hitl,
    _decidir,
    montar_web,
    snapshot_logs_reais,
)

RAIZ = Path(__file__).resolve().parent.parent
LANCADOR = RAIZ / "tools" / "preparar_entrada_web.ps1"
MENSAGEM = (
    "Entrada da Web recusada. Abra a Web pelo arquivo de entrada gerado pelo lançador "
    "(docs/OPERACAO.md, seção 4)."
)
HOSTIL = [("Host", "127.0.0.1:8501"), ("Origin", "http://localhost:9999")]


# ---- apoio -------------------------------------------------------------------------------------------------------

def _cenario(montar_web, monkeypatch, espera_carga=True):
    """Cenário do fluxo HITL com o reconciliador contado (o app reimporta o nome a cada rerun). `espera_carga=False`
    só nas cenas de recusa (E2'.8): o teardown do montar_web passa a exigir que a carga do .env NÃO rodou."""
    linha = _linha_alvo()
    amb = montar_web([linha, linha], status_pkg="ENCERRADA", espera_carga=espera_carga)
    import tools.oracle_dba as od

    amb.reconciliacoes = []
    original = od.reconciliar_intencoes_orfas

    def _contado(*a, **k):
        amb.reconciliacoes.append(1)
        return original(*a, **k)

    monkeypatch.setattr(od, "reconciliar_intencoes_orfas", _contado)
    return amb


def _lock(amb):
    return amb.log_aprovacao.with_name(amb.log_aprovacao.name + ".lock")


def _parou(amb):
    """Parou na checagem: só o erro fixo; nada do app depois dela; sem traceback; nada gravado nem chamado."""
    at = amb.at
    assert not at.exception, [e.value for e in at.exception]
    assert [e.value for e in at.error] == [MENSAGEM]
    assert len(at.chat_input) == 0 and len(at.button) == 0 and len(at.text_input) == 0
    assert len(at.warning) == 0 and len(at.caption) == 0 and len(at.title) == 0
    assert amb.reconciliacoes == []
    assert not amb.log_aprovacao.exists() and not _lock(amb).exists()
    assert amb.mensagens_llm == [] and amb.oracle.conexoes == [] and amb.emails == []
    assert _ew.CHAVE_SESSAO not in at.session_state
    assert amb.cargas == []  # E2': a recusa para antes da carga do .env


def _liberou(amb):
    at = amb.at
    assert not at.exception, [e.value for e in at.exception]
    assert MENSAGEM not in [e.value for e in at.error]
    assert len(at.chat_input) == 1
    assert at.session_state[_ew.CHAVE_SESSAO] is True


# ---- k da URL ----------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("caso", [
    "sem_k", "k_vazio", "k_errado", "k_de_outro_processo", "k_prefixo", "k_com_sufixo",
    "k_repetido_certo_primeiro", "k_repetido_certo_ultimo", "k_repetido_dois_certos",
])
def test_k_invalido_para_antes_de_tudo(montar_web, monkeypatch, caso):
    amb = _cenario(montar_web, monkeypatch, espera_carga=False)
    token, outro = amb.token, _ew.novo_token()
    valores = {
        "sem_k": None, "k_vazio": "", "k_errado": "x", "k_de_outro_processo": outro,
        "k_prefixo": token[:-1], "k_com_sufixo": token + "A",
        "k_repetido_certo_primeiro": [token, outro], "k_repetido_certo_ultimo": [outro, token],
        "k_repetido_dois_certos": [token, token],
    }
    if valores[caso] is None:
        amb.at.query_params.pop("k")
    else:
        amb.at.query_params["k"] = valores[caso]
    amb.at.run()
    _parou(amb)
    amb.at.run()  # o rerun da mesma sessão continua parado
    _parou(amb)


def test_k_certo_libera_limpa_a_query_e_marca_a_sessao(montar_web, monkeypatch):
    amb = _cenario(montar_web, monkeypatch)
    amb.at.run()
    _liberou(amb)
    assert amb.at.query_params == {}, amb.at.query_params
    assert _ew.VARIAVEL_TOKEN not in os.environ  # o app retirou a variável depois da leitura
    chaves_de_widget = {w.key for w in list(amb.at.button) + list(amb.at.text_input)}
    assert _ew.CHAVE_SESSAO not in chaves_de_widget
    amb.at.run()
    amb.at.run()
    _liberou(amb)
    assert len(amb.reconciliacoes) == 1  # uma vez por sessão, só autenticada


def test_autenticacao_e_por_sessao_nao_por_processo(montar_web, monkeypatch):
    """A1 da C7 do P2': outra sessão do mesmo processo, já com uma autenticada e com Host/Origin de loopback (outro
    usuário da máquina forja os dois), só entra com o próprio k. Controle positivo: com o k, a 2ª sessão entra."""
    from streamlit.testing.v1 import AppTest

    from tests.test_fluxo_web import APP

    amb = _cenario(montar_web, monkeypatch)
    amb.at.run()
    _liberou(amb)

    def _arquivos():
        return [(p.exists(), p.read_bytes() if p.exists() else None) for p in (amb.log_aprovacao, _lock(amb))]

    antes = _arquivos()
    outra = AppTest.from_file(str(APP), default_timeout=30)
    outra.run()
    assert not outra.exception, [e.value for e in outra.exception]
    assert [e.value for e in outra.error] == [MENSAGEM]
    assert len(outra.chat_input) == 0 and len(outra.button) == 0 and len(outra.text_input) == 0
    assert _ew.CHAVE_SESSAO not in outra.session_state
    assert _arquivos() == antes and len(amb.reconciliacoes) == 1

    outra.query_params["k"] = amb.token
    outra.run()
    assert not outra.exception and MENSAGEM not in [e.value for e in outra.error]
    assert len(outra.chat_input) == 1 and outra.session_state[_ew.CHAVE_SESSAO] is True
    assert len(amb.reconciliacoes) == 2  # uma por sessão autenticada
    amb.at.run()
    _liberou(amb)


# ---- token do processo -------------------------------------------------------------------------------------------

@pytest.mark.parametrize("caso", [
    "variavel_ausente", "formato_errado", "arquivo_ausente", "arquivo_divergente", "arquivo_com_duas_urls",
    "localappdata_ausente",
])
def test_sem_token_valido_toda_sessao_para(montar_web, monkeypatch, caso):
    amb = _cenario(montar_web, monkeypatch, espera_carga=False)
    arquivo = _ew.arquivo_de_entrada(amb.localappdata)
    if caso == "variavel_ausente":
        monkeypatch.delenv(_ew.VARIAVEL_TOKEN)
    elif caso == "formato_errado":
        monkeypatch.setenv(_ew.VARIAVEL_TOKEN, amb.token[:-1] + "=")
        amb.at.query_params["k"] = amb.token[:-1] + "="
    elif caso == "arquivo_ausente":
        arquivo.unlink()
    elif caso == "arquivo_divergente":
        _ew.gravar_arquivo(amb.localappdata, _ew.novo_token())
    elif caso == "arquivo_com_duas_urls":
        arquivo.write_text(arquivo.read_text(encoding="ascii") + f"URL=http://127.0.0.1:8501/?k={amb.token}\n",
                           encoding="ascii")
    else:
        monkeypatch.delenv("LOCALAPPDATA")
    amb.at.run()
    _parou(amb)
    assert _ew.VARIAVEL_TOKEN not in os.environ  # retirada também quando não vale


# ---- Origin da conexão -------------------------------------------------------------------------------------------

@pytest.mark.parametrize("caso, cabecalhos", [
    ("origin_hostil", HOSTIL),
    ("origin_mesmo_nome_outra_porta", [("Host", "127.0.0.1:8501"), ("Origin", "http://127.0.0.1:9999")]),
    ("origin_https", [("Host", "127.0.0.1:8501"), ("Origin", "https://127.0.0.1:8501")]),
    ("origin_ausente", [("Host", "127.0.0.1:8501")]),
    ("origin_vazia", [("Host", "127.0.0.1:8501"), ("Origin", "")]),
    ("origin_null", [("Host", "127.0.0.1:8501"), ("Origin", "null")]),
    ("origin_repetida", _ew.cabecalhos_loopback() + [("Origin", "http://localhost:9999")]),
    ("host_ausente", [("Origin", "http://127.0.0.1:8501")]),
    ("rebinding", [("Host", "evil.example:8501"), ("Origin", "http://evil.example:8501")]),
    ("sem_cabecalhos", []),
])
def test_origin_fora_da_loopback_para_mesmo_com_k_certo(montar_web, monkeypatch, caso, cabecalhos):
    amb = _cenario(montar_web, monkeypatch, espera_carga=False)
    amb.contexto.cabecalhos = cabecalhos
    amb.at.run()
    _parou(amb)


@pytest.mark.parametrize("host", ["127.0.0.1", "localhost"])
@pytest.mark.parametrize("porta", [8501, 8599])
def test_origens_acompanham_a_porta_efetiva(montar_web, monkeypatch, host, porta):
    """A porta vem do Host do handshake (C005, A8): não é um 8501 fixo."""
    amb = _cenario(montar_web, monkeypatch)
    amb.contexto.cabecalhos = _ew.cabecalhos_loopback(porta, host)
    amb.at.run()
    _liberou(amb)


# ---- E1.4 e E1.5: retomada da sessão autenticada -----------------------------------------------------------------

def test_e14_retomada_hostil_com_aprovar_clicado_para_e_e15_reconexao_legitima_decide(montar_web, monkeypatch):
    amb = _cenario(montar_web, monkeypatch)
    _ate_painel_hitl(amb)
    at = amb.at
    pendente = at.session_state.hitl_pendente
    registros, conexoes, llm = amb.registros(), list(amb.oracle.conexoes), len(amb.mensagens_llm)

    # E1.4: a mesma sessão (id retomado), agora com a Origin de outra página e o botão de aprovar marcado.
    amb.contexto.cabecalhos = HOSTIL
    at.text_input(key="input_hitl_aprovador").input("atacante")
    at.button(key="btn_hitl_approve").click().run()
    assert not at.exception, [e.value for e in at.exception]
    assert [e.value for e in at.error] == [MENSAGEM]
    assert len(at.button) == 0 and len(at.text_input) == 0 and len(at.chat_input) == 0
    assert amb.registros() == registros and amb.oracle.conexoes == conexoes and amb.emails == []
    assert len(amb.mensagens_llm) == llm
    assert at.session_state.hitl_pendente == pendente  # nada decidido

    # E1.5: a reconexão legítima (Origin certa, sem k na URL) segue autenticada, com o painel, e decide.
    amb.contexto.cabecalhos = _ew.cabecalhos_loopback()
    at.run()
    assert at.query_params == {}
    _liberou(amb)
    assert {b.key for b in at.button} >= {"btn_hitl_approve", "btn_hitl_abort"}
    _decidir(amb, "btn_hitl_approve", "dba_teste")
    assert amb.par_intencao_resultado()["decisao"] == "APROVADO"
    assert len(amb.reconciliacoes) == 1


# ---- subprocesso: o token não vaza -------------------------------------------------------------------------------

def test_token_fora_do_stdout_stderr_log_e_environ(tmp_path):
    from tests.test_carga_env_entrada import _rodar

    dados = _rodar("web", tmp_path, "SENTINELA_FASE2=1\n", runs=2, sessoes=2)
    token = dados["token_web"]
    assert token and len(token) == 43
    assert all(MENSAGEM not in r["tela_texto"] for r in dados["por_run"]), "a subida não passou da checagem"
    assert dados["token_web_no_environ"] is False
    assert token not in dados["stdout_resto"] and token not in dados["stderr"]
    assert not any(token in m for m in dados["log_total"])
    for arquivo in (tmp_path / "log").rglob("*"):
        if arquivo.is_file():
            assert token.encode() not in arquivo.read_bytes(), arquivo.name


# ---- P2'' (emenda E2'): checagem antes da carga do .env -----------------------------------------------------------

@pytest.mark.parametrize("conexao", ["hostil", "sem_k"])
@pytest.mark.parametrize("falha", ["leitura_permissionerror", "env_diretorio"])
def test_e2_recusada_nao_dispara_a_carga_nem_recebe_a_falha(tmp_path, conexao, falha):
    """E2' (R1 da C7 do P2'): com a carga do .env falhando, a conexão recusada para na checagem, antes da carga, do
    basicConfig e dos imports do projeto: nenhuma exceção chega a ela e nada disso roda. O operador autenticado
    continua vendo a mensagem inteira da carga (test_f4a e test_f4c do test_carga_env_entrada.py, variante web)."""
    from tests.test_carga_env_entrada import _rodar

    if falha == "leitura_permissionerror":
        dados = _rodar("web", tmp_path, "SENTINELA_FASE2=1\n", runs=2, conexao_web=conexao,
                       injecoes={"leitura": "PermissionError"})
    else:
        dados = _rodar("web", tmp_path, "", runs=2, conexao_web=conexao, ficticio_tipo="diretorio")
    runs = dados["por_run"]
    resumo = f"por_run={[(r['excecoes'], r['erro_tela'], r['tela_texto'][:200]) for r in runs]}, eventos={dados['eventos']}"
    for run in runs:
        assert run["excecoes"] == [], resumo  # nem a falha da carga nem traceback algum
        assert run["erro_tela"] == [MENSAGEM] and run["warning_tela"] == [], resumo  # só a recusa, nada mais
        assert "Carga do .env" not in run["tela_texto"], resumo
        assert run["sentinela"] == "AUSENTE", resumo
    assert dados["disparos"] == {}, resumo  # a injeção nunca foi alcançada
    assert dados["chamadas"] == [] and dados["chamadas_values"] == [], resumo  # load_dotenv/dotenv_values
    assert dados["leituras_efetivas_por_run"] == [0, 0] and dados["stats_por_run"] == [0, 0], resumo
    assert dados["aberturas_por_run"] == [[], []], resumo
    assert ["basicConfig"] not in dados["eventos"], resumo
    assert dados["destino_log"] == {"src": None, "tools": None}, resumo  # tools.oracle_dba não importado
    assert dados["log_total"] == [], resumo


def test_e2_checagem_antes_da_carga_do_env_e_dos_imports_do_projeto():
    """E2': a leitura do token e a checagem vêm logo depois dos imports de terceiros, antes do carga-env, do
    basicConfig, dos imports do projeto e do set_page_config. A carga do .env fica com o texto de sempre."""
    texto = (RAIZ / "app.py").read_text(encoding="utf-8")
    pos = {marca: texto.index(marca) for marca in (
        "from openai import OpenAI", "# >>> entrada-web", "# <<< entrada-web", "# >>> checagem-entrada-web",
        "# <<< checagem-entrada-web", "# >>> carga-env", "logging.basicConfig(", "st.set_page_config(",
    )}
    ordem = sorted(pos, key=pos.get)
    assert ordem == [
        "from openai import OpenAI", "# >>> entrada-web", "# <<< entrada-web", "# >>> checagem-entrada-web",
        "# <<< checagem-entrada-web", "# >>> carga-env", "logging.basicConfig(", "st.set_page_config(",
    ], ordem
    antes = texto[:pos["# <<< checagem-entrada-web"]]
    assert not re.search(r"^\s*(from|import)\s+(tools|src)\b", antes, re.MULTILINE)
    assert not re.search(r"\blogging\.|\bload_dotenv\b|\bdotenv_values\b|_ESTADO_ENV", antes[pos["# >>> entrada-web"]:])


# ---- P2''' (emenda E2''): token posto no .env -------------------------------------------------------------------

def test_e2b_token_do_env_fica_fora_do_ambiente_e_nao_derruba_a_entrada(tmp_path):
    """E2'' (O1 da C7 do P2''; C011): um AGENTDBA_WEB_TOKEN no .env (proibido pelo OPERACAO) entra pela carga depois
    da leitura do token do lançador. Ele sai do os.environ do app e não chega a um filho; não troca o token do
    processo nem derruba a entrada: a 2ª sessão, aberta depois da carga, entra com o k do lançador (E2''.1 a)."""
    from tests.test_carga_env_entrada import _rodar

    estatico = "E2b" + "x" * 40  # formato válido de token (43), mas não é o do lançador
    dados = _rodar("web", tmp_path, f"SENTINELA_FASE2=1\nAGENTDBA_WEB_TOKEN={estatico}\n", runs=2, sessoes=2,
                   checar_filho=True)
    runs = dados["por_run"]
    resumo = f"por_run={[(r['excecoes'], r['erro_tela']) for r in runs]}"
    assert dados["chamadas"] != [], "a carga do .env não rodou"  # o valor estático passou pelo load_dotenv
    for run in runs:
        assert run["excecoes"] == [] and MENSAGEM not in run["erro_tela"], resumo  # as 2 sessões entram nos 2 runs
        assert MENSAGEM not in run["tela_texto"], resumo
        assert run["sentinela"] == "1", resumo  # a carga entregou o resto do .env
    # O1 da C7 do P2''': numa asserção só, para o controle negativo mostrar o app e o filho juntos
    assert (dados["token_web_no_environ"], dados["token_web_no_filho"]) == (False, "False")
    assert estatico not in dados["stdout_resto"] and estatico not in dados["stderr"]
    assert not any(estatico in m for m in dados["log_total"])


# ---- lançador ----------------------------------------------------------------------------------------------------

def _motor(nome):
    motor = shutil.which(nome)
    assert motor is not None, f"{nome} ausente: PARE pelo plano 1.11-b7 (C006, X1), sem skip novo"
    return motor


def _ps_literal(valor):
    return "'" + str(valor).replace("'", "''") + "'"


def _rodar_lancador(nome_motor, corpo):
    """O LOCALAPPDATA do processo do motor é o real (o motor é um alias do WindowsApps, L1); só o corpo o troca."""
    env = {k: v for k, v in os.environ.items() if k.upper() not in ("ORACLE_SANDBOX", _ew.VARIAVEL_TOKEN)}
    return subprocess.run(
        [_motor(nome_motor), "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", corpo],
        capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, timeout=120, cwd=str(RAIZ),
    )


@pytest.mark.parametrize("nome_motor", ["pwsh", "powershell"])
def test_lancador_grava_o_arquivo_define_a_variavel_e_nao_imprime_o_token(tmp_path, nome_motor):
    lad = tmp_path / "lad"
    corpo = (
        f"$env:LOCALAPPDATA = {_ps_literal(lad)}; $ErrorActionPreference = 'Continue'; "
        f". {_ps_literal(LANCADOR)}; "
        "$vazou = @(Get-Variable -Scope Global -Name token, buf, rng, dir, arq -ErrorAction SilentlyContinue).Count; "
        "$r = [ordered]@{ eap = [string]$ErrorActionPreference; vazou = $vazou; "
        "  var = $env:AGENTDBA_WEB_TOKEN -match '^[A-Za-z0-9_-]{43}$'; "
        "  igual = (Get-Content -LiteralPath (Join-Path $env:LOCALAPPDATA 'AgentDBA\\run\\web_entrada.url'))[1] "
        "          -ceq ('URL=http://127.0.0.1:8501/?k=' + $env:AGENTDBA_WEB_TOKEN) }; "
        "Write-Output ('JSON=' + ($r | ConvertTo-Json -Compress))"
    )
    res = _rodar_lancador(nome_motor, corpo)
    assert res.returncode == 0, res.stderr[-600:]
    arquivo = _ew.arquivo_de_entrada(lad)
    linhas = arquivo.read_bytes().decode("ascii").splitlines()
    assert len(linhas) == 2 and linhas[0] == "[InternetShortcut]", linhas
    m = re.fullmatch(r"URL=http://127\.0\.0\.1:8501/\?k=([A-Za-z0-9_-]{43})", linhas[1])
    assert m, "URL fora do formato"
    token = m.group(1)
    saida = res.stdout.splitlines()
    estado = json.loads(next(x for x in saida if x.startswith("JSON="))[5:])
    assert estado == {"eap": "Continue", "vazou": 0, "var": True, "igual": True}, estado
    # Imprime só o caminho, nunca o token nem a URL.
    assert [x for x in saida if not x.startswith("JSON=")] == [f"Entrada da Web: {arquivo}"]
    assert token not in res.stdout and token not in res.stderr and "?k=" not in res.stdout

    # Segunda chamada no mesmo motor sobrescreve com outro token (um por subida).
    res2 = _rodar_lancador(nome_motor, f"$env:LOCALAPPDATA = {_ps_literal(lad)}; . {_ps_literal(LANCADOR)}")
    assert res2.returncode == 0, res2.stderr[-600:]
    assert arquivo.read_text(encoding="ascii").splitlines()[1] != linhas[1]

    # D1 [C]: só a ACL herdada do perfil (o lançador não chama icacls nem muda ACL).
    acl = subprocess.run(["icacls", str(arquivo)], capture_output=True, text=True, errors="replace", timeout=60)
    entradas = [m.group(1) for linha in acl.stdout.splitlines()
                if (m := re.search(r":((?:\([A-Z,]+\))+)\s*$", linha))]
    assert entradas and all("(I)" in e for e in entradas), acl.stdout


@pytest.mark.parametrize("nome_motor", ["pwsh", "powershell"])
def test_lancador_sem_localappdata_falha_e_tira_a_variavel_antiga(tmp_path, nome_motor):
    corpo = (
        "$env:AGENTDBA_WEB_TOKEN = 'token_antigo_de_outra_subida'; $env:LOCALAPPDATA = $null; "
        f"try {{ . {_ps_literal(LANCADOR)} }} catch {{ Write-Output 'FALHOU' }}; "
        "Write-Output ('VAR=' + [bool]$env:AGENTDBA_WEB_TOKEN)"
    )
    res = _rodar_lancador(nome_motor, corpo)
    assert "FALHOU" in res.stdout.splitlines(), res.stdout + res.stderr[-400:]
    assert "VAR=False" in res.stdout.splitlines(), res.stdout


def test_lancador_so_usa_api_comum_aos_dois_motores():
    texto = LANCADOR.read_text(encoding="utf-8")
    codigo = "\n".join(x for x in texto.splitlines() if not x.lstrip().startswith("#"))
    assert "RandomNumberGenerator]::Create()" in codigo and "GetBytes($buf)" in codigo
    assert "::Fill" not in codigo and not re.search(r"GetBytes\(\s*\d", codigo)
    assert "icacls" not in codigo.lower() and ".env" not in codigo
    assert not re.search(r"Write-(Output|Host|Verbose|Information)[^\n]*\$token", codigo)


# ---- L1: harness que troca LOCALAPPDATA não chama o interpretador pelo alias -------------------------------------

_HARNESS_L1 = ("tests/test_carga_env_entrada.py", "tests/test_fluxo_web.py", "tests/test_rag_offline.py",
               "tests/test_entrada_web.py", "tests/_entrada_web.py")
_NOMES_ALIAS = {"python", "python.exe", "python3", "python3.exe", "py", "py.exe", "pip", "pip.exe", "pythonw",
                "pythonw.exe"}


def _primeiro_do_comando(chamada):
    if not chamada.args:
        return None
    alvo = chamada.args[0]
    if isinstance(alvo, (ast.List, ast.Tuple)) and alvo.elts:
        return alvo.elts[0]
    return alvo


def test_l1_harness_nunca_chama_python_pelo_nome():
    """L1 (C007): o interpretador real não é o alias do WindowsApps, e todo subprocesso dos harnesses que trocam
    LOCALAPPDATA começa por sys.executable ou por um motor resolvido (nunca python/py/pip pelo nome)."""
    assert Path(sys.executable).parent.name.lower() != "windowsapps", sys.executable
    achados = []
    for rel in _HARNESS_L1:
        arvore = ast.parse((RAIZ / rel).read_text(encoding="utf-8"))
        lista_propria = {id(c) for no in arvore.body if isinstance(no, ast.Assign)
                         and [ast.unparse(t) for t in no.targets] == ["_NOMES_ALIAS"] for c in ast.walk(no)}
        for no in ast.walk(arvore):
            if id(no) in lista_propria:
                continue
            if isinstance(no, ast.Constant) and isinstance(no.value, str) and no.value.lower() in _NOMES_ALIAS:
                achados.append((rel, no.lineno, no.value))
            # R4 da C7 do P2': também check_call e os.system.
            if isinstance(no, ast.Call) and getattr(no.func, "attr", None) in (
                    "run", "Popen", "call", "check_output", "check_call", "system"):
                primeiro = _primeiro_do_comando(no)
                if primeiro is not None and ast.unparse(primeiro) not in ("sys.executable", "_motor(nome_motor)",
                                                                           "'icacls'", "motor", "args"):
                    achados.append((rel, no.lineno, ast.unparse(primeiro)))
    assert achados == [], achados
