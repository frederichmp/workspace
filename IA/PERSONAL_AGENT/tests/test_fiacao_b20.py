"""Plano 1.11-b20, P2: a leitura do C8 no agente próprio `verificador_leitura`, com `--perfil verificador_leitura` no
hook (R6L do P1), e o `verificador` só com o disparo.

- `.claude/agents/verificador_leitura.md` (novo): haiku, sem PowerShell, `maxTurns` 30, hook com o perfil novo; o papel
  de leitura com o texto que estava no `verificador.md` (DEC2 OPC_A) e a leitura do script pela ferramenta Grep ou Read.
- `.claude/agents/verificador.md`: o item 2 da Sequência vira PARE ("leitura é do `verificador_leitura`"); o
  frontmatter fica igual (`tests/test_fiacao_b7.py` e `tests/test_fiacao_b15.py`).
- `docs/PROCESSO.md`: §3 com o agente nas tabelas, nos tetos, no R4 e no R6L; §5 com as duas chamadas.

Os testes leem a fiação; nenhum grava nela.
"""
import importlib.util
import re
from pathlib import Path

import pytest
import yaml

_RAIZ = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("guarda_agentes_b20", _RAIZ / "tools" / "guarda_agentes.py")
gs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gs)

FRONTMATTER_LEITURA = """---
name: verificador_leitura
description: "Leitura do C8 (PROCESSO §5): só lê as saídas do tools/verificacao_padrao.py já disparado pelo verificador e reporta contra o baseline. Não roda interpretador, pytest nem o script; grava só em docs/entregas/<tarefa>/."
model: haiku
color: cyan
tools: Bash, Read, Grep, Glob, Write
maxTurns: 30
hooks:
  PreToolUse:
    - matcher: "Bash|PowerShell|Read|Grep|Glob|Write|Edit"
      hooks:
        - type: command
          command: 'python -I "$CLAUDE_PROJECT_DIR/tools/guarda_agentes.py" --perfil verificador_leitura || exit 2'
          onFailure: block
---
"""
FRASE_GREP = ("Busca de texto que cite um leitor do `.env` (`load_dotenv`, `dotenv_values`, `-m dotenv`): só pela "
              "ferramenta Grep, com `path` explícito; nunca pelo shell.")
PARE_DO_VERIFICADOR = ("2. **Leitura:** não é deste agente. É do `verificador_leitura` (plano `1.11-b20`), cujo guarda "
                       "não roda interpretador. Pedido de leitura é PARE: informe \"leitura é do "
                       "`verificador_leitura`\", sem ler as saídas.")


def _ler(*partes):
    return (_RAIZ.joinpath(*partes)).read_bytes().decode("utf-8").replace("\r\n", "\n")


def _agente(nome):
    return _ler(".claude", "agents", f"{nome}.md")


def _frontmatter(texto):
    assert texto.startswith("---\n")
    return yaml.safe_load(texto[4:texto.index("\n---\n", 4)])


def _secao(texto, titulo):
    ini = texto.index(titulo)
    fim = texto.find("\n## ", ini + 3)
    return texto[ini:] if fim < 0 else texto[ini:fim]


# ---------- frontmatter ----------

def test_frontmatter_do_verificador_leitura_fixo():
    assert _agente("verificador_leitura").startswith(FRONTMATTER_LEITURA)


def test_frontmatter_valida_como_yaml_e_sem_powershell():
    fm = _frontmatter(_agente("verificador_leitura"))
    assert fm["name"] == "verificador_leitura"
    assert fm["model"] == "haiku"
    assert fm["maxTurns"] == 30
    ferramentas = [x.strip() for x in fm["tools"].split(",")]
    assert ferramentas == ["Bash", "Read", "Grep", "Glob", "Write"]
    assert "PowerShell" not in ferramentas and "Edit" not in ferramentas
    (grupo,) = fm["hooks"]["PreToolUse"]
    (hook,) = grupo["hooks"]
    assert hook["type"] == "command" and hook["onFailure"] == "block"
    assert hook["command"].endswith("--perfil verificador_leitura || exit 2")


def test_hook_igual_ao_do_verificador_salvo_o_perfil():
    novo = _frontmatter(_agente("verificador_leitura"))["hooks"]
    velho = _frontmatter(_agente("verificador"))["hooks"]
    assert novo["PreToolUse"][0]["matcher"] == velho["PreToolUse"][0]["matcher"]
    cmd_velho = velho["PreToolUse"][0]["hooks"][0]["command"]
    assert novo["PreToolUse"][0]["hooks"][0]["command"] == cmd_velho.replace(
        "--perfil verificador ", "--perfil verificador_leitura ")


def test_perfil_de_cada_agente_existe_no_guarda():
    vistos = set()
    for md in sorted((_RAIZ / ".claude" / "agents").glob("*.md")):
        fm = _frontmatter(_ler(".claude", "agents", md.name))
        perfis = re.findall(r"--perfil (\S+)", fm["hooks"]["PreToolUse"][0]["hooks"][0]["command"])
        assert perfis == [fm["name"]], (md.name, perfis)
        assert fm["name"] in gs.PERFIS, md.name
        vistos.add(fm["name"])
    assert vistos == set(gs.PERFIS)


# ---------- corpo do verificador_leitura ----------

def test_leitura_le_o_script_pela_ferramenta_e_nao_dispara():
    t = _agente("verificador_leitura")
    seq = _secao(t, "## Sequência\n")
    # AJ2 da C7 do P2: o pedido sem a hora do disparo é NÃO VERIFICADO aqui e no "Pare e informe".
    assert ("Você faz só o papel de **leitura** do C8 (`docs/PROCESSO.md` §5). O disparo é do `verificador`: pedido "
            "de disparo é PARE; pedido de leitura sem a hora do disparo é NÃO VERIFICADO.") in seq
    leitura = seq[seq.index("1. **Leitura:**"):seq.index("2. Nada além do pedido.")]
    assert ("O `tools/verificacao_padrao.py` e o `TIMEOUT_PYTEST` se leem pela ferramenta Grep ou Read, nunca pelo "
            "shell.") in leitura
    for ausente in ["**Disparo:**", "python -I tools/verificacao_padrao.py", "timeout 600000", "sequência manual",
                    "PowerShell`", "Set-Content", "robocopy"]:
        assert ausente not in t, ausente


def test_leitura_cita_o_r6l_e_a_frase_do_grep():
    t = _agente("verificador_leitura")
    assert "nem PowerShell (R6L)" in t
    assert "Busca de texto que cite `python`, `pytest` ou o script: pela ferramenta Grep." in t
    assert t.count(FRASE_GREP) == 1
    assert "Bloqueio é PARE: informe, não contorne." in t


def test_leitura_pare_sem_rodar_nada_e_retorno():
    t = _agente("verificador_leitura")
    pare = _secao(t, "## Pare e informe")
    assert "o `<rotulo>.md` trouxer PARE ou NÃO VERIFICADO: copie a linha do motivo;" in pare
    assert "NÃO VERIFICADO; gerar a saída é do disparo, não seu;" in pare
    assert "código 2" not in pare
    ret = _secao(t, "## Retorno (até 1.500 caracteres)\n")
    assert "Linha 1: `OK`, `FALHA`, `PARE` ou `NÃO VERIFICADO`" in ret


# ---------- AJ1 da C7 do P2: o corpo diz quais formas de shell passam, e o guarda concorda (L23, L43) ----------

E = "docs/entregas/t"
# As formas que a seção "Shell da leitura (R6L)" manda usar, com <t> e <rotulo> preenchidos.
FORMAS_DO_CORPO = [
    f"O={E}/leitura.txt; git rev-parse HEAD > $O; tail -n 5 {E}/c8_pytest.txt >> $O",
    f"git rev-parse HEAD && head -n 3 {E}/c8.md",
    f"ls -l --time-style=full-iso {E}/c8*",
    f"stat -c '%y %n' {E}/c8.md {E}/c8_pytest.txt {E}/c8_greps.txt",
    f"head -n 5 {E}/c8.md; tail -n 5 {E}/c8_pytest.txt",
    f"echo \"--- resumo\"; grep -n passed {E}/c8_pytest.txt",
]
# Formas que pararam leituras reais do C8 na sonda S2 do P2 (transcrições dos `verificador` de leitura), reduzidas.
FORMAS_QUE_PARARAM = [
    "date -d @0",
    f"for f in {E}/c8.md {E}/c8_pytest.txt; do stat -c '%y %n' \"$f\"; done",
    "sed -n 44,52p docs/PROCESSO.md",
    f"echo \"--- pytest resumo\"; tail -n 5 {E}/c8_pytest.txt",
    "grep -n TIMEOUT_PYTEST tools/verificacao_padrao.py",
    f"{{ git rev-parse HEAD; tail -n 5 {E}/c8_pytest.txt; }} > {E}/leitura.txt",
    "cd docs && ls",
]


def _decide_leitura(comando):
    return gs.decidir("verificador_leitura", "Bash", {"command": comando}, str(gs.RAIZ))


def test_corpo_tem_a_secao_do_shell_da_leitura():
    s = _secao(_agente("verificador_leitura"), "## Shell da leitura (R6L)\n")
    assert "Uma parte barrada barra o comando inteiro, e bloqueio é PARE." in s
    assert "`ls -l --time-style=full-iso docs/entregas/<t>/<rotulo>*`" in s
    assert "a ferramenta Read com `offset` e `limit`" in s
    # AJ3 da reconferência: só sed, date, for e o texto citado pararam leituras reais (S2); os demais são do guarda.
    assert ("Não passam: `sed`, `date` e `for`, que já pararam leituras reais do C8; `{ ...; }`, `cd`, `diff`, "
            "`sort`, `find` e `test`;") in s
    assert ("inclusive em `echo` de rótulo (`echo \"--- pytest\"`), o que também já parou leituras reais.") in s


@pytest.mark.parametrize("comando", FORMAS_DO_CORPO)
def test_formas_do_corpo_passam_no_guarda(comando):
    assert _decide_leitura(comando) == (False, ""), comando


@pytest.mark.parametrize("comando", FORMAS_QUE_PARARAM)
def test_formas_que_pararam_seguem_barradas_pelo_r6l(comando):
    bloqueia, motivo = _decide_leitura(comando)
    assert bloqueia and "(R6L, perfil verificador_leitura)" in motivo, (comando, motivo)


# ---------- verificador só com o disparo ----------

def test_verificador_so_dispara_e_leitura_vira_pare():
    seq = _secao(_agente("verificador"), "## Sequência\n")
    assert PARE_DO_VERIFICADOR in seq
    item2 = seq[seq.index("2. **Leitura:**"):seq.index("3. Nada além do pedido.")]
    assert item2.strip() == PARE_DO_VERIFICADOR
    assert "1. **Disparo:**" in seq and "`python -I tools/verificacao_padrao.py --tarefa <t>" in seq


# ---------- PROCESSO §3 e §5 ----------

def test_processo_3_com_o_agente_novo():
    p = _ler("docs", "PROCESSO.md")
    s3 = _secao(p, "## 3. Delegação\n")
    assert ("| `verificador_leitura` | haiku, padrão | leitura do C8 (§5): só lê as saídas do disparo e reporta | "
            "disparo; rodar programa; corrigir qualquer coisa | `docs/entregas/<tarefa>/`, não rastreado |") in s3
    assert "| `verificador_leitura` | `OK`, `FALHA`, `PARE`, `NÃO VERIFICADO` | 1.500 caracteres |" in s3
    assert "15 no `verificador` e no `verificador_leitura`" in s3
    assert "30 no `verificador` e no `verificador_leitura`" in s3
    assert "(R4), no `verificador`, no `verificador_leitura` e no `seguranca`:" in s3
    assert "o `verificador` e o `verificador_leitura` gravam em `docs/entregas/`" in s3
    assert "programa no shell do `verificador_leitura` (R6L, plano `1.11-b20`)" in s3


def test_processo_5_c8_com_as_duas_chamadas():
    s5 = _secao(_ler("docs", "PROCESSO.md"), "## 5. Verificação padrão\n")
    assert ("O C8 é feito em duas chamadas: o disparo pelo `verificador` e a leitura pelo `verificador_leitura`, cujo "
            "guarda não roda interpretador (R6L):") in s5
    assert "2. **Disparo:** a primeira chamada, do `verificador`, roda" in s5
    assert "4. **Leitura:** a segunda chamada, do `verificador_leitura`, só lê as saídas" in s5
    assert "duas chamadas do `verificador`:" not in s5
