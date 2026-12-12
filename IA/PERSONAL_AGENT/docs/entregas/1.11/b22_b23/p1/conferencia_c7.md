# C7 do P1 (plano 1.11-b22-b23): R1/R4/R5 para `git archive -o` e `git help`

Agente `seguranca`, modelo claude-opus-5-5, 2026-12-11. Base `main` HEAD `cd5a06b` + working tree (diff de
`tools/guarda_agentes.py`, `tests/test_guarda_agentes.py`, `docs/PROCESSO.md`; `tests/test_guarda_git_archive_help.py` novo).
Modelo de ameaça (PROCESSO §3): acidente de subagente, não sandbox. Evasão deliberada é residual.

**Veredito: NÃO CONFORME em um ponto (B23: `git -h <cmd>` global continua livre e abre a página).** B22, DEC7, `temp=_TEMP` e
o `-C "~"` estão CONFORMES. A correção é pequena (uma condição e quatro casos de teste).

## 1. Fatos verificados agora

- Corroboração (não é o [C] da suíte): `env -u ORACLE_SANDBOX <python 3.15> -m pytest -q -p no:cacheprovider
  tests/test_guarda_git_archive_help.py tests/test_guarda_agentes.py` → `1196 passed, 13 warnings`.
- `controle_negativo.txt`: 165 failed / 103 passed em `cd5a06b` (bloqueios novos falham no código velho).
- `mut_p1c.md`: 26 mutantes, todos DETECTADA, m0 268 passed.
- `l43_velho_novo_v2.txt`: transcrições 1442, BLOQ→LIB 0, LIB→BLOQ 0. Corpus dos testes: BLOQ→LIB 15, todos
  `archive --output…` no `mecanico` (DEC1: livre salvo R5) ou `--outp` (medido: "Unexpected option", não grava,
  `medicao.md:15`); LIB→BLOQ 217, todos `archive -o` nos perfis do R4/R5 ou ajuda. Nenhum fora do pretendido.
- Hook: `decidir` usa `tempfile.gettempdir() if temp is None else temp` (`tools/guarda_agentes.py:1992`).
- Documentação instalada do git (`C:\Program Files\Git\mingw64\share\doc\git-doc\git.html:506-517`): `-h` e `--help`
  globais são a mesma opção; "If a Git command is named this option will bring up the manual page for that command",
  convertida em `git help …`.

## 2. Pontos

### 2.1 DEC7 OPC_A (C056): forma antiga do §5 item 4 vai para os bloqueados R4. CONFORME
- `tests/test_guarda_agentes.py:40-42`: entrou `git -C "$R" archive --format=tar -o "{_TMP}/iso_c4_101500/copia.tar" …`;
  a forma com `"$T/copia.tar"` está em `tests/test_guarda_git_archive_help.py:45` (DESTINO_FORA: R4 nos 3 perfis do R4 e
  LIVRE no `mecanico`, linhas 136-146).
- Não é expectativa trocada para o código passar: é a consequência direta da DEC1 OPC_A (plano §5 e §9: "o destino por
  variável sem valor literal passa a bloquear nos perfis do R4"). O sentido é mais restritivo, e o caso antigo continua
  coberto, agora com a expectativa nova e em 4 perfis em vez de 1.
- A forma nova cobre a combinação "-C não literal + destino absoluto literal" (`_git_grava` põe a base em DESCONHECIDO,
  `tools/guarda_agentes.py:1431-1432`; o absoluto resolve sem base, `:1089-1091`), que é exatamente a do PROCESSO §5 item 4.
- **Registro:** não achei o literal da DEC7 nem o C056 no plano §5, no `GOVERNANCA_LOG.md` nem em
  `docs/entregas/1.11/b22_b23/` (Grep). PENDENTE: a sessão principal registra o literal da aprovação no fechamento (L2:
  não atribuo a aprovação sem ver o literal).

### 2.2 `temp=_TEMP` em `test_comandos_liberados`. CONFORME
- No projeto, `_TEMP = tempfile.gettempdir()` (`tests/test_guarda_agentes.py:26`), o mesmo valor do padrão do `decidir`
  (`tools/guarda_agentes.py:1992`): para os demais casos de COMANDOS_LIBERADOS o resultado é idêntico. Só na cópia do
  controle de mutação (raiz dentro da pasta temporária, B58) a pasta vira `<unidade>\guarda_temp_teste`, mesmo padrão já
  usado em `tests/test_guarda_agentes.py:480-484`. Não enfraquece asserção.
- Residual leve (não bloqueia): `test_comandos_liberados` deixou de exercitar o `temp=None`. O caminho padrão segue
  coberto pelos demais testes que chamam `_decide` (`:32-33`), mas nenhum fixa que "padrão == gettempdir()". Opcional:
  um teste que, fora da cópia (`skipif` pela mesma condição da linha 27), chama `decidir` sem `temp` no caso literal.

### 2.3 `-C "~"` (com e sem aspas). CONFORME, falha fechada
- `tools/guarda_agentes.py:1429-1433`: `-C` sem valor, base já desconhecida ou valor que começa com `~` → base
  `{DESCONHECIDO}`. Mesmo critério do `cd` (`:1187`) e do resolvedor (`:1086`).
- Sem aspas o bash expande para a pasta do usuário; com aspas o git recebe `~` literal (pasta `~` relativa). Nos dois o
  guarda não afirma o destino: destino relativo fica sem valor (`:1092`) → R4 "destino não resolvido" nos perfis do R4;
  o R5 continua casando pelo texto (`git -C ~ archive -o .claude/settings.json` = R5 nos 4 perfis, teste
  `DESTINO_FIACAO`). Destino absoluto literal continua resolvido. Testado em Bash e PowerShell
  (`tests/test_guarda_git_archive_help.py:51-53, 199-202`) e com mutante `M_C_SEM_TIL` DETECTADA.

### 2.4 B22 (`archive -o`/`--output`). CONFORME
- `_opcao_perigosa(args, sub)` tira o `--output` só no `archive` (`:221-230`); `--remote`/`--exec` seguem barrados.
- `_git_grava` (`:1419-1464`) cobre `-o X`, `-oX`, `--output=X`, `--output X`, antes e depois do tree-ish, para no `--`;
  formas com valor não resolvido caem no ramo do bruto e viram destino desconhecido (R4 fecha). Coerente com o medido
  (`medicao.md:9-15`) e com o parser do git (o 1º passe do `cmd_archive` não aceita abreviação; grupo curto morre no 2º).
- `git.exe`/caminho completo chegam ao `_git_grava` (`_nome_comando`, `:978-982`).
- §5 item 4 do PROCESSO: literal, nome único, remoção e fora do OneDrive (`medicao.md:21`). O realpath resolve o 8.3
  (`<u>~1`) do scratchpad (`:355-364`).

### 2.5 B23 (`git help`/`--help`). NÃO CONFORME: falta o `-h` global seguido de comando
- **Fato (código):** no laço das opções globais (`tools/guarda_agentes.py:240-252`), `-h` não é `-c`, não redireciona e
  `_e_help("-h")` é falso (`:214-217`, exige 3+ caracteres): `i += 1`. Em `git -h log`, `sub = "log"` (GIT_LEITURA) →
  LIVRE nos 4 perfis. Idem `git -C docs -h log` e `git --no-pager -h log`.
- **Fato (documentação, `git.html:506-517`):** `-h` global = `--help` global → `git help log` → no Git for Windows, a
  página html no navegador (`medicao.md:29`). É a forma que a DEC2 OPC_A quis barrar (`git --help log` está em
  AJUDA_BARRADA, linha 102), e a DEC2 só deixa livre o `-h` **depois** do subcomando (`git log -h`, que imprime o uso).
- **Inferência:** acidente plausível (o agente quer "a ajuda curta do log" e escreve `git -h log`).
- **Não medido por mim:** as duas sondas (`git -h -a` e `decidir` sobre texto com `git -h log`) foram barradas pelo
  guarda (R1, "subcomando indeterminado" por causa de `2>`/aspas no texto). PARE respeitado, sem contorno.
  Medição segura para a sessão principal (L33): `git -h -a` (se `-h` ≡ `help`, lista os comandos; se não, "unknown
  option"; em nenhum caso abre página). Sonda de decisão: `gs.decidir("verificador", "Bash", {"command": "git -h log"},
  str(gs.RAIZ))` → hoje `(False, "")`.

## 3. Mudança mínima proposta (B23)

`tools/guarda_agentes.py:250`, no laço das globais:
```python
            elif _e_help(t) or (t == "-h" and not all(x in HELP_LISTAS for x in tokens[i + 1:])):
                return f"git {t} (abre a ajuda; no Git for Windows, o navegador)"
```
`git -h` sozinho (sinopse) e `git -h -a`/`-g` (listas) seguem livres; com qualquer outro token depois, barra (falha
fechada; `git -h 2>/dev/null` também barra, aceitável). Ajustar o comentário de `:56-58` para citar o `-h` global.

Teste (`tests/test_guarda_git_archive_help.py`):
- AJUDA_BARRADA += `"git -h log"`, `"git -C docs -h log"`, `"git --no-pager -h log"`, `"git -h -a log"`;
- AJUDA_LIVRE += `"git -h -a"`, `"git -h --guides"`.
- **Controle negativo:** antes da correção, rodar `-k "test_ajuda_barrada"` e ver falhar os 4 casos novos × 4 perfis
  (16); depois, passar.
- **Mutantes:** `(t == "-h" and …)` → `False` (morre por `git -h log`); `not all(` → `not any(` (morre por
  `git -h -a log`); `tokens[i + 1:]` → `[]` (morre por `git -h log`).
- L43: reprocessar as 1442; espera-se 0 mudança (nenhum `git -h <cmd>` real é esperado; se houver, explicar).

## 4. Residuais e decisões do responsável

- PENDENTE APROVAÇÃO: registrar o literal da DEC7 (C056) no plano/GOVERNANCA (não está no repositório).
- Residual novo, fora do escopo do P1, para decisão (achado B?): `git archive --add-file=<arquivo>` põe no tar arquivo
  **não rastreado** (documentação `git-archive.html:525-530`), categoria "lê fora do índice" da `OPCOES_PERIGOSAS`, e
  não aparece no guarda (Grep: 0 ocorrências). O `.env` por nome é barrado pelo R2 no texto; glob na forma separada
  (`--add-file .en?`) não foi conferida. Pré-existente (o `archive` já era leitura), mas o P1 passa a sancionar o tar no
  scratchpad. Sob o modelo de acidente: baixo.
- Residual (evasão deliberada, aceito): `-o` escondido em variável com divisão de palavras (`git archive $O HEAD`) ou
  splatting do PowerShell (`@a`) não vira destino no `_git_grava` (o bruto não começa com `-o`).
- Residual: o comportamento medido do `--outp`/`-vo` é do git 2.55.0.windows.5; versão nova do git pode mudar.
- Hash da fiação: muda só `tools/guarda_agentes.py` (a conferir pela sessão principal no N7).
