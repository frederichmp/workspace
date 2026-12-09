"""Plano 1.11-b13-b15-b16, P1 (B15; C016, ESC1; C017, A2): a suíte completa em segundo plano, com leitura separada.

- `.claude/agents/mecanico.md`: o `mecanico` roda só arquivos de teste explícitos, em primeiro plano, com timeout
  declarado de até 600000, e não roda a suíte completa (devolve "suíte pendente"). Saem "cerca de 5 min" e "Sempre em
  primeiro plano".
- `docs/PROCESSO.md` §3, "Suíte completa": só a sessão principal, em segundo plano, com o sentinela `.rc` gravado só
  depois de o pytest terminar; a espera olha o sentinela, nunca o `.txt` (C017, A2).
- `docs/PROCESSO.md` §5: o script sai do "primeiro plano e com timeout 600000".
- O frontmatter dos três agentes fica igual: nenhuma permissão a mais.

Os testes leem a fiação; nenhum grava nela, e nenhum importa `tools.*` (L117).
"""
from pathlib import Path

from tests.test_fiacao_b7 import FRONTMATTER_MECANICO, FRONTMATTER_VERIFICADOR

_RAIZ = Path(__file__).resolve().parent.parent

FRONTMATTER_SEGURANCA = """---
name: seguranca
description: "Decide e confere segurança do PROCESSO §2: kill, contas Oracle, hash, TTL, auditoria, .env e ORACLE_SANDBOX, registry. Usar antes de alterar arquivo do §2 e para conferir diff dessas áreas; não usar para leitura geral. Decide; não implementa."
model: opus
effort: xhigh
color: red
tools: Read, Grep, Glob, Bash, PowerShell, Write
maxTurns: 60
hooks:
  PreToolUse:
    - matcher: "Bash|PowerShell|Read|Grep|Glob|Write|Edit"
      hooks:
        - type: command
          command: 'python -I "$CLAUDE_PROJECT_DIR/tools/guarda_agentes.py" --perfil seguranca || exit 2'
          onFailure: block
---
"""

COMANDO_SUITE = ("`env -u ORACLE_SANDBOX PYTHONDONTWRITEBYTECODE=1 <python> -m pytest -q -rs -p no:cacheprovider > "
                 "<pasta>/pytest_<passo>.txt 2>&1; echo $? > <pasta>/pytest_<passo>.rc`")


def _ler(*partes):
    return (_RAIZ.joinpath(*partes)).read_bytes().decode("utf-8").replace("\r\n", "\n")


def _secao(texto, titulo):
    ini = texto.index(titulo)
    fim = texto.find("\n## ", ini + len(titulo))
    return texto[ini:] if fim < 0 else texto[ini:fim]


def _testes_do_mecanico():
    return _secao(_ler(".claude", "agents", "mecanico.md"), "## Testes\n")


def _processo():
    return _ler("docs", "PROCESSO.md")


def _suite_completa():
    s3 = _secao(_processo(), "## 3. Delegação\n")
    ini = s3.index("- **Suíte completa** (plano `1.11-b13-b15-b16`, B15):")
    fim = s3.find("\n- **", ini + 5)
    return s3[ini:] if fim < 0 else s3[ini:fim]


def test_b15_mecanico_so_subconjunto_em_primeiro_plano_com_teto_declarado():
    t = _testes_do_mecanico()
    assert ("- Só o arquivo ou o teste do passo, com os arquivos de teste explícitos no comando, em primeiro plano e com "
            "timeout declarado de até 600000; nunca em segundo plano, Monitor ou `sleep`.") in t
    assert ("`env -u ORACLE_SANDBOX PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -rs -p no:cacheprovider "
            "tests/<arquivo>`") in t
    assert "[tests/<arquivo>]" not in t


def test_b15_mecanico_nao_roda_a_suite_completa_e_devolve_suite_pendente():
    t = _testes_do_mecanico()
    assert ("- A suíte completa não é sua: não a rode. No retorno, escreva \"suíte pendente\"; quem a roda é a sessão "
            "principal (`docs/PROCESSO.md` §3, \"Suíte completa\").") in t
    assert "a suíte, uma vez no fim" not in t


def test_b15_sairam_os_5_min_e_o_primeiro_plano_obrigatorio_do_mecanico():
    m = _ler(".claude", "agents", "mecanico.md")
    for velho in ["cerca de 5 min", "Sempre em primeiro plano", "a suíte leva"]:
        assert velho not in m, velho


def test_b15_processo_5_script_sem_primeiro_plano():
    p = _processo()
    assert "em primeiro plano e com timeout 600000" not in p
    s5 = _secao(p, "## 5. Verificação padrão\n")
    assert ("**Script.** Os passos 0 a 3 rodam com um comando; no C8, pelas duas delegações abaixo, em que o segundo "
            "plano é o esperado:") in s5


def test_b15_processo_3_suite_so_da_sessao_principal_em_segundo_plano_com_leitura_separada():
    s = _suite_completa()
    assert ("só a sessão principal a roda, sempre em segundo plano, com a saída em arquivo e a leitura separada, como "
            "no C8 (§5).") in s
    assert ("Subagente roda só arquivos de teste explícitos, em primeiro plano, com timeout declarado de até "
            "600000.") in s
    assert "A duração não tem número fixo; a referência é a do último C8." in s
    passos = ["  1. **Disparo:**", "  2. **Espera:**", "  3. **Leitura:**"]
    posicoes = [s.index(x) for x in passos]
    assert posicoes == sorted(posicoes)


def test_b15_sentinela_rc_gravado_so_depois_do_pytest():
    s = _suite_completa()
    assert COMANDO_SUITE in s
    assert "só depois de o pytest terminar, o sentinela `pytest_<passo>.rc` com o código de saída" in s
    cmd = COMANDO_SUITE
    assert cmd.index("-m pytest") < cmd.index("> <pasta>/pytest_<passo>.txt") < cmd.index("; echo $? > ")


def test_b15_espera_pelo_sentinela_nunca_pelo_txt_com_teto_e_pare():
    s = _suite_completa()
    espera = s[s.index("  2. **Espera:**"):s.index("  3. **Leitura:**")]
    assert "**Espera:** pelo sentinela `.rc`, nunca pelo `.txt`." in espera
    assert "existência e mtime do `.txt` não provam o fim" in espera
    assert "Consultas curtas, sem `sleep` longo numa chamada, com teto de 20 min." in espera
    assert "Sem sentinela no teto: PARE." in espera
    leitura = s[s.index("  3. **Leitura:**"):]
    assert "só com o sentinela presente" in leitura


def test_r1_c7_excecao_do_verificador_no_disparo_do_c8():
    # R1 da C7 do P1 (C018, DEC1): no C8, quem dispara o script com a suíte é o `verificador` (§5).
    s = _suite_completa()
    assert "fora do script do §5, só a sessão principal a roda" in s
    assert "A exceção é o `verificador` no disparo do C8, que roda a suíte pelo script (§5)." in s


def test_r2_c7_disparo_com_sentinela_livre_e_hora_anotada():
    # R2 da C7 do P1 (C018, DEC1): um `.rc` velho não pode passar pelo fim do disparo novo.
    s = _suite_completa()
    disparo = s[s.index("  1. **Disparo:**"):s.index("  2. **Espera:**")]
    assert ("antes, a sessão confere que não há `pytest_<passo>.txt` nem `pytest_<passo>.rc` na pasta (sentinela "
            "livre); se houver, usa outro `<passo>`, sem apagar. A sessão anota a hora do disparo.") in disparo
    assert disparo.index("sentinela livre") < disparo.index(COMANDO_SUITE)


def test_r2_c7_leitura_recusa_rc_anterior_ao_disparo_vazio_ou_sem_resumo():
    s = _suite_completa()
    leitura = s[s.index("  3. **Leitura:**"):]
    assert ("Um `.rc` com mtime anterior ao disparo ou vazio, ou um `.txt` sem linha de resumo, é NÃO "
            "VERIFICADO.") in leitura


def test_b15_frontmatter_dos_tres_agentes_igual_sem_permissao_a_mais():
    assert _ler(".claude", "agents", "mecanico.md").startswith(FRONTMATTER_MECANICO)
    assert _ler(".claude", "agents", "verificador.md").startswith(FRONTMATTER_VERIFICADOR)
    assert _ler(".claude", "agents", "seguranca.md").startswith(FRONTMATTER_SEGURANCA)
