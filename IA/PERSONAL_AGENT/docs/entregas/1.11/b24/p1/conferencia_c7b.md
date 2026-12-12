# C7b do P1 (plano 1.11-b24): reconferência da DEC3 OPC_B (`blame` fora da `GIT_LEITURA`)

Conferente: `seguranca`, claude-opus-5-5, 2026-12-12. Base `main` = `0243e34`, diff do working tree em `tools/guarda_agentes.py` e `tests/test_guarda_git_archive_add_file.py` (não rastreado). Modelo de ameaça: acidente de subagente (PROCESSO §3), o mesmo da C7.

**Veredito: CONFORME.** A DEC3 OPC_B fecha as três vias medidas na C7 (`--contents`/`--con`, `-S`, `--ignore-revs-file`), falha fechado por construção e tem teste com controle negativo e mutante. A DEC4 (implícito do `diff --no-index`, B26) está registrada nos dados da `varredura_obs2.txt` e não é achado deste passo.

## 1. O diff (fato verificado agora)

- `tools/guarda_agentes.py:51-56`: `"blame"` saiu da `GIT_LEITURA`; o comentário em `:57-59` registra o motivo (C7) e as alternativas (`log -L`, `show`).
- Caminho: `git_nao_liberado` (`:241-298`). O `blame` não tem ramo próprio (`:282-296` trata só `branch`, `config`, `remote`, `reflog`, `hash-object` e `symbolic-ref`) e cai em `:297`, "(fora da lista de liberação)". Toda forma do `blame` fica barrada, qualquer que seja a opção ou a abreviação. É falha fechada: não depende de conhecer `--con`, `-wS` ou opção futura.
- As opções globais antes do subcomando (`-C`, `--no-pager`, `-c` seguro) só avançam o índice (`:247-262`): `-C docs blame` chega em `:297` (teste `:80`).
- `blame` não aparece em outro ponto do guarda (Grep: só `:57`), em `.claude/` nem em `docs/PROCESSO.md`. Nenhum agente o recomenda.
- `annotate` (mesmas opções: o `git-annotate.html` instalado traz `--contents` e `--ignore-revs-file`) nunca esteve na `GIT_LEITURA` e também cai em `:297`. Isso foi inferido pela leitura e não tem teste (o4).

## 2. Testes

- `tests/test_guarda_git_archive_add_file.py:73-82` (`BLAME_BARRADOS`, 8 textos × 4 perfis): o simples, `-L`, as 3 vias medidas com `.en?`, `--con`, `-C docs` e encadeado após `;`. `:124-127` exige R1 e o nome do subcomando no motivo.
- `:85-92` (`BLAME_ALTERNATIVAS_LIVRES`): `log -L`, `show HEAD:`, `log -S`/`-Sfoo`, `diff -S` e `describe --contains` livres. Isso pega uma correção ampla demais (o `-S` ou o `--con` aplicados fora do `blame`).
- `:136-140`: o `--contents .en?` no PowerShell (`verificador`). `:158` trava `"blame" not in GIT_LEITURA`.
- Contagem: 60+48+32+24+3+7+1 = 175, que bate com a `mut_p1b.md:5`.
- Corroboração minha (não substitui o [C]): `pytest -q -p no:cacheprovider tests/test_guarda_git_archive_add_file.py tests/test_guarda_git_archive_help.py` resultou em **472 passed**.
- Controle negativo (`controle_negativo.txt`): 100 falhas em `0243e34` = 60 do `--add-file` + 32 do `blame` + 3 do PowerShell + 1 das listas + 4 do `_opcao_perigosa`. A soma bate.
- Mutante `M_BLAME_DE_VOLTA` (`mut_p1b.md:15`): DETECTADO, com 34 falhas (32 + o PowerShell do `blame` + as listas). São 6 de 6 DETECTADOS, sem INVÁLIDA nem ERRO.
- Sonda pedida na C7 §4 (`sonda_blame.txt:1-4`): as 4 formas davam `(False, '')` nos 4 perfis no guarda antigo, o que confirma a §2 da C7 (antes inferida).
- A L43 (`l43_velho_novo.txt:2-6`, `sonda_blame.txt:6-10`) dá 4 mudanças LIB->BLOQ nas transcrições, todas minhas na C7 (sondas). Isso sustenta o "sem uso real antes da C7" de `:59`.

**Ponto 1 (DEC3 OPC_B e testes): CONFORME.**

## 3. DEC4 / B26 na `varredura_obs2.txt`: registrado

- `varredura_obs2.txt:33-38`: `diff .en? ../vazio.txt` (e a ordem inversa) tem `sentinela_na_saida=1`. `:50-55`: o mesmo acontece em pasta fora de repositório e com `--`. `:43-44`: o `--no-index` explícito, para comparação.
- `sonda_diff.txt:1-5`: o guarda atual deixa LIVRE nos 4 perfis (só o nome literal cai no R2, `:3`).
- `sonda_diff.txt:6-34` traz o uso real do `diff` (313 chamadas, 27 com caminho que parece fora). A regra do B26 não pode barrar o `-C "$R" diff <rev> <rev> -- ...` nem o redirecionamento `> "$S/..."` (`:13-22`).
- O arquivo traz só dados brutos: o cabeçalho (`:2`) tem `--no-index implícito?` com interrogação, e não há conclusão nem menção ao B26. O registro da DEC4 fica no fechamento e no backlog (o5).

## 4. Observações (sem bloqueio)

- (o1, resolvida por inferência) A base da L43 agora é de 1465 chamadas = 765+386+300+14 dos 4 perfis (`sonda_blame.txt:5`). Na C7 eram 1458; com os 14 dos outros tipos (Explore, sondas) dariam os 1472 do plano. O plano provavelmente contou todos os tipos. Convém dizer isso no fechamento.
- (o2, segue aberta) A `l43_velho_novo.txt:8` dá 175 LIB->BLOQ nos testes e lista só os 50 do `mecanico` (25 textos × 2). Pela conta 4×50 = 200, e 175 = 200 - 25. Inferência: um perfil já barrava os 25 textos numa das ferramentas por outra regra. Pôr no arquivo a quebra por perfil e ferramenta.
- (o3) O PowerShell do `blame` só no `verificador`; o R1 não depende do perfil (o `mecanico` PowerShell aparece na L43, `:44-54`). Não é exigência.
- (o4, opcional) Fixar a invariante do `annotate`: acrescentar o `annotate --contents .en? README.md` (4 perfis, R1, motivo com o nome `annotate`) e `"annotate" not in gs.GIT_LEITURA` em `:158`. Controle negativo: nenhum no código atual (o `annotate` já está barrado). Serve de trava contra uma inclusão futura, como mutante `M_ANNOTATE_NA_LISTA`.
- (o5) A aprovação da DEC3 não aparece no repositório: o plano não cita DEC3 nem B26 (Grep vazio em `docs/plans/1.11-b24.md`), e a docstring do teste (`:3-4`) só traz a aprovação da DEC1 e da DEC2. Pela L2, não atribuo a aprovação. A sessão principal deve citar a aprovação do responsável (C062/C063) na docstring ou no fechamento e no `GOVERNANCA_LOG`, e abrir o B26 no backlog.
- (o6) Efeito colateral esperado: o R1 casa a palavra no texto do comando inteiro. Por isso, shell cujo texto cite o subcomando (heredoc, `echo`, `grep -n`) agora é barrado. Esta conferência foi barrada assim ao gravar por heredoc no Bash e foi gravada pelo Write; não reexecutei no shell. É falso positivo que falha fechado, da mesma natureza que já existe para qualquer subcomando fora da lista. Não pede mudança.

## 5. Residuais e decisões do responsável

- r1 a r3 da C7 continuam como estão: glob fora do git, `grep -f` e `--worktree-attributes`.
- B26 (DEC4): `diff` com caminho fora do repositório vira `--no-index` implícito e imprime o arquivo por glob. O risco fica aberto até o B26; a aceitação, no intervalo, é do responsável.
- Sem PENDENTE APROVAÇÃO novo neste passo.
