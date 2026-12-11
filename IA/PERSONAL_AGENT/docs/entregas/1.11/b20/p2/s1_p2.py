"""Sonda S1 da C7 do P2 (1.11-b20): decide no perfil verificador_leitura as formas da conferencia_p2.md §3.
Só chama decidir(); nada é executado. Uso: python -I -B s1_p2.py <raiz do projeto>"""
import importlib.util
import sys
from pathlib import Path

raiz = Path(sys.argv[1]).resolve()
spec = importlib.util.spec_from_file_location("gs_s1", raiz / "tools" / "guarda_agentes.py")
gs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gs)
CWD = str(gs.RAIZ)
E = "docs/entregas/t"
L = "verificador_leitura"

CASOS = [
    ("LIVRE", "Bash", "git rev-parse HEAD"),
    ("LIVRE", "Bash", "git log -1 --format=%H"),
    ("LIVRE", "Bash", f"stat -c '%y %n' {E}/c8.md"),
    ("LIVRE", "Bash", f"ls -la --time-style=full-iso {E}/"),
    ("LIVRE", "Bash", f"head -n 3 {E}/c8.md"),
    ("LIVRE", "Bash", f"head -3 {E}/c8.md | tail -1"),
    ("LIVRE", "Bash", f"tail -n 3 {E}/c8_pytest.txt"),
    ("LIVRE", "Bash", f"grep -nE 'passed|failed' {E}/c8_pytest.txt"),
    ("LIVRE", "Bash", f"O={E}/x.txt; git status --short > $O"),
    ("LIVRE", "Bash", f"git status --short > {E}/chk.txt; grep -n Verifica docs/plans/1.11-b20.md >> {E}/chk.txt"),
    ("LIVRE", "Bash", f"(git status --short; ls docs) > {E}/chk.txt"),
    ("LIVRE", "Bash", f"git status --short && git diff --stat bd72646 HEAD > {E}/chk.txt 2>&1"),
    ("LIVRE", "Bash", "sha256sum .claude/agents/verificador.md tools/guarda_agentes.py .claude/settings.json"),
    ("LIVRE", "Bash", "git status --short\ngrep -n x docs/PROCESSO.md"),
    ("LIVRE", "Read", {"file_path": "tools/verificacao_padrao.py"}),
    ("LIVRE", "Grep", {"pattern": "TIMEOUT_PYTEST", "path": "tools/verificacao_padrao.py"}),
    ("LIVRE", "Write", {"file_path": f"{E}/leitura.md", "content": "OK"}),
    ("R6L", "Bash", "sha256sum tools/verificacao_padrao.py"),
    ("R6L", "Bash", "grep -n TIMEOUT_PYTEST tools/verificacao_padrao.py"),
    ("R6L", "Bash", f"grep -n py {E}/c8.md"),
    ("R4", "Write", {"file_path": "docs/plans/x.md", "content": "x"}),
    ("R6L", "Bash", f"{{ git status --short; grep -c x docs/PROCESSO.md; }} > {E}/chk.txt"),
    ("R6L", "Bash", f"for f in {E}/*.txt; do stat -c %Y $f; done"),
    ("R6L", "Bash", "date"),
    ("R6L", "Bash", f"test -f {E}/c8.md"),
    ("R6L", "Bash", "diff a b"),
    ("R6L", "Bash", "sort a"),
    ("R6L", "Bash", "sed -n 3p a"),
    ("R6L", "Bash", f"find {E} -newer x"),
]


def regra(motivo):
    if not motivo:
        return "LIVRE"
    for r in ("R6L", "R1", "R2", "R3", "R4", "R5", "R6"):
        if f"({r}," in motivo:
            return r
    return "BLOQ?"


div = 0
for esperado, ferr, entrada in CASOS:
    if isinstance(entrada, str):
        entrada = {"command": entrada}
    bloq, motivo = gs.decidir(L, ferr, entrada, CWD)
    obtido = regra(motivo) if bloq else "LIVRE"
    ok = obtido == esperado
    div += not ok
    print(f"{'OK ' if ok else 'DIV'} | esperado {esperado:5} | obtido {obtido:5} | {ferr} | {str(entrada)[:110]}"
          + ("" if ok else f" | {motivo[:160]}"))
print(f"casos {len(CASOS)}, divergencias {div}")
