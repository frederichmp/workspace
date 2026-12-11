"""Sonda S2 da C7 do P2 (1.11-b20), L43: reprocessa no perfil verificador_leitura os comandos de shell que os
`verificador` em papel de leitura do C8 rodaram de fato (transcrições dos subagentes). Só chama decidir().
Uso: python -I -B s2_p2.py <raiz do projeto> <pasta das transcrições do projeto>
Imprime só o veredito, a regra e o comando truncado; nenhum conteúdo de saída das ferramentas."""
import importlib.util
import json
import sys
from pathlib import Path

raiz = Path(sys.argv[1]).resolve()
proj = Path(sys.argv[2])
spec = importlib.util.spec_from_file_location("gs_s2", raiz / "tools" / "guarda_agentes.py")
gs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gs)
CWD = str(gs.RAIZ)


def primeiro_pedido(linhas):
    for ln in linhas:
        try:
            o = json.loads(ln)
        except ValueError:
            continue
        if o.get("type") == "user":
            c = o.get("message", {}).get("content")
            if isinstance(c, str):
                return c
            if isinstance(c, list):
                return " ".join(x.get("text", "") for x in c if isinstance(x, dict))
    return ""


def regra(motivo):
    for r in ("R6L", "R1", "R2", "R3", "R4", "R5", "R6"):
        if f"({r}," in motivo:
            return r
    return "BLOQ?"


agentes = comandos = 0
contagem = {}
bloqueios = []
for meta in sorted(proj.glob("*/subagents/*.meta.json")):
    m = json.loads(meta.read_text(encoding="utf-8"))
    if m.get("agentType") != "verificador":
        continue
    jl = meta.with_name(meta.name.replace(".meta.json", ".jsonl"))
    if not jl.exists():
        continue
    linhas = jl.read_text(encoding="utf-8", errors="replace").splitlines()
    pedido = primeiro_pedido(linhas)
    baixo = pedido.lower()
    if "leitura" not in baixo or "disparo:" in baixo[:0]:
        continue
    # papel de leitura: o pedido diz "leitura" e não manda disparar o script
    if "papel: disparo" in baixo or "papel disparo" in baixo:
        continue
    import re as _re
    if len(sys.argv) > 3 and sys.argv[3] == "--so-c8-leitura" and not _re.search(
            r"leitura|read \(call 2", m.get("description", ""), _re.IGNORECASE):
        continue
    agentes += 1
    for ln in linhas:
        try:
            o = json.loads(ln)
        except ValueError:
            continue
        if o.get("type") != "assistant":
            continue
        for x in o.get("message", {}).get("content", []) or []:
            if not isinstance(x, dict) or x.get("type") != "tool_use" or x.get("name") not in ("Bash", "PowerShell"):
                continue
            cmd = (x.get("input") or {}).get("command", "")
            comandos += 1
            antigo = gs.decidir("verificador", x["name"], {"command": cmd}, CWD)[0]
            bloq, motivo = gs.decidir("verificador_leitura", x["name"], {"command": cmd}, CWD)
            chave = ("LIVRE" if not bloq else regra(motivo)) + ("" if not antigo else " (já barrado no verificador)")
            contagem[chave] = contagem.get(chave, 0) + 1
            if bloq and not antigo:
                bloqueios.append((meta.parent.parent.name[:8], m.get("description", "")[:50], x["name"],
                                  regra(motivo), cmd.replace("\n", " \\n ")[:200 if len(sys.argv) < 4 else 700],
                                  motivo[:120]))

print(f"agentes verificador com pedido de leitura: {agentes}; comandos de shell: {comandos}")
for k in sorted(contagem):
    print(f"  {k}: {contagem[k]}")
print(f"bloqueios novos (livres no verificador, barrados no verificador_leitura): {len(bloqueios)}")
motivos = {}
for b in bloqueios:
    curto = b[5].split("): ", 1)[-1].split(". ")[0].replace("\n", " ")[:70]
    motivos[curto] = motivos.get(curto, 0) + 1
print("motivos dos bloqueios novos:")
for k, v in sorted(motivos.items(), key=lambda kv: -kv[1]):
    print(f"  {v:3} {k}")
papeis = {}
for b in bloqueios:
    papeis[b[1]] = papeis.get(b[1], 0) + 1
print("por agente (descrição):")
for k, v in sorted(papeis.items(), key=lambda kv: -kv[1]):
    print(f"  {v:3} {k}")
for b in bloqueios:
    print(" | ".join(b))
