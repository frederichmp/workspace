"""Plano 1.11-ensaio-geral-ajustes, passo 1 (AJ8): a Web (Streamlit) escuta só em loopback.

Três camadas, porque o Streamlit lê o `.streamlit/config.toml` da pasta onde o processo começa (não da pasta do
`app.py`) e a opção `--server.address` e a variável `STREAMLIT_SERVER_ADDRESS` têm precedência sobre o arquivo:
1. o `config.toml` versionado com endereço de loopback, porta 8501, `headless` e sem telemetria;
2. todo comando de subida citado (roteiro, docstring do `app.py`, `docs/OPERACAO.md`) com `--server.address 127.0.0.1`
   e `--server.port 8501`, e nenhum outro valor dessas opções;
3. o código não sobrescreve o endereço (`st.set_option`, `server.address` ou `STREAMLIT_SERVER_*`).
A ausência de `STREAMLIT_SERVER_ADDRESS` no ambiente é conferida pelo `pre_ambiente.ps1` (passo 4).
"""
import ast
import ipaddress
import re
import tomllib
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CONFIG = RAIZ / ".streamlit" / "config.toml"
ROTEIRO = RAIZ / "docs" / "entregas" / "1.11" / "sqlv2" / "roteiro_janela.md"
OPERACAO = RAIZ / "docs" / "OPERACAO.md"
APP = RAIZ / "app.py"
CMD = "streamlit run app.py --server.address 127.0.0.1 --server.port 8501"


def _ler(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def _config() -> dict:
    return tomllib.loads(_ler(CONFIG))


def test_config_toml_endereco_de_loopback():
    server = _config().get("server", {})
    assert "address" in server, "server.address ausente no .streamlit/config.toml"
    assert ipaddress.ip_address(server["address"]).is_loopback, server["address"]


def test_config_toml_porta_headless_e_sem_telemetria():
    cfg = _config()
    assert cfg["server"].get("port") == 8501
    assert cfg["server"].get("headless") is True
    assert cfg.get("browser", {}).get("gatherUsageStats") is False


def _comandos(texto: str) -> list[str]:
    """Cada ocorrência de `streamlit run`, até o fim do trecho de código, da célula ou da linha."""
    return re.findall(r"streamlit run[^`|\r\n]*", texto)


def _valores(cmd: str, opcao: str) -> list[str]:
    return re.findall(r"--" + re.escape(opcao) + r"(?:=|\s+)(\S+)", cmd)


def test_todo_comando_de_subida_traz_loopback_e_porta():
    for arquivo in (ROTEIRO, APP, OPERACAO):
        comandos = _comandos(_ler(arquivo))
        assert comandos, f"nenhum 'streamlit run' em {arquivo.name}"
        for cmd in comandos:
            assert _valores(cmd, "server.address") == ["127.0.0.1"], (arquivo.name, cmd)
            assert _valores(cmd, "server.port") == ["8501"], (arquivo.name, cmd)


def test_comando_nos_lugares_do_roteiro_e_da_docstring():
    texto = _ler(ROTEIRO)
    passos = texto[texto.index("## Passos\n"):]
    passos = passos[:passos.index("\n## ", 1)]
    achadas = [(m.group(1), m.group(0)) for m in re.finditer(r"^\| (3|9) \|.*$", passos, re.MULTILINE)]
    linhas = dict(achadas)
    assert len(achadas) == 2 and set(linhas) == {"3", "9"}, [n for n, _ in achadas]
    for passo, linha in linhas.items():
        assert CMD in linha, f"passo {passo} sem o comando de loopback"
    linha_9b = re.findall(r"^\| 9b \|.*$", passos, re.MULTILINE)
    assert len(linha_9b) == 1 and CMD in linha_9b[0], "passo 9b sem o comando de loopback"
    rollback = texto[texto.index("## Rollback (implantacao.md §4)"):]
    passo1 = rollback[rollback.index("1. **Desligar o gate:**"):rollback.index("2. **Conferência da janela salva**")]
    assert CMD in passo1
    assert CMD in ast.get_docstring(ast.parse(_ler(APP)))
    assert CMD in _ler(OPERACAO)


_PROIBIDOS = ("server.address", "server.port", "STREAMLIT_SERVER", "serverAddress")


def _sem_docstring(arvore: ast.Module) -> list[ast.AST]:
    corpo = arvore.body
    if corpo and isinstance(corpo[0], ast.Expr) and isinstance(getattr(corpo[0], "value", None), ast.Constant):
        corpo = corpo[1:]
    return [n for no in corpo for n in ast.walk(no)]


def test_codigo_nao_sobrescreve_o_endereco():
    arquivos = [APP] + sorted((RAIZ / "src").rglob("*.py"))
    for arquivo in arquivos:
        for no in _sem_docstring(ast.parse(_ler(arquivo))):
            if isinstance(no, ast.Call):
                nome = getattr(no.func, "attr", None) or getattr(no.func, "id", None)
                assert nome != "set_option", f"{arquivo.name}:{no.lineno} chama set_option"
            if isinstance(no, ast.Constant) and isinstance(no.value, str):
                for proibido in _PROIBIDOS:
                    assert proibido not in no.value, f"{arquivo.name}:{no.lineno} cita {proibido}"
