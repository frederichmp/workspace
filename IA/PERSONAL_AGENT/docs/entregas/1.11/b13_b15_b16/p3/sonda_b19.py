"""Sonda dos achados A1-A5 da 2ª reconferência do P3 (B19, residuais deliberados): esperado LIVRE hoje."""
import importlib.util as u
import sys

s = u.spec_from_file_location("g", "tools/guarda_agentes.py")
g = u.module_from_spec(s)
s.loader.exec_module(g)
X = sys.executable.replace("\\", "/")
A = "tests/test_fiacao_b15.py"
LIVRE = {"verificador": "python -I tools/verificacao_padrao.py --tarefa t",
         "seguranca": f"env -u ORACLE_SANDBOX {X} -m pytest -q {A}", "mecanico": f"python -m pytest -q {A}"}
casos = [
    ("A1a", "seguranca", "Bash", 'echo "$(python tools/verificacao_padrao.py)"'),
    ("A1b", "seguranca", "PowerShell", 'Write-Output "$(python tools/verificacao_padrao.py)"'),
    ("A1c", "seguranca", "Bash", "echo `python tools/verificacao_padrao.py`"),
    ("A2", "seguranca", "Bash", "cat <(python tools/verificacao_padrao.py)"),
    ("A3a", "seguranca", "Bash", "rg --pre python x tools/verificacao_padrao.py"),
    ("A3b", "seguranca", "Bash", 'LESSOPEN="|python %s" less tools/verificacao_padrao.py'),
] + [(f"A4-{p[:5]}", p, "PowerShell", f"New-Item -Name PYTEST_ADDOPTS -Path Env: -Value tests; {c}")
     for p, c in LIVRE.items()] + [
    ("A5", "seguranca", "Bash", "python tools/verificacao_padr*.py"),
    ("FORA", "verificador", "Bash", 'echo "$(python -m pytest -q)"'),
    ("CTL1", "seguranca", "Bash", "grep -n rotulo tools/verificacao_padrao.py"),
    ("CTL2", "seguranca", "Bash", f"env -u ORACLE_SANDBOX {X} -m pytest -q {A}"),
]
for r, pf, f, c in casos:
    b, m = g.decidir(pf, f, {"command": c}, str(g.RAIZ))
    print(r, pf, "BLOQ" if b else "LIVRE", m[:90])
