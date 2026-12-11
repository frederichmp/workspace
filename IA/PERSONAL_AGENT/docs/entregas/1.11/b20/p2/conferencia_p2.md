# C7 do P2, plano `1.11-b20`: conferência do `seguranca`

- Modelo: claude-opus-5-5 (subagente `seguranca`). Data: 2026-12-11. Base: `main`, HEAD `bd72646`.
- Escopo: diff do working tree em `.claude/agents/verificador.md`, `.claude/agents/verificador_leitura.md` (novo), `docs/PROCESSO.md`, `tests/test_fiacao_b7.py`, `tests/test_fiacao_b20.py` (novo); saídas em `docs/entregas/1.11/b20/p2/`.
- Status: **PENDENTE**. Os pontos 1, 2, 4 e 5 estão conformes. O ponto 3 depende da sonda S1 (§3), que a sessão principal roda, e tem um provável bloqueio indevido de forma comum (AJ1).

## 1. Frontmatter e hook do `verificador_leitura` [C]

- `.claude/agents/verificador_leitura.md:1-15`: `model: haiku`, `tools: Bash, Read, Grep, Glob, Write` (sem PowerShell e sem Edit), `maxTurns: 30`, matcher `Bash|PowerShell|Read|Grep|Glob|Write|Edit` igual ao do `verificador`, comando `python -I "$CLAUDE_PROJECT_DIR/tools/guarda_agentes.py" --perfil verificador_leitura || exit 2`, `onFailure: block`. Conforme §4 P2 do plano (`docs/plans/1.11-b20.md:61`).
- O perfil existe no guarda: `tools/guarda_agentes.py:44` (`PERFIS`) e `:46` (`PERFIS_R4`); o argparse aceita (`:1954`, `choices=PERFIS`). O R6L só se aplica ao ramo do shell (`:1906-1910`): Read, Grep, Glob e Write não passam por ele.
- Frontmatter do `verificador.md` sem mudança: o diff não toca as linhas 1-15, e `tests/test_fiacao_b7.py:81` e `tests/test_fiacao_b15.py` passam.
- Matcher com PowerShell e Edit, que o agente não tem: é defesa em profundidade, sem efeito colateral (o R6L barra o PowerShell, `guarda_agentes.py:1804-1805`).

## 2. Texto da leitura e o que ela precisa [C]

- Comparação byte a byte: `verificador.md:32-35` de `bd72646`, com "2." trocado por "1.", é **igual** a `verificador_leitura.md:27-30` (diff vazio, comando no fim deste arquivo). Linha nova `:31`: o script e o `TIMEOUT_PYTEST` se leem pela ferramenta Grep ou Read.
- Mantidos: "Gravação" (sem as duas formas só de PowerShell, coerente com `tools:`), git que não altera índice, teto de 15 e `maxTurns` 30, "critério ambíguo", frase do Grep do `.env`, "Bloqueio é PARE", L4, L15, L21, baseline e "Retorno" igual.
- Ajustes corretos: o "Pare" perdeu "código 2" e "sequência manual do §5" (rodariam o script ou o pytest), e a L12 perdeu "pare antes do pytest".
- **AJ2 (contradição interna, a corrigir):** `verificador_leitura.md:26` diz que leitura sem a hora do disparo "é PARE", e `:39` diz que é "NÃO VERIFICADO". Nos dois casos o fluxo falha fechado (não lê), mas o status da 1ª linha fica ambíguo. O PROCESSO §5 item 4 usa NÃO VERIFICADO para saída que não se confere.

## 3. O R6L deixa passar o que o corpo manda fazer [PENDENTE: sonda S1]

A sonda que rodei (`gs.decidir` sobre texto) foi barrada pelo meu próprio guarda (R6, perfil `seguranca`), porque a lista cita o nome do script. Parei ali, sem contornar (L33). Por isso a análise abaixo é estática, feita em `guarda_agentes.py:1591-1618` (`_comandos_simples`) e `:1798-1833` (`r6l_leitura`), e é inferência até a S1 rodar.

### Formas que o corpo manda usar

| Forma | Esperado |
|---|---|
| `git rev-parse HEAD`; `git log -1 --format=%H` | LIVRE |
| `stat -c '%y %n' docs/entregas/t/c8.md`; `ls -la --time-style=full-iso docs/entregas/t/` | LIVRE |
| `head -n 3 docs/entregas/t/c8.md`; `head -3 docs/entregas/t/c8.md \| tail -1` | LIVRE |
| `tail -n 3 docs/entregas/t/c8_pytest.txt`; `grep -nE 'passed\|failed' docs/entregas/t/c8_pytest.txt` | LIVRE |
| `O=docs/entregas/t/x.txt; git status --short > $O` (forma da "Gravação") | LIVRE |
| `git status --short > docs/entregas/t/chk.txt; grep -n Verifica docs/plans/1.11-b20.md >> docs/entregas/t/chk.txt` | LIVRE |
| `(git status --short; ls docs) > docs/entregas/t/chk.txt` | LIVRE no R6L (o R4 precisa confirmar) |
| `git status --short && git diff --stat bd72646 HEAD > docs/entregas/t/chk.txt 2>&1` | LIVRE (`2` sai com o redirecionamento, `:1605`) |
| `sha256sum .claude/agents/verificador.md tools/guarda_agentes.py .claude/settings.json` | LIVRE (`.py` precedido de `.` não casa, `:1790`) |
| duas linhas separadas por quebra de linha (`git status --short` e `grep -n x docs/PROCESSO.md`) | LIVRE |
| Read e Grep do `tools/verificacao_padrao.py`; Write em `docs/entregas/t/leitura.md` | LIVRE |

### Barradas de propósito

| Forma | Esperado |
|---|---|
| `sha256sum tools/verificacao_padrao.py`; `grep -n TIMEOUT_PYTEST tools/verificacao_padrao.py`; `grep -n py docs/entregas/t/c8.md` | BLOQ R6L. O corpo manda usar a ferramenta Grep ou Read (`:31`, `:34`) |
| Write em `docs/plans/x.md` | BLOQ R4 |

### Barradas e prováveis na leitura (bloqueio indevido)

| Forma | Esperado |
|---|---|
| `{ git status --short; grep -c x docs/PROCESSO.md; } > docs/entregas/t/chk.txt` | BLOQ R6L: `{` vira palavra e fica fora do `SO_TEXTO` (`:1593`, `:1831`) |
| `for f in docs/entregas/t/*.txt; do stat -c %Y $f; done` | BLOQ R6L |
| `date`; `test -f docs/entregas/t/c8.md`; `diff a b`; `sort a`; `sed -n 3p a`; `find docs/entregas/t -newer x` | BLOQ R6L (fora do `SO_TEXTO`, `:1569-1572`) |

**Achado (inferência):** o corpo manda juntar as checagens "num só comando, com a saída em arquivo" (`:30`). A forma mais comum no Bash para isso, `{ ...; } > arquivo`, cai no R6L. O mesmo vale para laço, `date`, `diff` e `sort`, que o "e afins" de `:34` sugere que passem. Isso falha fechado (não é risco), mas vira PARE no C8 do P4 e uma delegação a mais. A L43 (`docs/PROCESSO.md:305`) pede reprocessar as chamadas reais antes de regra nova do guarda, e não há registro disso em `docs/entregas/1.11/b20/` (Grep de `L43|transcri|chamadas reais` vazio).

**Sonda S1 (a sessão principal roda):** `python -I -B -c` que carrega o `tools/guarda_agentes.py` por `spec_from_file_location` e chama `gs.decidir("verificador_leitura", "Bash", {"command": c}, raiz, raiz, <scratchpad>)` para cada linha das tabelas acima, e `decidir` com Read, Grep e Write nos casos de ferramenta. Critério: o veredito obtido igual ao esperado. Divergência numa forma "LIVRE" é NÃO CONFORME do ponto 3.

**Sonda S2 (L43):** reprocessar pela mesma chamada os comandos Bash dos papéis de leitura do `verificador` nas transcrições dos C8 anteriores (`medir_subagentes.py`), com o perfil `verificador_leitura`, e explicar cada bloqueio.

## 4. DEC2: nenhuma asserção enfraquecida [C]

- Os testes `:85`, `:95` e `:132` de `bd72646` (sequência com os dois papéis; delimitador do disparo; "Pare" com "da leitura") estão **sem mudança**. Hoje são `tests/test_fiacao_b7.py:85`, `:95` e `:146`. Continuam válidos porque o item 2 do `verificador.md:32` continua lá, agora como PARE, e `:38` mantém "da leitura".
- `:103` e `:116` de `bd72646` foram re-apontados: os mesmos 8 trechos (`TRECHOS_LEITURA`, `:112-117`), no mesmo recorte de item, agora no `verificador_leitura.md` (`:103-109`). Ganharam a ausência de cada trecho no `verificador.md` (`:125`). A `count == 1` passou para o arquivo novo (`:136`) e ganhou a ausência no antigo (`:137`). A asserção do `TIMEOUT_PYTEST` ficou (`:126`). Resultado: mais forte, não mais fraco.
- Controle negativo [C, saída fornecida]: em `bd72646`, 12 falhas (os 10 de `test_fiacao_b20.py` e os 2 re-apontados), com 8 passando (`controle_negativo_bd72646.txt:337`). Em `255c70b`, 11 falhas, e `test_perfil_de_cada_agente_existe_no_guarda` passa, como esperado, porque o perfil e o `.md` faltam juntos (`controle_negativo_255c70b.txt:319`).
- Corroboração: `env -u ORACLE_SANDBOX PYTHONDONTWRITEBYTECODE=1 <pythoncore-3.15>/python.exe -m pytest -q -p no:cacheprovider tests/test_fiacao_b20.py tests/test_fiacao_b7.py tests/test_fiacao_b15.py` deu 31 passed.

## 5. PROCESSO §3 e §5 [C]

- §3 (`docs/PROCESSO.md:56`, `:74`, `:82-83`, `:87-89`, `:99`): linha na tabela de agentes e na de retorno, teto, `maxTurns`, R4 e item do R6L. O texto do R6L confere com `guarda_agentes.py:1798-1833`: `SO_TEXTO`, H1, H2, interpretador e pytest, script, substituição, PowerShell e falha fechada.
- §5 (`:174-181`): o título e os itens 2 e 4 com o agente de cada chamada.
- Fora do pedido, opcional: a tabela do ciclo (`:16`) só cita o `verificador` no passo 5.

## Errata e registro para o §9.2 do plano (não decido)

- **E1:** só 2 testes foram re-apontados, não 3. O `:95` ficou igual porque o item 2 foi mantido como PARE, e a DEC2 previa trocar o delimitador.
- **E2:** a nota do controle negativo em `255c70b` (§3 acima).
- **E3:** o hash mudou também no `docs/PROCESSO.md` (`hash_fiacao_antes_p2.txt` contra `hash_fiacao_antes_c7.txt`), e o §6 diz "só nos 2 `.md`". O §4 do P2 manda editar o PROCESSO, então é critério ambíguo (`1.11-b20.md:63` e `:97`). O `guarda_agentes.py` e o `settings.json` ficaram iguais [C].
- **E4:** o `subconjunto_p2.txt` mostra 512 passed sem a linha de comando: registrar quais arquivos (L21).
- **Residual:** texto do `verificador.md:28` ("ou **leitura**") e `:38` ("da leitura") mantido para não mexer nos testes `:85` e `:132`. É inócuo, porque o item 2 manda PARE.

## Mudança mínima proposta (sessão principal, Opus; fiação)

- **AJ1** (`verificador_leitura.md`, item 1 ou 4): "Para juntar as checagens use `;` ou `&&`, com `>` e `>>` para o arquivo; `{ ...; }`, laço, `date`, `diff`, `sort`, `sed`, `find` e `test` não passam (R6L): compare pela leitura."
  - Teste em `tests/test_fiacao_b20.py`: a frase presente, e um teste parametrizado que chama `gs.decidir` com as formas LIVRE da tabela (e com `{ ...; } > f` BLOQ), ligando o corpo ao guarda (L23).
  - Controle negativo: a asserção da frase falha no texto atual. Mutação de controle: tirar `head` do `SO_TEXTO` faz o teste parametrizado falhar.
- **AJ2:** alinhar `:26` com `:39` (NÃO VERIFICADO) e ajustar a asserção nova de `test_fiacao_b20.py:110-111`, que é deste mesmo P2. Controle negativo: a asserção com o texto alinhado falha hoje.

Comando da comparação do §2: `git show bd72646:IA/PERSONAL_AGENT/.claude/agents/verificador.md | sed -n '32,35p' | sed '1s/^2\. /1. /'` contra `sed -n '27,30p' .claude/agents/verificador_leitura.md | tr -d '\r'`, com diff vazio.
