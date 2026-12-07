"""Plano 1.11-ensaio-geral-ajustes, passo 2 (AJ10): embeddings só do cache local, sem download nem rede.

1. Subprocesso com a rede bloqueada: um `sitecustomize` (diretório temporário no PYTHONPATH) troca o
   `socket.socket.connect`, o `connect_ex` e o `socket.create_connection` por versões que registram e recusam todo
   destino que não é loopback. Controle positivo no início: uma conexão a 192.0.2.1:443 (TEST-NET-1) tem de ser
   bloqueada e registrada; sem isso, um hook que não carregou passaria por "nenhum destino". O filho importa a entrada
   real (CLI por `import main`, Web pelo `AppTest`, como em `test_carga_env_entrada.py`), com o guarda do `.env` real
   (`tests/_guarda_env.py`) e um `.env` fictício com `HF_HUB_OFFLINE=0`; o ambiente do filho também traz `0`.
   - cache presente: indexa uma base Chroma temporária e busca; a busca funciona e nenhum destino é registrado;
   - `HF_HOME` vazio: a exceção fixa aparece, sem download, e nenhum destino é registrado.
   Os destinos da subida da entrada ficam numa lista à parte: só a sonda de VPN da Web (porta 1521) é aceita.
2. Ordem: as atribuições de `HF_HUB_OFFLINE` e `TRANSFORMERS_OFFLINE` vêm antes do primeiro import de terceiros.
3. Revisão fixa, `local_files_only=True`, `model_name` do cache e `anonymized_telemetry=False`, por AST (sem importar
   o `rag_indexer`, que mexe no ambiente do processo).
4. A preparação do cache no `docs/OPERACAO.md` não passa pelos pontos de entrada.
"""
import ast
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
APP = RAIZ / "app.py"
MAIN = RAIZ / "src" / "main.py"
RAG_SEARCH = RAIZ / "src" / "tools" / "rag_search.py"
RAG_INDEXER = RAIZ / "src" / "tools" / "rag_indexer.py"
OPERACAO = RAIZ / "docs" / "OPERACAO.md"
REPO = "sentence-transformers/all-MiniLM-L6-v2"
REVISAO = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
TEXTO_FIXO = "cache do modelo de embeddings ausente; rode a preparação offline"
_PREFIXOS = ("ORACLE_", "EMAIL_", "GEMINI_")
_CACHE_HF = ("HF_HOME", "HF_HUB_CACHE", "HUGGINGFACE_HUB_CACHE", "SENTENCE_TRANSFORMERS_HOME", "TRANSFORMERS_CACHE")

_SITECUSTOMIZE = r'''
import ipaddress
import socket

DESTINOS = []


class RedeBloqueadaNoTeste(OSError):
    pass


def _loopback(endereco):
    if not isinstance(endereco, tuple) or not endereco:
        return True  # AF_UNIX e afins: não é rede
    host = endereco[0]
    if isinstance(host, bytes):
        host = host.decode("ascii", "replace")
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(str(host).split("%")[0]).is_loopback
    except ValueError:
        return False


def _recusar(endereco):
    DESTINOS.append(repr(endereco)[:200])
    raise RedeBloqueadaNoTeste("rede bloqueada pelo teste")


_connect = socket.socket.connect
_connect_ex = socket.socket.connect_ex
_create_connection = socket.create_connection


def _connect_vigiado(self, endereco):
    if not _loopback(endereco):
        _recusar(endereco)
    return _connect(self, endereco)


def _connect_ex_vigiado(self, endereco):
    if not _loopback(endereco):
        _recusar(endereco)
    return _connect_ex(self, endereco)


def _create_connection_vigiado(endereco, *args, **kwargs):
    if not _loopback(endereco):
        _recusar(endereco)
    return _create_connection(endereco, *args, **kwargs)


socket.socket.connect = _connect_vigiado
socket.socket.connect_ex = _connect_ex_vigiado
socket.create_connection = _create_connection_vigiado
'''

_FILHO = r'''
import importlib, json, os, sys, traceback
from pathlib import Path
raiz, modo, caso, tmp, ficticio = sys.argv[1:6]
sitecustomize = sys.modules.get("sitecustomize")  # só vale o carregado pelo site, nunca um import explícito
if sitecustomize is None or not hasattr(sitecustomize, "RedeBloqueadaNoTeste"):
    print(json.dumps({"sitecustomize": None}))
    sys.exit(0)
import socket

saida = {"sitecustomize": os.path.abspath(sitecustomize.__file__), "controle": [], "erros": []}
for forma in ("create_connection", "connect"):
    try:
        if forma == "create_connection":
            socket.create_connection(("192.0.2.1", 443), timeout=1)
        else:
            s = socket.socket()
            s.settimeout(1)
            try:
                s.connect(("192.0.2.1", 443))
            finally:
                s.close()
        saida["controle"].append([forma, "SEM_BLOQUEIO"])
    except sitecustomize.RedeBloqueadaNoTeste:
        saida["controle"].append([forma, "BLOQUEADA"])
    except Exception as exc:
        saida["controle"].append([forma, type(exc).__name__])
saida["controle_registrados"] = list(sitecustomize.DESTINOS)
del sitecustomize.DESTINOS[:]  # a lista avaliada não leva o controle positivo

sys.path.insert(0, raiz)
sys.path.insert(0, os.path.join(raiz, "src"))
from tests._guarda_env import instalar
registro = instalar(setattr, os.path.join(raiz, ".env"), ficticio)
saida["hub_antes_da_entrada"] = "huggingface_hub" in sys.modules
try:
    if modo == "cli":
        import main  # noqa: F401
    else:
        from streamlit.testing.v1 import AppTest
        saida["hub_antes_da_entrada"] = "huggingface_hub" in sys.modules
        # Plano 1.11-b7, P2' (troca de harness, declarada): token do lançador e arquivo de entrada com LOCALAPPDATA no
        # tmp só em volta da subida (restaurado antes da RAG), Host e Origin de loopback e o k certo na 1ª URL.
        from tests import _entrada_web as _ew
        _lad_original = os.environ.get("LOCALAPPDATA")
        os.environ["LOCALAPPDATA"] = os.path.join(tmp, "localappdata")
        _token_web = _ew.novo_token()
        _ew.gravar_arquivo(os.environ["LOCALAPPDATA"], _token_web)
        os.environ[_ew.VARIAVEL_TOKEN] = _token_web
        _ew.instalar_contexto(setattr, _ew.cabecalhos_loopback())
        try:
            at = AppTest.from_file(os.path.join(raiz, "app.py"), default_timeout=120)
            at.query_params["k"] = _token_web
            at.run()
        finally:
            if _lad_original is None:
                os.environ.pop("LOCALAPPDATA", None)
            else:
                os.environ["LOCALAPPDATA"] = _lad_original
        saida["web_liberada"] = _ew.CHAVE_SESSAO in at.session_state
        saida["excecoes_app"] = [str(e.value)[:200] for e in at.exception]
    saida["env"] = [os.environ.get("HF_HUB_OFFLINE"), os.environ.get("TRANSFORMERS_OFFLINE"),
                    os.environ.get("SENTINELA_AJ10")]
    import huggingface_hub.constants as hc
    saida["hf_offline_constante"] = bool(hc.HF_HUB_OFFLINE)
    saida["destinos_entrada"] = list(sitecustomize.DESTINOS)  # subida da entrada (a Web sonda a VPN na 1521)
    del sitecustomize.DESTINOS[:]
    rag = sys.modules["tools.rag_search"]
    indexer = importlib.import_module("tools.rag_indexer")
    if caso == "cache":
        scripts = Path(tmp) / "scripts"
        scripts.mkdir()
        (scripts / "bloqueio.sql").write_text(
            "-- Sessões bloqueadoras e bloqueio de linha (locks)\nSELECT sid, blocking_session FROM v$session;\n",
            encoding="utf-8")
        saida["chunks"] = indexer.indexar_base_conhecimento(pasta_scripts=scripts, pasta_chroma=Path(tmp) / "chroma")
        rag.CHROMA_DB_DIR = Path(tmp) / "chroma"
    else:
        for modulo in (rag, indexer):
            try:
                modulo._caminho_modelo_local()
                saida.setdefault("excecao", []).append("SEM_EXCECAO")
            except Exception as exc:
                saida.setdefault("excecao", []).append([type(exc).__name__, str(exc)])
        (Path(tmp) / "chroma_vazio").mkdir()
        rag.CHROMA_DB_DIR = Path(tmp) / "chroma_vazio"
    rag._EMBEDDINGS_INSTANCE = None
    rag._VECTORSTORE_INSTANCE = None
    resultado = json.loads(rag.buscar_script_interno("bloqueio de linha lock"))
    saida["busca"] = [resultado.get("status"), resultado.get("total_encontrado"), resultado.get("mensagem")]
except BaseException as exc:
    saida["erros"].append(type(exc).__name__ + ": " + str(exc)[:300] + " | " + traceback.format_exc()[-600:])
saida["destinos"] = list(sitecustomize.DESTINOS)
saida["leituras_env_reais"] = len(registro.leituras_env_reais)
print("\n" + json.dumps(saida, ensure_ascii=False))
'''


def _cache_presente() -> bool:
    try:
        from huggingface_hub import snapshot_download

        snapshot_download(repo_id=REPO, revision=REVISAO, local_files_only=True)
        return True
    except Exception:
        return False


def _rodar(modo, caso, tmp_path):
    sc = tmp_path / "sc"
    sc.mkdir()
    (sc / "sitecustomize.py").write_text(_SITECUSTOMIZE, encoding="utf-8")
    ficticio = tmp_path / "ficticio.env"
    ficticio.write_text("HF_HUB_OFFLINE=0\nTRANSFORMERS_OFFLINE=0\nSENTINELA_AJ10=1\n", encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.startswith(_PREFIXOS)}
    for chave in ("OPS_KILL_PKG_VERSAO", "PYTHONSTARTUP", "PYTHONNOUSERSITE"):
        env.pop(chave, None)
    env["PYTHONPATH"] = str(sc)
    env["HF_HUB_OFFLINE"] = "0"  # o topo da entrada tem de forçar o "1"
    env["TRANSFORMERS_OFFLINE"] = "0"
    env["AGENTDBA_LOG_DIR"] = str(tmp_path / "log")
    env["SCRIPTS_REGISTRY_PATH"] = str(RAIZ / "registry" / "test_scripts.yaml")
    env["PYTHONIOENCODING"] = "utf-8"
    if caso == "vazio":
        for chave in _CACHE_HF:
            env.pop(chave, None)
        (tmp_path / "hf_vazio").mkdir()
        env["HF_HOME"] = str(tmp_path / "hf_vazio")
    res = subprocess.run(
        [sys.executable, "-c", _FILHO, str(RAIZ), modo, caso, str(tmp_path), str(ficticio)],
        capture_output=True, text=True, encoding="utf-8", env=env, timeout=600, cwd=str(tmp_path),
    )
    linhas = res.stdout.strip().splitlines()
    assert res.returncode == 0 and linhas, f"filho falhou (rc={res.returncode}): {res.stderr[-800:]}"
    return json.loads(linhas[-1]), sc


def _conferir_comum(dados, sc):
    # Controle positivo: o hook carregou pelo site (do diretório do teste) e bloqueia e registra o destino externo.
    assert dados["sitecustomize"] is not None, "o sitecustomize do teste não carregou (-S, -I ou outro antes)"
    assert Path(dados["sitecustomize"]) == sc / "sitecustomize.py", dados["sitecustomize"]
    assert dados["controle"] == [["create_connection", "BLOQUEADA"], ["connect", "BLOQUEADA"]], dados["controle"]
    assert len(dados["controle_registrados"]) == 2, dados["controle_registrados"]
    assert all("192.0.2.1" in d for d in dados["controle_registrados"]), dados["controle_registrados"]
    assert dados["erros"] == [], dados["erros"]
    assert dados["leituras_env_reais"] == 0
    assert dados["hub_antes_da_entrada"] is False
    # Valor forçado: nem o "0" do ambiente nem o do .env fictício (carregado: sentinela) reabrem o download.
    assert dados["env"] == ["1", "1", "1"], dados["env"]
    assert dados["hf_offline_constante"] is True
    # Na subida, só a sonda de VPN da Web (porta do Oracle, sem host no .env fictício); nada do HF Hub.
    sonda_vpn = "('NAO_CONFIGURADO', 1521)"
    assert all(d == sonda_vpn for d in dados["destinos_entrada"]), dados["destinos_entrada"]


@pytest.mark.parametrize("modo", ["cli", "web"])
def test_busca_com_cache_sem_rede(modo, tmp_path):
    if not _cache_presente():
        pytest.skip(f"snapshot de {REPO} na revisão {REVISAO} ausente no cache local (preparação: docs/OPERACAO.md §5)")
    dados, sc = _rodar(modo, "cache", tmp_path)
    _conferir_comum(dados, sc)
    if modo == "web":  # plano 1.11-b7, P2': a subida passou da checagem da entrada (a sonda de VPN é da barra lateral)
        assert dados["web_liberada"] is True, dados.get("excecoes_app")
    assert dados["chunks"] >= 1
    assert dados["busca"][0] == "sucesso" and dados["busca"][1] >= 1, dados["busca"]
    assert dados["destinos"] == [], f"conexão de saída durante a RAG: {dados['destinos']}"


@pytest.mark.parametrize("modo", ["cli", "web"])
def test_cache_ausente_da_excecao_fixa_sem_download(modo, tmp_path):
    dados, sc = _rodar(modo, "vazio", tmp_path)
    _conferir_comum(dados, sc)
    if modo == "web":  # plano 1.11-b7, P2': a subida passou da checagem da entrada (a sonda de VPN é da barra lateral)
        assert dados["web_liberada"] is True, dados.get("excecoes_app")
    assert dados["excecao"] == [["CacheEmbeddingsAusente", TEXTO_FIXO]] * 2, dados["excecao"]
    assert dados["busca"] == ["erro", None, "Erro CacheEmbeddingsAusente."], dados["busca"]
    assert dados["destinos"] == [], f"tentativa de download: {dados['destinos']}"


# --- 2. Ordem no topo das entradas -----------------------------------------------------------------------------
def _atribuicao_forcada(no, chave):
    """`os.environ["<chave>"] = "1"` no nível do módulo."""
    if not (isinstance(no, ast.Assign) and len(no.targets) == 1 and isinstance(no.targets[0], ast.Subscript)):
        return False
    alvo = no.targets[0]
    return (ast.unparse(alvo.value) == "os.environ" and isinstance(alvo.slice, ast.Constant)
            and alvo.slice.value == chave and isinstance(no.value, ast.Constant) and no.value.value == "1")


def _e_terceiros(no):
    if isinstance(no, ast.Import):
        nomes = [a.name for a in no.names]
    elif isinstance(no, ast.ImportFrom):
        if no.level:
            return True
        nomes = [no.module or ""]
    else:
        return False
    return any(n.split(".")[0] not in sys.stdlib_module_names for n in nomes)


@pytest.mark.parametrize("arquivo", [APP, MAIN, RAG_INDEXER], ids=lambda p: p.name)
def test_offline_forcado_antes_do_primeiro_import_de_terceiros(arquivo):
    corpo = ast.parse(arquivo.read_text(encoding="utf-8")).body
    primeiro_terceiro = next(i for i, no in enumerate(corpo) if _e_terceiros(no))
    for chave in ("HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE"):
        posicoes = [i for i, no in enumerate(corpo) if _atribuicao_forcada(no, chave)]
        assert len(posicoes) == 1, f"{arquivo.name}: {chave} sem a atribuição forçada única no módulo"
        assert posicoes[0] < primeiro_terceiro, f"{arquivo.name}: {chave} depois de um import de terceiros"


# --- 3. Revisão fixa, cache local e telemetria ------------------------------------------------------------------
def _chamadas(arvore, nome):
    return [n for n in ast.walk(arvore) if isinstance(n, ast.Call)
            and (getattr(n.func, "id", None) == nome or getattr(n.func, "attr", None) == nome)]


def _kw(chamada):
    return {k.arg: k.value for k in chamada.keywords}


@pytest.mark.parametrize("arquivo", [RAG_SEARCH, RAG_INDEXER], ids=lambda p: p.name)
def test_revisao_fixa_cache_local_e_sem_telemetria(arquivo):
    arvore = ast.parse(arquivo.read_text(encoding="utf-8"))
    constantes = {n.targets[0].id: n.value.value for n in arvore.body if isinstance(n, ast.Assign)
                  and isinstance(n.targets[0], ast.Name) and isinstance(n.value, ast.Constant)}
    assert constantes.get("EMBEDDING_MODEL_REPO") == REPO
    assert constantes.get("EMBEDDING_MODEL_REVISAO") == REVISAO
    assert constantes.get("TEXTO_CACHE_EMBEDDINGS_AUSENTE") == TEXTO_FIXO
    assert "EMBEDDING_MODEL_NAME" not in constantes

    (snap,) = _chamadas(arvore, "snapshot_download")
    kw = _kw(snap)
    assert ast.unparse(kw["repo_id"]) == "EMBEDDING_MODEL_REPO"
    assert ast.unparse(kw["revision"]) == "EMBEDDING_MODEL_REVISAO"
    assert isinstance(kw["local_files_only"], ast.Constant) and kw["local_files_only"].value is True

    embeddings = _chamadas(arvore, "HuggingFaceEmbeddings")
    assert embeddings and all(ast.unparse(_kw(c).get("model_name")) == "_caminho_modelo_local()" for c in embeddings)

    settings = _chamadas(arvore, "Settings")
    assert settings, f"{arquivo.name}: nenhum Settings do Chroma"
    for chamada in settings:
        valor = _kw(chamada).get("anonymized_telemetry")
        assert isinstance(valor, ast.Constant) and valor.value is False, f"{arquivo.name}:{chamada.lineno}"


@pytest.mark.parametrize("arquivo", [APP, MAIN, RAG_SEARCH, RAG_INDEXER], ids=lambda p: p.name)
def test_nenhum_caminho_absoluto_do_cache(arquivo):
    texto = arquivo.read_text(encoding="utf-8")
    for proibido in ("Users\\", "Users/", ".cache", "snapshots"):
        assert proibido not in texto, f"{arquivo.name} cita {proibido!r}"


# --- 4. Preparação documentada fora dos pontos de entrada -------------------------------------------------------
def test_preparacao_do_cache_fora_dos_pontos_de_entrada():
    texto = OPERACAO.read_text(encoding="utf-8")
    secao = texto[texto.index("## 5. "):]
    secao = secao[:secao.index("\n## ", 1)] if "\n## " in secao[1:] else secao
    assert REVISAO in secao and REPO in secao
    assert "HF_HUB_OFFLINE=0" in secao
    assert re.search(r"snapshot_download|hf download", secao)
    for proibido in ("rag_indexer", "app.py", "src.main", "src/main.py", "src\\main.py", "streamlit run"):
        assert proibido not in secao, f"a preparação não pode passar por {proibido!r}"
