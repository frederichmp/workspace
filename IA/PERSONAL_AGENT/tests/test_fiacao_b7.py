"""Plano 1.11-b7, P5 (C013, ACAO1 e P5.1 a P5.4): o `verificador` no C8 em duas delegações e o lançador da Web no mapa
do PROCESSO §2.

- `.claude/agents/verificador.md`: a Sequência tem os dois papéis do `docs/PROCESSO.md` §5. O **disparo** roda um
  comando e devolve o status que tiver, sem esperar nem ler. A **leitura** só lê, confere o mtime e o HEAD da 3ª linha
  e reporta a duração e a razão com o `TIMEOUT_PYTEST`. Saem "nunca em segundo plano" e "cerca de 5 min" (R1 da C7 do
  P1 do `1.11-c8-timeout`). O frontmatter (modelo, ferramentas, `maxTurns`, hook) fica igual: nenhuma permissão a mais.
- `docs/PROCESSO.md` §2 ("Pontos de entrada") e a lista do `.claude/agents/mecanico.md` trazem o
  `tools/preparar_entrada_web.ps1`.

Os testes leem a fiação; nenhum grava nela.
"""
import importlib.util
from pathlib import Path

_RAIZ = Path(__file__).resolve().parent.parent
# Como em tests/test_verificacao_padrao.py: carregar pelo caminho, sem registrar o pacote `tools` da raiz no
# sys.modules. `import tools.verificacao_padrao` esconderia o `src/tools` dos testes seguintes (ModuleNotFoundError
# de `tools.oracle_dba` na 1ª suíte do P5).
_spec = importlib.util.spec_from_file_location("verificacao_padrao", _RAIZ / "tools" / "verificacao_padrao.py")
vp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(vp)
LANCADOR = "`tools/preparar_entrada_web.ps1`"

FRONTMATTER_VERIFICADOR = """---
name: verificador
description: "Verificação antes de commit ou aceite: roda tools/verificacao_padrao.py (PROCESSO §5) e as checagens do plano contra o baseline. Somente leitura; grava só em docs/entregas/<tarefa>/."
model: haiku
color: green
tools: Bash, PowerShell, Read, Grep, Glob, Write
maxTurns: 30
hooks:
  PreToolUse:
    - matcher: "Bash|PowerShell|Read|Grep|Glob|Write|Edit"
      hooks:
        - type: command
          command: 'python -I "$CLAUDE_PROJECT_DIR/tools/guarda_agentes.py" --perfil verificador || exit 2'
          onFailure: block
---
"""

# R1 da C7 do P5: o P5 também edita o mecanico.md, então o frontmatter dele fica fixo como em 2cb6f9a.
FRONTMATTER_MECANICO = """---
name: mecanico
description: "Executa um passo já decidido de plano aprovado (docs/plans/): testes sem conexão, refatoração e documentação, só nos arquivos do pedido. Não decide segurança, não edita código do PROCESSO §2 sem autorização literal do responsável e não commita."
model: sonnet
effort: high
color: blue
tools: Read, Edit, Write, Grep, Glob, Bash, PowerShell
maxTurns: 45
hooks:
  PreToolUse:
    - matcher: "Bash|PowerShell|Read|Grep|Glob|Write|Edit"
      hooks:
        - type: command
          command: 'python -I "$CLAUDE_PROJECT_DIR/tools/guarda_agentes.py" --perfil mecanico || exit 2'
          onFailure: block
---
"""


def _ler(*partes):
    return (_RAIZ.joinpath(*partes)).read_bytes().decode("utf-8").replace("\r\n", "\n")


def _verificador():
    return _ler(".claude", "agents", "verificador.md")


def _sequencia():
    t = _verificador()
    ini = t.index("## Sequência\n")
    return t[ini:t.index("\n## ", ini + 3)]


def _em_ordem(texto, trechos):
    posicoes = [texto.index(x) for x in trechos]
    assert posicoes == sorted(posicoes), list(zip(trechos, posicoes))


def test_p5_frontmatter_do_verificador_igual_sem_permissao_a_mais():
    assert _verificador().startswith(FRONTMATTER_VERIFICADOR)


def test_p5_sequencia_com_os_dois_papeis_do_c8_e_o_papel_vindo_do_pedido():
    s = _sequencia()
    assert "O C8 é feito em duas delegações (`docs/PROCESSO.md` §5)" in s
    assert "o pedido diz qual papel é este: **disparo** ou **leitura**. Pedido sem o papel: PARE e peça." in s
    _em_ordem(s, ["1. **Disparo:**", "`python -I tools/verificacao_padrao.py --tarefa <t> --base <commit>",
                  "2. **Leitura:**", "3. Nada além do pedido."])


def test_p5_disparo_devolve_o_status_sem_esperar_nem_ler():
    s = _sequencia()
    disparo = s[s.index("1. **Disparo:**"):s.index("2. **Leitura:**")]
    for trecho in ["um comando só, com timeout 600000", "o `<rotulo>.md` por último",
                   "O harness pode mandar o comando para segundo plano: é o esperado.",
                   "Devolva o status que tiver (NÃO VERIFICADO, se foi para segundo plano) e a hora do disparo",
                   "sem esperar, sem ler as saídas, sem Monitor e sem `sleep`", "O disparo não roda de novo."]:
        assert trecho in disparo, trecho


def _leitura_do_verificador_leitura():
    """Plano 1.11-b20, P2 (DEC2 OPC_A): o papel de leitura saiu do `verificador.md` e foi, com o mesmo texto, para o
    `verificador_leitura.md`, cuja Sequência tem a leitura como item 1."""
    t = _ler(".claude", "agents", "verificador_leitura.md")
    ini = t.index("## Sequência\n")
    s = t[ini:t.index("\n## ", ini + 3)]
    return t, s[s.index("1. **Leitura:**"):s.index("2. Nada além do pedido.")]


TRECHOS_LEITURA = ["só lê as saídas do rótulo do pedido", "nunca roda o script",
                   "mtime posterior à hora do disparo citada no pedido",
                   "HEAD da 3ª linha do `<rotulo>.md` igual ao `git rev-parse HEAD`; senão, NÃO VERIFICADO",
                   "linha de resumo do `<rotulo>_pytest.txt`",
                   "a razão entre ela e o `TIMEOUT_PYTEST` do `tools/verificacao_padrao.py`",
                   "Acima de 75%, com alerta (L114)", "seção \"Verificação\" de `docs/plans/<tarefa>.md`"]


def test_p5_leitura_so_le_confere_mtime_e_head_e_reporta_duracao_e_razao():
    # 1.11-b20, P2 (DEC2 OPC_A): os mesmos trechos, agora no verificador_leitura.md, e ausentes do verificador.md.
    _, leitura = _leitura_do_verificador_leitura()
    for trecho in TRECHOS_LEITURA:
        assert trecho in leitura, trecho
        assert trecho not in _verificador(), trecho
    assert isinstance(vp.TIMEOUT_PYTEST, int) and vp.TIMEOUT_PYTEST > 0


def test_e3_checagens_da_leitura_so_de_leitura_sem_pytest_nem_script():
    """Emenda E3 (R2 da C7 do P5; C014, DEC1 e E3.1): no papel de leitura, as checagens do plano só leem.
    1.11-b20, P2 (DEC2 OPC_A): o papel de leitura é do verificador_leitura.md; o verificador.md não o tem mais."""
    texto, leitura = _leitura_do_verificador_leitura()
    checagens = leitura[leitura.index("- Faz as checagens próprias do plano"):]
    assert ("Essas checagens são só de leitura (Read, Grep e git da lista de leitura): nunca pytest, nunca o "
            "script.") in checagens
    assert texto.count("nunca pytest, nunca o script") == 1
    assert "nunca pytest, nunca o script" not in _verificador()


def test_p5_sairam_o_primeiro_plano_obrigatorio_e_os_5_min():
    t = _verificador()
    for velho in ["nunca em segundo plano", "cerca de 5 min", "em primeiro plano"]:
        assert velho not in t, velho


def test_p5_pare_aceita_o_segundo_plano_do_disparo_e_le_o_status_do_md():
    t = _verificador()
    pare = t[t.index("## Pare e informe"):t.index("## Lições")]
    assert ("o script sair com código 2 (PARE ou NÃO VERIFICADO), salvo o segundo plano do disparo, ou o "
            "`<rotulo>.md` da leitura trouxer PARE ou NÃO VERIFICADO: copie a linha do motivo;") in pare


def test_p5_mapa_do_processo_2_traz_o_lancador_nos_pontos_de_entrada():
    processo = _ler("docs", "PROCESSO.md")
    secao = processo[processo.index("## 2. Mapa de código de segurança"):processo.index("\n## 3.")]
    linha = [l for l in secao.split("\n") if l.startswith("| Pontos de entrada |")]
    assert len(linha) == 1
    assert f"lançador da entrada da Web {LANCADOR} (token por processo, plano `1.11-b7`)" in linha[0]


def test_p5_frontmatter_do_mecanico_igual_sem_permissao_a_mais():
    assert _ler(".claude", "agents", "mecanico.md").startswith(FRONTMATTER_MECANICO)


def test_p5_lista_do_mecanico_traz_o_lancador():
    mecanico = _ler(".claude", "agents", "mecanico.md")
    secao = mecanico[mecanico.index("## Código de segurança (PROCESSO §2)"):mecanico.index("Fiação do guarda:")]
    assert f"topo de `app.py` e de `src/main.py`, o lançador {LANCADOR} e o painel HITL;" in secao
