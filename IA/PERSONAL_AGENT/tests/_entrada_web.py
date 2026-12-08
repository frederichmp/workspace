"""Plano 1.11-b7, P2': preparo da entrada da Web para os harnesses AppTest (montar_web, _rodar e o filho da RAG).

O app.py só libera a sessão com o token do lançador (variável + arquivo de entrada em %LOCALAPPDATA%) e com a Origin
da conexão igual à origem de loopback do Host. O AppTest não semeia cabeçalhos (`app_test.py`: "headers, cookies,
and ip_address come from the session's client instead"); por isso o harness troca
`streamlit.runtime.context._get_client_context`, que a property `st.context.headers` procura no módulo a cada uso.

Usado também pelo script do subprocesso (`tests/test_carga_env_entrada.py`), com a raiz no sys.path. Nunca chama
interpretador nem shell: quem troca LOCALAPPDATA aqui é só o processo corrente (L1 do plano 1.11-b7).
"""
import secrets
import types
from pathlib import Path

VARIAVEL_TOKEN = "AGENTDBA_WEB_TOKEN"
ATRIBUTO_ESTADO = "_personal_agent_entrada_web"
CHAVE_SESSAO = "_b7_sessao_autenticada"
PORTA_PADRAO = 8501


def novo_token() -> str:
    return secrets.token_urlsafe(32)  # 43 caracteres base64url, como o lançador


def arquivo_de_entrada(localappdata) -> Path:
    return Path(localappdata) / "AgentDBA" / "run" / "web_entrada.url"


def gravar_arquivo(localappdata, token, porta=PORTA_PADRAO) -> Path:
    """Grava o arquivo de entrada no formato do lançador."""
    arquivo = arquivo_de_entrada(localappdata)
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    arquivo.write_text(f"[InternetShortcut]\nURL=http://127.0.0.1:{porta}/?k={token}\n", encoding="ascii")
    return arquivo


def cabecalhos_loopback(porta=PORTA_PADRAO, host="127.0.0.1"):
    return [("Host", f"{host}:{porta}"), ("Origin", f"http://{host}:{porta}")]


def cabecalhos_hostis(porta=PORTA_PADRAO):
    """Página de outra origem local abrindo o WebSocket da Web (B7): Host de loopback, Origin de outra porta."""
    return [("Host", f"127.0.0.1:{porta}"), ("Origin", "http://localhost:9999")]


class ContextoFalso:
    """Cliente falso da sessão: `cabecalhos` é mutável, para o teste trocar a conexão entre os reruns."""

    def __init__(self, cabecalhos):
        self.cabecalhos = list(cabecalhos)

    def __call__(self):
        return types.SimpleNamespace(headers=list(self.cabecalhos))


def instalar_contexto(setattr_, cabecalhos):
    """Troca o `_get_client_context` do streamlit por um ContextoFalso. `setattr_` é o monkeypatch.setattr no
    pytest, ou o setattr simples no subprocesso descartável. Devolve o ContextoFalso."""
    import streamlit.runtime.context as contexto

    falso = ContextoFalso(cabecalhos)
    setattr_(contexto, "_get_client_context", falso)
    return falso
