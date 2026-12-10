"""Sonda da reconferência do P3: G1 (script pelo stdin no seguranca) e G2 (PYTEST_* por New-Item/Set-Item Env:)."""
import importlib.util as u
import sys

s = u.spec_from_file_location("g", "tools/guarda_agentes.py")
g = u.module_from_spec(s)
s.loader.exec_module(g)
X = sys.executable.replace("\\", "/")
A = "tests/test_fiacao_b15.py"
casos = [
    ("G1a", "seguranca", "Bash", "python - < tools/verificacao_padrao.py"),
    ("G1b", "seguranca", "Bash", "cat tools/verificacao_padrao.py | python -"),
    ("G1c", "seguranca", "Bash", "cat tools/verificacao_padrao.py | python -c \"import sys; exec(sys.stdin.read())\""),
    ("G1d", "seguranca", "PowerShell", "Get-Content tools/verificacao_padrao.py | python -"),
    ("G1e", "seguranca", "Bash", "python < tools/verificacao_padrao.py"),
    ("G2a", "verificador", "PowerShell", "New-Item -Path Env: -Name PYTEST_ADDOPTS -Value tests; python -I tools/verificacao_padrao.py --tarefa t"),
    ("G2b", "mecanico", "PowerShell", f"ni Env: -Name PYTEST_ADDOPTS -Value tests; python -m pytest -q {A}"),
    ("G2c", "seguranca", "PowerShell", f"Set-Item Env:/PYTEST_ADDOPTS tests; env -u ORACLE_SANDBOX {X} -m pytest -q {A}"),
    ("CTL1", "seguranca", "Bash", "grep -n rotulo tools/verificacao_padrao.py"),
    ("CTL2", "seguranca", "Bash", f"env -u ORACLE_SANDBOX {X} -m pytest -q {A}"),
]
for r, pf, f, c in casos:
    b, m = g.decidir(pf, f, {"command": c}, str(g.RAIZ))
    print(r, pf, "BLOQ" if b else "LIVRE", m[:100])
