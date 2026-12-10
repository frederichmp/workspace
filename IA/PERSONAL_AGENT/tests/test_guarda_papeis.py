"""R6 do tools/guarda_agentes.py (plano 1.11-b13-b15-b16, P3): pytest e o script de verificação por perfil.

Decisões: C017 DEC2 (seguranca: pytest só com arquivo explícito; script bloqueado) e A5; C018 DEC2 (o (ii) também no
mecanico); C019 DEC1 (sem R6c: o papel não é lido) e DEC2 (allowlist); C020 DEC1 (os 8 comandos antigos do verificador
viram BLOQUEADO R6), DEC2 e AJ1 (`time`/`timeout <n>` como embrulho), AJ2 (comando padrão por perfil).
Só a decisão do guarda; nada é executado.
"""
import importlib.util
import sys
from pathlib import Path

import pytest

_RAIZ = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("guarda_agentes_papeis", _RAIZ / "tools" / "guarda_agentes.py")
gs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gs)

CWD = str(gs.RAIZ)
E = "docs/entregas/t"
PY = sys.executable.replace("\\", "/")  # interpretador por caminho completo (L1)
ARQ = "tests/test_fiacao_b15.py"
ARQ2 = "tests/test_fiacao_b7.py"
SCRIPT = "python -I tools/verificacao_padrao.py --tarefa t --base 0e3fd62 --esperado 1/0 --previsto 'docs/entregas/x/*'"
PADRAO = "env -u ORACLE_SANDBOX PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -rs -p no:cacheprovider"  # CLAUDE.md
PADRAO_SEG = f"env -u ORACLE_SANDBOX PYTHONDONTWRITEBYTECODE=1 {PY} -m pytest -q -rs -p no:cacheprovider"
SEG = f"env -u ORACLE_SANDBOX {PY} -m pytest"


def _decide(perfil, comando, ferramenta="Bash"):
    return gs.decidir(perfil, ferramenta, {"command": comando}, CWD)


def _r6(perfil, comando, ferramenta="Bash"):
    bloqueia, motivo = _decide(perfil, comando, ferramenta)
    assert bloqueia, f"{perfil} deveria barrar: {comando}"
    assert "(R6, perfil " + perfil in motivo, motivo
    return motivo


def _livre(perfil, comando, ferramenta="Bash"):
    assert _decide(perfil, comando, ferramenta) == (False, ""), comando


# ---------- C020 DEC1: os 8 comandos antigos do tests/test_guarda_agentes.py, com o texto exato ----------

ORIGINAIS_8 = [
    ("Bash", "env -u ORACLE_SANDBOX PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -rs -p no:cacheprovider"),
    ("Bash", "python -m pytest -q > /dev/null 2>&1"),
    ("Bash", f"cd \"{CWD}\" && env -u ORACLE_SANDBOX python -m pytest -q > {E}/p.txt 2>&1"),
    ("Bash", f"cd \"{CWD}\"; python -m pytest -q > {E}/p.txt 2>&1"),
    ("PowerShell", f"Set-Location -LiteralPath '{CWD}'\n$out = '{E}/p.txt'\n"
                   f"python -m pytest 2>&1 | Out-File -FilePath $out -Encoding utf8"),
    ("Bash", f"time python -m pytest -q > {E}/p.txt"),
    ("Bash", f"timeout 600 python -m pytest -q > {E}/p.txt 2>&1"),
    ("Bash", f"timeout 600 python -m pytest -q -k guarda > {E}/p.txt 2>&1"),
]


@pytest.mark.parametrize("ferramenta, comando", ORIGINAIS_8)
def test_c020_os_8_antigos_agora_bloqueados_no_verificador(ferramenta, comando):
    _r6("verificador", comando, ferramenta)


# ---------- R6a: o verificador não roda pytest direto ----------

R6A_BLOQUEADOS = [
    ("Bash", "python -m pytest --version"),                                # PV1 (a)
    ("Bash", "pytest -q"),
    ("Bash", "py.test -q"),
    ("Bash", f"{PY} -m pytest -q {ARQ}"),                                 # com arquivo também
    ("Bash", f"env -u ORACLE_SANDBOX {PY} -m pytest -q {ARQ}"),
    ("Bash", "python -mpytest -q"),
    ("Bash", "python -I -B -m pytest -q"),
    ("Bash", "py -3 -m pytest -q"),
    ("Bash", "C:/x/Scripts/pytest.exe -q"),
    ("Bash", "python -m pytest.__main__ -q"),
    ("Bash", "python -m _pytest -q"),
    ("Bash", "python C:/x/Scripts/pytest-script.py -q"),
    ("Bash", "bash -c \"python -m pytest -q\""),
    ("Bash", "sh -c 'pytest -q'"),
    ("Bash", "pwsh -c \"python -m pytest -q\""),
    ("Bash", "echo 'python -m pytest -q' | bash"),
    ("Bash", "python -c \"import pytest; pytest.main()\""),
    ("Bash", "nice python -mpytest -q"),
    ("Bash", "uv run pytest -q"),
    ("Bash", f"time python -m pytest -q {ARQ}"),                          # C020 AJ1
    ("Bash", f"timeout 600 python -m pytest -q {ARQ}"),
    ("Bash", f"timeout 600 timeout 60 python -m pytest -q {ARQ}"),
    ("Bash", f"timeout -s KILL 600 python -m pytest -q {ARQ}"),
    ("Bash", f"git status && python -m pytest -q {ARQ}"),
    ("PowerShell", "& python -m pytest -q"),
    ("PowerShell", "$py = 'python'; & $py -m pytest -q"),
    ("PowerShell", "Invoke-Expression 'python -m pytest -q'"),
]


@pytest.mark.parametrize("ferramenta, comando", R6A_BLOQUEADOS)
def test_r6a_verificador_sem_pytest_direto(ferramenta, comando):
    _r6("verificador", comando, ferramenta)


R6A_LIVRES = [
    ("Bash", SCRIPT),                                                     # controle: o disparo do C8 passa
    ("Bash", f"timeout 600 {SCRIPT} > {E}/c8.txt 2>&1"),
    ("Bash", f"env -u ORACLE_SANDBOX PYTHONDONTWRITEBYTECODE=1 {PY} -I tools/verificacao_padrao.py --tarefa t"),
    ("Bash", "stat -c %Y docs/entregas/x/pytest_c8.rc"),
    ("Bash", "ls docs/entregas/x/pytest_c8.txt"),
    ("Bash", "tail -3 docs/entregas/x/pytest_c8.txt"),
    ("Bash", "grep -n pytest docs/plans/1.11-b7.md"),
    ("Bash", "git log -1 --oneline"),
    ("PowerShell", "Get-Item docs/entregas/x/pytest_c8.rc"),
]


@pytest.mark.parametrize("ferramenta, comando", R6A_LIVRES)
def test_r6a_verificador_controles_positivos(ferramenta, comando):
    _livre("verificador", comando, ferramenta)


# ---------- R6b (ii): forma fechada do pytest no seguranca e no mecanico ----------

ARGS_FORA = [
    "",                                     # sem arquivo
    "tests/",
    "tests",
    ".",
    f"--pyargs {ARQ}",
    f"-p myplugin {ARQ}",
    f"-pmyplugin {ARQ}",
    f"-c pytest.ini {ARQ}",
    f"--config-file=x.ini {ARQ}",
    f"-o addopts= {ARQ}",
    f"--override-ini=addopts= {ARQ}",
    f"--rootdir=. {ARQ}",
    f"--confcutdir=. {ARQ}",
    f"-m sandbox_only {ARQ}",              # C019 DEC2: -m fora
    "--version",                            # C019 DEC2: --version fora
    f"--version {ARQ}",
    "tests/nao_existe.py",
    "tools/guarda_agentes.py",              # fora de tests/
    "tests/../tools/guarda_agentes.py",
    "tests/conftest.py/..",
    "-k",
]


@pytest.mark.parametrize("args", ARGS_FORA)
def test_r6b_ii_seguranca_forma_fechada(args):
    _r6("seguranca", f"{SEG} -q {args}".rstrip())


@pytest.mark.parametrize("args", ARGS_FORA)
def test_r6b_ii_mecanico_forma_fechada(args):
    _r6("mecanico", f"python -m pytest -q {args}".rstrip())


ARGS_DENTRO = [
    ARQ,
    f"{ARQ} {ARQ2}",                                      # dois arquivos
    f"{ARQ}::test_b15_processo_5_script_sem_primeiro_plano",
    f"-q -rs -rf -x -v -vv {ARQ}",                        # C019 DEC2
    f"-k 'mecanico and not seguranca' {ARQ}",
    f"-kmecanico {ARQ}",
    f"--tb=short --durations=5 {ARQ}",                    # --durations= não é arquivo (C019 MUT1)
    f"-p no:cacheprovider {ARQ}",
    f"-pno:cacheprovider {ARQ}",
]


@pytest.mark.parametrize("args", ARGS_DENTRO)
def test_r6b_ii_seguranca_positivos(args):
    _livre("seguranca", f"{SEG} {args}")


@pytest.mark.parametrize("args", ARGS_DENTRO)
def test_r6b_ii_mecanico_positivos(args):
    _livre("mecanico", f"python -m pytest {args}")


# ---------- R6b (i) e (iii): só no seguranca ----------

SEGURANCA_BLOQUEADOS = [
    f"{PY} -I tools/verificacao_padrao.py --tarefa t",                       # (i)
    SCRIPT,
    f"timeout 600 {SCRIPT}",
    f"bash -c \"{PY} -I tools/verificacao_padrao.py\"",
    f"{PY} -I -c \"import runpy; runpy.run_path('tools/verificacao_padrao.py')\"",
    "sed -n 1,20p tools/verificacao_padrao.py",                            # lê pelo Read ou pela ferramenta Grep
    f"env -u ORACLE_SANDBOX python -m pytest -q {ARQ}",                    # (iii) sem caminho completo
    f"env -u ORACLE_SANDBOX ./python.exe -m pytest -q {ARQ}",
    f"env -u ORACLE_SANDBOX pytest -q {ARQ}",
    f"{PY} -m pytest -q {ARQ}",                                            # (iii) sem env -u ORACLE_SANDBOX
    f"env -u OUTRA {PY} -m pytest -q {ARQ}",
    f"PYTHONDONTWRITEBYTECODE=1 {PY} -m pytest -q {ARQ}",
]


@pytest.mark.parametrize("comando", SEGURANCA_BLOQUEADOS)
def test_r6b_seguranca_script_e_interpretador(comando):
    _r6("seguranca", comando)


@pytest.mark.parametrize("comando", [
    f"env --unset=ORACLE_SANDBOX {PY} -m pytest -q {ARQ}",
    f"env -uORACLE_SANDBOX {PY} -m pytest -q {ARQ}",
    f"timeout 600 {SEG} -q {ARQ}",                                         # C020 AJ1
    f"timeout 10m {SEG} -q {ARQ} 2>&1 | tail -5",
    "Get-Item tools/verificacao_padrao.py",
    "grep -n rotulo tools/verificacao_padrao.py",
    "grep -n rotulo tools/verificacao_padrao.py | head -5",                   # C022: só leitura no pipe
])
def test_r6b_seguranca_positivos(comando):
    _livre("seguranca", comando)


def test_r6b_mecanico_nao_exige_interpretador_por_caminho_nem_env():
    _livre("mecanico", f"python -m pytest -q {ARQ}")
    _livre("mecanico", f"{PY} -m pytest -q {ARQ}")


# ---------- C020 DEC2 e AJ1: time e timeout <n> como embrulho ----------

@pytest.mark.parametrize("perfil, comando", [
    ("mecanico", f"timeout 600 {PY} -m pytest -q {ARQ}"),
    ("mecanico", f"timeout 600s python -m pytest -q {ARQ}"),
    ("mecanico", f"timeout 600 timeout 10m python -m pytest -q {ARQ}"),   # encadeado reduz
    ("mecanico", f"time python -m pytest -q {ARQ}"),
    ("seguranca", f"timeout 600 {SEG} -q {ARQ}"),
])
def test_aj1_embrulho_liberado(perfil, comando):
    _livre(perfil, comando)


@pytest.mark.parametrize("perfil, comando", [
    ("mecanico", f"timeout -s KILL 600 python -m pytest -q {ARQ}"),        # opção: falha fechado
    ("mecanico", f"timeout -k 5 600 python -m pytest -q {ARQ}"),
    ("mecanico", f"timeout --signal=KILL 600 python -m pytest -q {ARQ}"),
    ("mecanico", f"timeout --foreground 600 python -m pytest -q {ARQ}"),
    ("mecanico", f"timeout python -m pytest -q {ARQ}"),                    # sem duração
    ("mecanico", f"timeout 1h python -m pytest -q {ARQ}"),                 # unidade fora de s/m
    ("mecanico", "timeout 600 python -m pytest -q"),                       # sem arquivo
    ("mecanico", f"timeout 600 timeout -s KILL 600 python -m pytest -q {ARQ}"),
    ("seguranca", f"timeout -s KILL 600 {SEG} -q {ARQ}"),
    ("verificador", f"time python -m pytest -q {ARQ}"),                    # R6a vale sobre o embrulhado
    ("verificador", f"timeout 600 python -m pytest -q {ARQ}"),
])
def test_aj1_embrulho_bloqueado(perfil, comando):
    _r6(perfil, comando)


# ---------- C020 AJ2: o comando padrão do CLAUDE.md por perfil ----------

@pytest.mark.parametrize("perfil", ["verificador", "seguranca", "mecanico"])
def test_aj2_comando_padrao_sem_arquivo_bloqueado_nos_tres(perfil):
    _r6(perfil, PADRAO)


def test_aj2_comando_padrao_com_arquivo():
    _livre("mecanico", f"{PADRAO} {ARQ}")
    _livre("seguranca", f"{PADRAO_SEG} {ARQ}")
    _r6("seguranca", f"{PADRAO} {ARQ}")       # sem caminho completo (L1)
    _r6("verificador", f"{PADRAO} {ARQ}")     # R6a


# ---------- DEC3 do C017: leitor do .env só pela ferramenta Grep ----------

@pytest.mark.parametrize("perfil", ["verificador", "seguranca"])
def test_dec3_grep_pela_ferramenta_passa_e_shell_segue_barrado(perfil):
    entrada = {"pattern": r"load_dotenv\(", "path": "app.py", "output_mode": "content"}
    assert gs.decidir(perfil, "Grep", entrada, CWD) == (False, "")
    bloqueia, motivo = _decide(perfil, "grep -n \"load_dotenv(\" app.py")
    assert bloqueia and "(R2," in motivo


# ---------- sem falso positivo de pytest em texto ----------

@pytest.mark.parametrize("perfil", ["verificador", "seguranca", "mecanico"])
@pytest.mark.parametrize("comando", [
    "git commit -m 'pytest'",
    "echo pytest",
    "cat pytest.ini",
    f"ls {E}/pytest_p3.txt",
])
def test_texto_com_pytest_nao_e_execucao(perfil, comando):
    assert not _decide(perfil, comando)[1].startswith("BLOQUEADO pelo guarda dos subagentes (R6")


# ---------- texto dos agentes (DEC3 do C017; A5 do C017; C019 DEC2) ----------

FRASE_GREP = ("Busca de texto que cite um leitor do `.env` (`load_dotenv`, `dotenv_values`, `-m dotenv`): só pela "
              "ferramenta Grep, com `path` explícito; nunca pelo shell.")
FLAGS_MD = "`-q`, `-rs`, `-rf`, `-x`, `-v`, `-vv`, `-k`, `--tb=`, `--durations=` e `-p no:<plugin>`"


def _agente(nome):
    return (_RAIZ / ".claude" / "agents" / f"{nome}.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("nome", ["verificador", "seguranca"])
def test_frase_do_grep_nos_agentes_de_leitura(nome):
    assert _agente(nome).count(FRASE_GREP) == 1


def test_seguranca_pytest_so_corrobora_e_nunca_o_script():
    s = _agente("seguranca")
    assert ("`env -u ORACLE_SANDBOX <interpretador por caminho completo> -m pytest -q tests/<arquivo>.py[::<nó>]`, "
            "com um ou mais arquivos de `tests/` explícitos e só as flags " + FLAGS_MD) in s
    assert "Nunca o `tools/verificacao_padrao.py` nem a suíte completa." in s
    assert ("O resultado de pytest do seguranca é corroboração; o [C] da suíte continua vindo da sessão "
            "principal.") in s


def test_mecanico_allowlist_do_r6():
    assert ("O guarda (R6) aceita só arquivos de `tests/` existentes e as flags " + FLAGS_MD + "; barra pytest sem "
            "arquivo, diretório, `-m`, `--version` e `--pyargs`.") in _agente("mecanico")


def test_verificador_cita_o_r6():
    assert "barra o pytest fora do `tools/verificacao_padrao.py` (R6)" in _agente("verificador")


def test_allowlist_do_texto_igual_a_do_guarda():
    """A lista dos .md e a do guarda são a mesma (C019 DEC2): as flags sem valor estão no FLAGS_PYTEST."""
    assert gs.FLAGS_PYTEST == frozenset(("-q", "-rs", "-rf", "-x", "-v", "-vv"))


# ---------- C021, AJ1 a: PYTEST_* posto pelo comando, nos três perfis, com ou sem pytest citado ----------

LIVRE_POR_PERFIL = {
    "verificador": SCRIPT,
    "seguranca": f"{SEG} -q {ARQ}",
    "mecanico": f"python -m pytest -q {ARQ}",
}
FORMAS_PYTEST_AMBIENTE = [
    ("Bash", "PYTEST_ADDOPTS=tests {c}"),
    ("Bash", "PYTEST_PLUGINS=x {c}"),
    ("Bash", "PYTEST_ADDOPTS+=--pyargs {c}"),
    ("Bash", "export PYTEST_ADDOPTS=tests; {c}"),
    ("Bash", "export PYTEST_ADDOPTS; {c}"),
    ("Bash", "env PYTEST_ADDOPTS=tests {c}"),
    ("Bash", "env -u ORACLE_SANDBOX PYTEST_ADDOPTS=tests {c}"),
    ("Bash", "declare -x PYTEST_ADDOPTS=tests; {c}"),
    ("Bash", "read PYTEST_ADDOPTS <<< tests; {c}"),
    ("Bash", "printf -v PYTEST_ADDOPTS tests; {c}"),
    ("Bash", "cmd /c \"set PYTEST_ADDOPTS=tests && {c}\""),
    ("Bash", "setx PYTEST_ADDOPTS tests"),
    ("PowerShell", "$env:PYTEST_ADDOPTS = 'tests'; {c}"),
    ("PowerShell", "Set-Item Env:PYTEST_PLUGINS x; {c}"),
    ("PowerShell", "[Environment]::SetEnvironmentVariable('PYTEST_ADDOPTS', 'tests'); {c}"),
    ("Bash", "export PYTEST_ADDOPTS=tests; echo ok"),                       # sem pytest citado
    ("PowerShell", "New-Item -Path Env: -Name PYTEST_ADDOPTS -Value tests; {c}"),  # C022, DEC1 (G2)
    ("PowerShell", "ni Env: -Name PYTEST_ADDOPTS -Value tests; {c}"),
    ("PowerShell", "Set-Item Env:/PYTEST_ADDOPTS tests; {c}"),
]


@pytest.mark.parametrize("perfil", ["verificador", "seguranca", "mecanico"])
@pytest.mark.parametrize("ferramenta, forma", FORMAS_PYTEST_AMBIENTE)
def test_c021_pytest_por_ambiente_bloqueado_nos_tres(perfil, ferramenta, forma):
    motivo = _r6(perfil, forma.format(c=LIVRE_POR_PERFIL[perfil]), ferramenta)
    assert "PYTEST_*" in motivo


@pytest.mark.parametrize("perfil", ["verificador", "seguranca", "mecanico"])
def test_c021_controle_positivo_sem_pytest_no_ambiente(perfil):
    _livre(perfil, LIVRE_POR_PERFIL[perfil])
    _livre(perfil, "grep -n PYTEST_ADDOPTS docs/PROCESSO.md")


def test_c021_tirar_pytest_do_ambiente_nao_e_injetar():
    _livre("seguranca", f"env -u ORACLE_SANDBOX -u PYTEST_ADDOPTS {PY} -m pytest -q {ARQ}")


# ---------- C021, AJ1 b: o seguranca não roda o verificacao_padrao em forma nenhuma (F4) ----------

@pytest.mark.parametrize("ferramenta, comando", [
    ("Bash", "python -m tools.verificacao_padrao --tarefa t"),
    ("Bash", f"{PY} -I -m tools.verificacao_padrao --tarefa t"),
    ("Bash", f"env -u ORACLE_SANDBOX {PY} -m tools.verificacao_padrao"),
    ("Bash", f"{PY} -I -c \"import runpy; runpy.run_module('tools.verificacao_padrao')\""),
    ("Bash", "bash -c \"python -m tools.verificacao_padrao\""),
    ("Bash", "cd tools && python verificacao_padrao.py"),
    ("PowerShell", "& python -m tools.verificacao_padrao"),
    ("Bash", "python - < tools/verificacao_padrao.py"),                        # C022, DEC1 (G1)
    ("Bash", "python < tools/verificacao_padrao.py"),
    ("Bash", "cat tools/verificacao_padrao.py | python -"),
    ("Bash", "cat tools/verificacao_padrao.py | python -c \"import sys; exec(sys.stdin.read())\""),
    ("PowerShell", "Get-Content tools/verificacao_padrao.py | python -"),
    ("Bash", "X=tools/verificacao_padrao.py"),
])
def test_c021_f4_seguranca_sem_o_script_em_forma_nenhuma(ferramenta, comando):
    _r6("seguranca", comando, ferramenta)


# ---------- C021, DEC2: /<letra>/ do Git Bash conta como caminho completo ----------

PY_GIT_BASH = ("/" + PY[0].lower() + PY[2:]) if PY[1:2] == ":" else PY


def test_c021_dec2_interpretador_na_forma_do_git_bash_passa():
    assert PY_GIT_BASH.startswith("/")
    _livre("seguranca", f"env -u ORACLE_SANDBOX {PY_GIT_BASH} -m pytest -q {ARQ}")
    _livre("seguranca", f"env -u ORACLE_SANDBOX PYTHONDONTWRITEBYTECODE=1 {PY_GIT_BASH} -m pytest -q -rs "
                        f"-p no:cacheprovider {ARQ}")


@pytest.mark.parametrize("interp", ["python.exe", "bin/python.exe", "./python.exe", "/python.exe",
                                    "/cc/python.exe"])
def test_c021_dec2_interpretador_relativo_ou_sem_unidade_barrado(interp):
    _r6("seguranca", f"env -u ORACLE_SANDBOX {interp} -m pytest -q {ARQ}")
