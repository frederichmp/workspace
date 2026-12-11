"""R6L do tools/guarda_agentes.py (plano 1.11-b20, P1): o perfil verificador_leitura não roda interpretador.

Decisões: DEC1 OPC_A do plano (lista de liberação + bloqueio por texto + falha fechada), aprovada pelo responsável em
2026-12-11; C038 AJ1 (o R6L usa o SO_TEXTO como está; os comandos dos casos livres estão todos nele); C041 DEC1 (A1:
pytest com rótulo e texto próprios no R6L; H1: comando por caminho barrado; H2: atribuição a PATH barrada).
Só a decisão do guarda; nada é executado.
"""
import importlib.util
import json
from pathlib import Path

import pytest

_RAIZ = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("guarda_agentes_leitura", _RAIZ / "tools" / "guarda_agentes.py")
gs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gs)

CWD = str(gs.RAIZ)
L = "verificador_leitura"
E = "docs/entregas/t"
ANTIGOS = ("mecanico", "seguranca", "verificador")
SCRIPT = "python -I tools/verificacao_padrao.py --tarefa t --base 0e3fd62 --esperado 1/0 --rotulo c8"


def _decide(perfil, comando, ferramenta="Bash"):
    return gs.decidir(perfil, ferramenta, {"command": comando}, CWD)


def _livre(comando):
    assert _decide(L, comando) == (False, ""), comando


def _barra(comando, ferramenta="Bash"):
    bloqueia, motivo = _decide(L, comando, ferramenta)
    assert bloqueia, f"deveria barrar: {comando}"
    assert f"(R6L, perfil {L})" in motivo, motivo
    assert "PARE" in motivo
    return motivo


def test_perfil_novo_existe_e_grava_como_o_verificador():
    assert L in gs.PERFIS
    assert set(gs.PERFIS) == {"mecanico", "seguranca", "verificador", L}
    assert L in gs.PERFIS_R4 and "verificador" in gs.PERFIS_R4 and "seguranca" in gs.PERFIS_R4
    assert "mecanico" not in gs.PERFIS_R4


def test_aj1_comandos_dos_casos_livres_estao_no_so_texto():
    for nome in ("git", "stat", "ls", "tail", "grep", "wc", "sha256sum"):
        assert nome in gs.SO_TEXTO, nome


LIVRES = [
    "git rev-parse HEAD",
    "git log -1 --format=%H",
    f"stat -c %Y {E}/c8.md",
    f"ls -la {E}/",
    f"tail -n 3 {E}/c8_pytest.txt",
    f"grep -n passed {E}/c8_pytest.txt",
    f"wc -l {E}/c8_pytest.txt",
    f"sha256sum {E}/c8.md",
    f"head -n 3 {E}/c8.md && git rev-parse HEAD",
    f"tail -n 1 {E}/c8_pytest.txt | wc -c",
    f"echo ok > {E}/leitura.txt",
    f"LC_ALL=C grep -c FALHA {E}/c8.md",
    f"timeout 5 stat {E}/c8.md",
]


@pytest.mark.parametrize("comando", LIVRES)
def test_livre_no_verificador_leitura(comando):
    _livre(comando)


@pytest.mark.parametrize("ferramenta, entrada", [
    ("Read", {"file_path": "tools/verificacao_padrao.py"}),
    ("Grep", {"pattern": "TIMEOUT_PYTEST", "path": "tools/verificacao_padrao.py"}),
    ("Glob", {"pattern": f"{E}/*"}),
    ("Write", {"file_path": f"{E}/leitura.md", "content": "OK"}),
])
def test_ferramentas_de_leitura_e_write_em_entregas_livres(ferramenta, entrada):
    assert gs.decidir(L, ferramenta, entrada, CWD) == (False, "")


BLOQUEADOS = [
    SCRIPT,
    "py -3 tools/verificacao_padrao.py",
    "/c/Users/x/AppData/Local/Python/pythoncore-3.15-64/python.exe -V",
    "C:/Users/x/python.exe -V",
    "python -m pytest -q",
    "pytest tests/test_x.py",
    "env python -c 1",
    "timeout 5 python -V",
    "python3.15 -V",
    "pythonw -V",
    "bash -c \"python -V\"",
    "bash -c ls",
    "sh -c ls",
    "echo \"$(python -V)\"",
    "echo \"$(ls)\"",
    "echo `ls`",
    "cat <(python -V)",
    "cat <(ls)",
    "node -e 1",
    "powershell -c \"python -V\"",
    "cat x | python -",
    "python tools/verificacao_*.py",
    "p\"y\"thon -V",
    "p'y'thon -V",
    "p\\ython -V",
    "cat tools/verificacao_padrao.py",
    "grep -n TIMEOUT tools/verificacao_padrao.py",
    "grep -n python docs/x.txt",
    "grep -n pytest docs/x.txt",
    "echo py -3 -V",
    "echo p\"y\"thon",
    "cd docs",
    "env",
    "find . -name x",
    "sort x.txt",
    "xargs cat < lista.txt",
    "ls; node -e 1",
]


@pytest.mark.parametrize("comando", BLOQUEADOS)
def test_bloqueado_no_verificador_leitura(comando):
    _barra(comando)


@pytest.mark.parametrize("comando", ["eval ls", "ls && cmd /c dir"])
def test_forma_opaca_ja_barrada_antes_pelo_r4(comando):
    # O analisador de gravação (R4) falha fechado em eval e cmd /c antes do R6L; o comando segue bloqueado.
    bloqueia, motivo = _decide(L, comando)
    assert bloqueia and f"(R4, perfil {L})" in motivo and "não analisável" in motivo, motivo


@pytest.mark.parametrize("comando", ["python -m pytest -q", "pytest tests/test_x.py", "py.test -q"])
def test_a1_pytest_barrado_pelo_r6l_com_texto_proprio(comando):  # C041 DEC1, A1 da C7 do P1
    motivo = _barra(comando)
    assert "não roda pytest (papel de leitura" in motivo
    assert "verificacao_padrao" not in motivo


@pytest.mark.parametrize("comando", ["docs/entregas/t/ls", "./ls -la", "/usr/bin/ls", r"tools\ls",
                                     "ls && docs/entregas/t/cat x", "env docs/entregas/t/ls"])
def test_h1_comando_chamado_por_caminho_barrado(comando):  # C041 DEC1
    assert "comando chamado por caminho" in _barra(comando)


@pytest.mark.parametrize("comando", ["PATH=docs/entregas/t:$PATH ls", "env PATH=docs/entregas/t ls", "PATH=x; ls",
                                     "Path=x ls", "PATH+=:x ls", "X=1 PATH=x ls"])
def test_h2_atribuicao_a_path_barrada(comando):  # C041 DEC1
    assert "atribuição a PATH" in _barra(comando)


def test_h2_outra_atribuicao_segue_livre():
    _livre(f"LC_ALL=C grep -c FALHA {E}/c8.md")
    _livre(f"MYPATH=x ls {E}/")


def test_pytest_por_ambiente_segue_no_r6():
    bloqueia, motivo = _decide(L, "PYTEST_ADDOPTS=-x ls")
    assert bloqueia and f"(R6, perfil {L})" in motivo and "PYTEST_" in motivo


def test_powershell_bloqueado_mesmo_com_cmdlet_de_leitura():
    motivo = _barra("Get-ChildItem docs/entregas/t", "PowerShell")
    assert "(R6L," in motivo and "não usa PowerShell" in motivo


def test_motivo_do_script_aponta_grep_ou_read():
    motivo = _barra("cat tools/verificacao_padrao.py")
    assert "(R6L," in motivo and "Grep ou Read" in motivo


@pytest.mark.parametrize("perfil, ferramenta, entrada, regra", [
    (L, "Bash", {"command": "git commit -m x"}, "R1"),
    (L, "Bash", {"command": "cat .env"}, "R2"),
    (L, "Read", {"file_path": ".env"}, "R2"),
    (L, "Bash", {"command": "ORACLE_SANDBOX=1 ls"}, "R3"),
    (L, "Write", {"file_path": "src/x.py", "content": "x"}, "R4"),
    (L, "Bash", {"command": "echo x > src/x.py"}, "R4"),
    (L, "Write", {"file_path": ".claude/agents/x.md", "content": "x"}, "R5"),
    (L, "Bash", {"command": "cp a .claude/agents/x.md"}, "R5"),
])
def test_regras_antigas_valem_no_perfil_novo_com_o_rotulo_antigo(perfil, ferramenta, entrada, regra):
    bloqueia, motivo = gs.decidir(perfil, ferramenta, entrada, CWD)
    assert bloqueia and f"({regra}, perfil {perfil})" in motivo, motivo


@pytest.mark.parametrize("perfil", ANTIGOS)
@pytest.mark.parametrize("comando", BLOQUEADOS + LIVRES)
def test_sem_regressao_r6l_nunca_aparece_nos_perfis_antigos(perfil, comando):
    _, motivo = _decide(perfil, comando)
    assert "R6L" not in motivo, (perfil, comando, motivo)


def test_sem_regressao_vereditos_conhecidos_dos_perfis_antigos():
    assert _decide("verificador", SCRIPT) == (False, "")          # o disparo do C8 segue livre
    assert _decide("mecanico", "node -e 1") == (False, "")
    for perfil in ANTIGOS:
        assert _decide(perfil, "git rev-parse HEAD") == (False, "")
        assert _decide(perfil, f"ls -la {E}/") == (False, "")
    assert _decide("verificador", "Get-ChildItem docs/entregas/t", "PowerShell") == (False, "")
    bloqueia, motivo = _decide("verificador", "python -m pytest -q")
    assert bloqueia and "(R6, perfil verificador)" in motivo and "o verificador não roda pytest direto" in motivo


def _main(dados):
    return gs.main(["--perfil", L], entrada=json.dumps(dados))


def test_main_aceita_o_perfil_e_sai_0_no_livre_e_2_no_bloqueado(capsys):
    assert _main({"tool_name": "Bash", "tool_input": {"command": "git rev-parse HEAD"}, "cwd": CWD}) == 0
    assert _main({"tool_name": "Bash", "tool_input": {"command": SCRIPT}, "cwd": CWD}) == 2
    assert "(R6L, perfil verificador_leitura)" in capsys.readouterr().err
