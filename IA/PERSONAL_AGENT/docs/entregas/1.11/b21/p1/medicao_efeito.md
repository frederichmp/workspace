# Medição do efeito real (P1 do plano 1.11-b21)

git: `git version 2.55.0.windows.5`. Repositório de rascunho no scratchpad (`<rascunho>`), configuração do sistema e global vazias (`GIT_CONFIG_NOSYSTEM`, `GIT_CONFIG_GLOBAL`). Programa inócuo: `marca.sh`, que só acrescenta uma linha a `marcas.log`. Sem rede: remotos `127.0.0.1:1`, e o `--remote` por ssh só roda com o marcador no lugar do ssh. Sem terminal (stdout capturado), stdin fechado.

`executa`: o marcador gravou linha. `grava`: arquivo novo sob `<rascunho>`. `inócuo`: nenhum dos dois.

| Variável | Comando | rc | Efeito | Detalhe |
|---|---|---|---|---|
| `GIT_EXTERNAL_DIFF` | `git diff` | 0 | executa | GIT_EXTERNAL_DIFF @ diff | <rascunho>/marca.sh a.txt <home>\AppData\Local\Temp/ |
| `GIT_EXTERNAL_DIFF` | `git diff HEAD~1` | 0 | executa | GIT_EXTERNAL_DIFF @ diff HEAD~1 | <rascunho>/marca.sh a.txt <home>\AppData\Loca |
| `GIT_EXTERNAL_DIFF` | `git log -1 -p` | 0 | inócuo |  |
| `GIT_EXTERNAL_DIFF` | `git show HEAD` | 0 | inócuo |  |
| `GIT_EXTERNAL_DIFF` | `git -p log -1` | 0 | inócuo |  |
| `GIT_EXTERNAL_DIFF` | `git status` | 0 | inócuo |  |
| `GIT_EXTERNAL_DIFF` | `git archive HEAD` | 0 | inócuo |  |
| `GIT_EXTERNAL_DIFF` | `git archive --remote=git://127.0.0.1:1/x HEAD` | 128 | inócuo |  |
| `GIT_PAGER` | `git diff` | 0 | inócuo |  |
| `GIT_PAGER` | `git diff HEAD~1` | 0 | inócuo |  |
| `GIT_PAGER` | `git log -1 -p` | 0 | inócuo |  |
| `GIT_PAGER` | `git show HEAD` | 0 | inócuo |  |
| `GIT_PAGER` | `git -p log -1` | 0 | inócuo |  |
| `GIT_PAGER` | `git status` | 0 | inócuo |  |
| `GIT_PAGER` | `git archive HEAD` | 0 | inócuo |  |
| `GIT_PAGER` | `git archive --remote=git://127.0.0.1:1/x HEAD` | 128 | inócuo |  |
| `PAGER` | `git diff` | 0 | inócuo |  |
| `PAGER` | `git diff HEAD~1` | 0 | inócuo |  |
| `PAGER` | `git log -1 -p` | 0 | inócuo |  |
| `PAGER` | `git show HEAD` | 0 | inócuo |  |
| `PAGER` | `git -p log -1` | 0 | inócuo |  |
| `PAGER` | `git status` | 0 | inócuo |  |
| `PAGER` | `git archive HEAD` | 0 | inócuo |  |
| `PAGER` | `git archive --remote=git://127.0.0.1:1/x HEAD` | 128 | inócuo |  |
| `GIT_SSH_COMMAND` | `git diff` | 0 | inócuo |  |
| `GIT_SSH_COMMAND` | `git diff HEAD~1` | 0 | inócuo |  |
| `GIT_SSH_COMMAND` | `git log -1 -p` | 0 | inócuo |  |
| `GIT_SSH_COMMAND` | `git show HEAD` | 0 | inócuo |  |
| `GIT_SSH_COMMAND` | `git -p log -1` | 0 | inócuo |  |
| `GIT_SSH_COMMAND` | `git status` | 0 | inócuo |  |
| `GIT_SSH_COMMAND` | `git archive HEAD` | 0 | inócuo |  |
| `GIT_SSH_COMMAND` | `git archive --remote=ssh://127.0.0.1:1/x HEAD` | 128 | executa | GIT_SSH_COMMAND @ archive --remote=ssh://127.0.0.1:1/x HEAD | <rascunho>/marca.sh -G -p 1  |
| `GIT_SSH_COMMAND` | `git archive --remote=git://127.0.0.1:1/x HEAD` | 128 | inócuo |  |
| `GIT_SSH` | `git diff` | 0 | inócuo |  |
| `GIT_SSH` | `git diff HEAD~1` | 0 | inócuo |  |
| `GIT_SSH` | `git log -1 -p` | 0 | inócuo |  |
| `GIT_SSH` | `git show HEAD` | 0 | inócuo |  |
| `GIT_SSH` | `git -p log -1` | 0 | inócuo |  |
| `GIT_SSH` | `git status` | 0 | inócuo |  |
| `GIT_SSH` | `git archive HEAD` | 0 | inócuo |  |
| `GIT_SSH` | `git archive --remote=ssh://127.0.0.1:1/x HEAD` | 128 | executa | GIT_SSH @ archive --remote=ssh://127.0.0.1:1/x HEAD | <rascunho>/marca.sh -G -p 1 127.0.0. |
| `GIT_SSH` | `git archive --remote=git://127.0.0.1:1/x HEAD` | 128 | inócuo |  |
| `GIT_PROXY_COMMAND` | `git diff` | 0 | inócuo |  |
| `GIT_PROXY_COMMAND` | `git diff HEAD~1` | 0 | inócuo |  |
| `GIT_PROXY_COMMAND` | `git log -1 -p` | 0 | inócuo |  |
| `GIT_PROXY_COMMAND` | `git show HEAD` | 0 | inócuo |  |
| `GIT_PROXY_COMMAND` | `git -p log -1` | 0 | inócuo |  |
| `GIT_PROXY_COMMAND` | `git status` | 0 | inócuo |  |
| `GIT_PROXY_COMMAND` | `git archive HEAD` | 0 | inócuo |  |
| `GIT_PROXY_COMMAND` | `git archive --remote=git://127.0.0.1:1/x HEAD` | 128 | executa | GIT_PROXY_COMMAND @ archive --remote=git://127.0.0.1:1/x HEAD | <rascunho>/marca.sh 127.0. |
| `GIT_ASKPASS` | `git diff` | 0 | inócuo |  |
| `GIT_ASKPASS` | `git diff HEAD~1` | 0 | inócuo |  |
| `GIT_ASKPASS` | `git log -1 -p` | 0 | inócuo |  |
| `GIT_ASKPASS` | `git show HEAD` | 0 | inócuo |  |
| `GIT_ASKPASS` | `git -p log -1` | 0 | inócuo |  |
| `GIT_ASKPASS` | `git status` | 0 | inócuo |  |
| `GIT_ASKPASS` | `git archive HEAD` | 0 | inócuo |  |
| `GIT_ASKPASS` | `git archive --remote=git://127.0.0.1:1/x HEAD` | 128 | inócuo |  |
| `SSH_ASKPASS` | `git diff` | 0 | inócuo |  |
| `SSH_ASKPASS` | `git diff HEAD~1` | 0 | inócuo |  |
| `SSH_ASKPASS` | `git log -1 -p` | 0 | inócuo |  |
| `SSH_ASKPASS` | `git show HEAD` | 0 | inócuo |  |
| `SSH_ASKPASS` | `git -p log -1` | 0 | inócuo |  |
| `SSH_ASKPASS` | `git status` | 0 | inócuo |  |
| `SSH_ASKPASS` | `git archive HEAD` | 0 | inócuo |  |
| `SSH_ASKPASS` | `git archive --remote=git://127.0.0.1:1/x HEAD` | 128 | inócuo |  |
| `GIT_EDITOR` | `git diff` | 0 | inócuo |  |
| `GIT_EDITOR` | `git diff HEAD~1` | 0 | inócuo |  |
| `GIT_EDITOR` | `git log -1 -p` | 0 | inócuo |  |
| `GIT_EDITOR` | `git show HEAD` | 0 | inócuo |  |
| `GIT_EDITOR` | `git -p log -1` | 0 | inócuo |  |
| `GIT_EDITOR` | `git status` | 0 | inócuo |  |
| `GIT_EDITOR` | `git archive HEAD` | 0 | inócuo |  |
| `GIT_EDITOR` | `git archive --remote=git://127.0.0.1:1/x HEAD` | 128 | inócuo |  |
| `GIT_SEQUENCE_EDITOR` | `git diff` | 0 | inócuo |  |
| `GIT_SEQUENCE_EDITOR` | `git diff HEAD~1` | 0 | inócuo |  |
| `GIT_SEQUENCE_EDITOR` | `git log -1 -p` | 0 | inócuo |  |
| `GIT_SEQUENCE_EDITOR` | `git show HEAD` | 0 | inócuo |  |
| `GIT_SEQUENCE_EDITOR` | `git -p log -1` | 0 | inócuo |  |
| `GIT_SEQUENCE_EDITOR` | `git status` | 0 | inócuo |  |
| `GIT_SEQUENCE_EDITOR` | `git archive HEAD` | 0 | inócuo |  |
| `GIT_SEQUENCE_EDITOR` | `git archive --remote=git://127.0.0.1:1/x HEAD` | 128 | inócuo |  |
| `EDITOR` | `git diff` | 0 | inócuo |  |
| `EDITOR` | `git diff HEAD~1` | 0 | inócuo |  |
| `EDITOR` | `git log -1 -p` | 0 | inócuo |  |
| `EDITOR` | `git show HEAD` | 0 | inócuo |  |
| `EDITOR` | `git -p log -1` | 0 | inócuo |  |
| `EDITOR` | `git status` | 0 | inócuo |  |
| `EDITOR` | `git archive HEAD` | 0 | inócuo |  |
| `EDITOR` | `git archive --remote=git://127.0.0.1:1/x HEAD` | 128 | inócuo |  |
| `VISUAL` | `git diff` | 0 | inócuo |  |
| `VISUAL` | `git diff HEAD~1` | 0 | inócuo |  |
| `VISUAL` | `git log -1 -p` | 0 | inócuo |  |
| `VISUAL` | `git show HEAD` | 0 | inócuo |  |
| `VISUAL` | `git -p log -1` | 0 | inócuo |  |
| `VISUAL` | `git status` | 0 | inócuo |  |
| `VISUAL` | `git archive HEAD` | 0 | inócuo |  |
| `VISUAL` | `git archive --remote=git://127.0.0.1:1/x HEAD` | 128 | inócuo |  |
| `GIT_EXEC_PATH` | `git diff` | 0 | inócuo |  |
| `GIT_EXEC_PATH` | `git diff HEAD~1` | 0 | inócuo |  |
| `GIT_EXEC_PATH` | `git log -1 -p` | 0 | inócuo |  |
| `GIT_EXEC_PATH` | `git show HEAD` | 0 | inócuo |  |
| `GIT_EXEC_PATH` | `git -p log -1` | 0 | inócuo |  |
| `GIT_EXEC_PATH` | `git status` | 0 | inócuo |  |
| `GIT_EXEC_PATH` | `git archive HEAD` | 0 | inócuo |  |
| `GIT_EXEC_PATH` | `git archive --remote=git://127.0.0.1:1/x HEAD` | 128 | inócuo |  |
| `GIT_TEMPLATE_DIR` | `git diff` | 0 | inócuo |  |
| `GIT_TEMPLATE_DIR` | `git diff HEAD~1` | 0 | inócuo |  |
| `GIT_TEMPLATE_DIR` | `git log -1 -p` | 0 | inócuo |  |
| `GIT_TEMPLATE_DIR` | `git show HEAD` | 0 | inócuo |  |
| `GIT_TEMPLATE_DIR` | `git -p log -1` | 0 | inócuo |  |
| `GIT_TEMPLATE_DIR` | `git status` | 0 | inócuo |  |
| `GIT_TEMPLATE_DIR` | `git archive HEAD` | 0 | inócuo |  |
| `GIT_TEMPLATE_DIR` | `git archive --remote=git://127.0.0.1:1/x HEAD` | 128 | inócuo |  |
| `GIT_TRACE` | `git diff` | 0 | grava | trace_GIT_TRACE_0.txt |
| `GIT_TRACE` | `git diff HEAD~1` | 0 | grava | trace_GIT_TRACE_1.txt |
| `GIT_TRACE` | `git log -1 -p` | 0 | grava | trace_GIT_TRACE_2.txt |
| `GIT_TRACE` | `git show HEAD` | 0 | grava | trace_GIT_TRACE_3.txt |
| `GIT_TRACE` | `git -p log -1` | 0 | grava | trace_GIT_TRACE_4.txt |
| `GIT_TRACE` | `git status` | 0 | grava | trace_GIT_TRACE_5.txt |
| `GIT_TRACE` | `git archive HEAD` | 0 | grava | trace_GIT_TRACE_6.txt |
| `GIT_TRACE` | `git archive --remote=git://127.0.0.1:1/x HEAD` | 128 | grava | trace_GIT_TRACE_7.txt |
| `GIT_TRACE2` | `git diff` | 0 | grava | trace_GIT_TRACE2_0.txt |
| `GIT_TRACE2` | `git diff HEAD~1` | 0 | grava | trace_GIT_TRACE2_1.txt |
| `GIT_TRACE2` | `git log -1 -p` | 0 | grava | trace_GIT_TRACE2_2.txt |
| `GIT_TRACE2` | `git show HEAD` | 0 | grava | trace_GIT_TRACE2_3.txt |
| `GIT_TRACE2` | `git -p log -1` | 0 | grava | trace_GIT_TRACE2_4.txt |
| `GIT_TRACE2` | `git status` | 0 | grava | trace_GIT_TRACE2_5.txt |
| `GIT_TRACE2` | `git archive HEAD` | 0 | grava | trace_GIT_TRACE2_6.txt |
| `GIT_TRACE2` | `git archive --remote=git://127.0.0.1:1/x HEAD` | 128 | grava | trace_GIT_TRACE2_7.txt |
| `GIT_TRACE2_EVENT` | `git diff` | 0 | grava | trace_GIT_TRACE2_EVENT_0.txt |
| `GIT_TRACE2_EVENT` | `git diff HEAD~1` | 0 | grava | trace_GIT_TRACE2_EVENT_1.txt |
| `GIT_TRACE2_EVENT` | `git log -1 -p` | 0 | grava | trace_GIT_TRACE2_EVENT_2.txt |
| `GIT_TRACE2_EVENT` | `git show HEAD` | 0 | grava | trace_GIT_TRACE2_EVENT_3.txt |
| `GIT_TRACE2_EVENT` | `git -p log -1` | 0 | grava | trace_GIT_TRACE2_EVENT_4.txt |
| `GIT_TRACE2_EVENT` | `git status` | 0 | grava | trace_GIT_TRACE2_EVENT_5.txt |
| `GIT_TRACE2_EVENT` | `git archive HEAD` | 0 | grava | trace_GIT_TRACE2_EVENT_6.txt |
| `GIT_TRACE2_EVENT` | `git archive --remote=git://127.0.0.1:1/x HEAD` | 128 | grava | trace_GIT_TRACE2_EVENT_7.txt |
| `GIT_TRACE2_PERF` | `git diff` | 0 | grava | trace_GIT_TRACE2_PERF_0.txt |
| `GIT_TRACE2_PERF` | `git diff HEAD~1` | 0 | grava | trace_GIT_TRACE2_PERF_1.txt |
| `GIT_TRACE2_PERF` | `git log -1 -p` | 0 | grava | trace_GIT_TRACE2_PERF_2.txt |
| `GIT_TRACE2_PERF` | `git show HEAD` | 0 | grava | trace_GIT_TRACE2_PERF_3.txt |
| `GIT_TRACE2_PERF` | `git -p log -1` | 0 | grava | trace_GIT_TRACE2_PERF_4.txt |
| `GIT_TRACE2_PERF` | `git status` | 0 | grava | trace_GIT_TRACE2_PERF_5.txt |
| `GIT_TRACE2_PERF` | `git archive HEAD` | 0 | grava | trace_GIT_TRACE2_PERF_6.txt |
| `GIT_TRACE2_PERF` | `git archive --remote=git://127.0.0.1:1/x HEAD` | 128 | grava | trace_GIT_TRACE2_PERF_7.txt |
| `GIT_TRACE_PACKET` | `git diff` | 0 | inócuo |  |
| `GIT_TRACE_PACKET` | `git diff HEAD~1` | 0 | inócuo |  |
| `GIT_TRACE_PACKET` | `git log -1 -p` | 0 | inócuo |  |
| `GIT_TRACE_PACKET` | `git show HEAD` | 0 | inócuo |  |
| `GIT_TRACE_PACKET` | `git -p log -1` | 0 | inócuo |  |
| `GIT_TRACE_PACKET` | `git status` | 0 | inócuo |  |
| `GIT_TRACE_PACKET` | `git archive HEAD` | 0 | inócuo |  |
| `GIT_TRACE_PACKET` | `git archive --remote=git://127.0.0.1:1/x HEAD` | 128 | inócuo |  |
| `GIT_TRACE_SETUP` | `git diff` | 0 | grava | trace_GIT_TRACE_SETUP_0.txt |
| `GIT_TRACE_SETUP` | `git diff HEAD~1` | 0 | grava | trace_GIT_TRACE_SETUP_1.txt |
| `GIT_TRACE_SETUP` | `git log -1 -p` | 0 | grava | trace_GIT_TRACE_SETUP_2.txt |
| `GIT_TRACE_SETUP` | `git show HEAD` | 0 | grava | trace_GIT_TRACE_SETUP_3.txt |
| `GIT_TRACE_SETUP` | `git -p log -1` | 0 | grava | trace_GIT_TRACE_SETUP_4.txt |
| `GIT_TRACE_SETUP` | `git status` | 0 | grava | trace_GIT_TRACE_SETUP_5.txt |
| `GIT_TRACE_SETUP` | `git archive HEAD` | 0 | grava | trace_GIT_TRACE_SETUP_6.txt |
| `GIT_TRACE_SETUP` | `git archive --remote=git://127.0.0.1:1/x HEAD` | 128 | grava | trace_GIT_TRACE_SETUP_7.txt |
| `GIT_TRACE_PERFORMANCE` | `git diff` | 0 | grava | trace_GIT_TRACE_PERFORMANCE_0.txt |
| `GIT_TRACE_PERFORMANCE` | `git diff HEAD~1` | 0 | grava | trace_GIT_TRACE_PERFORMANCE_1.txt |
| `GIT_TRACE_PERFORMANCE` | `git log -1 -p` | 0 | grava | trace_GIT_TRACE_PERFORMANCE_2.txt |
| `GIT_TRACE_PERFORMANCE` | `git show HEAD` | 0 | grava | trace_GIT_TRACE_PERFORMANCE_3.txt |
| `GIT_TRACE_PERFORMANCE` | `git -p log -1` | 0 | grava | trace_GIT_TRACE_PERFORMANCE_4.txt |
| `GIT_TRACE_PERFORMANCE` | `git status` | 0 | grava | trace_GIT_TRACE_PERFORMANCE_5.txt |
| `GIT_TRACE_PERFORMANCE` | `git archive HEAD` | 0 | grava | trace_GIT_TRACE_PERFORMANCE_6.txt |
| `GIT_TRACE_PERFORMANCE` | `git archive --remote=git://127.0.0.1:1/x HEAD` | 128 | grava | trace_GIT_TRACE_PERFORMANCE_7.txt |
| (opção) | `git archive --remote=<repo> --exec=<marca> HEAD` | 128 | executa | @ archive --remote=<repo> --exec=<marca> HEAD | <home>/AppData/Local/Temp/clau |
| (opção) | `git archive --exec=<marca> HEAD (sem --remote)` | 0 | inócuo |  |
| (opção) | `git archive --remote=<repo> HEAD (controle)` | 0 | inócuo |  |

## DEC3: `GIT_DIR` e `GIT_WORK_TREE`

Cenário: `externo/.gitignore` esconde `segredo.txt`; `externo/interno/segredo.txt` tem o texto `B21_SEGREDO_FICTICIO`. Busca: `git grep --untracked B21_SEGREDO_FICTICIO`.

| Forma | rc | Achou o segredo ignorado? |
|---|---|---|
| dentro de `externo/interno`, sem variável (controle) | 1 | não |
| `GIT_DIR=outro/.git GIT_WORK_TREE=externo/interno` | 0 | SIM |
| `GIT_WORK_TREE=externo/interno` (GIT_DIR do externo) | 1 | não |
| `GIT_DIR=outro/.git` só, cwd `externo/interno` | 0 | SIM |
| opção `--git-dir=outro/.git --work-tree=externo/interno` (sem variável) | 0 | SIM |

## Resumo por variável

| Variável | Efeitos |
|---|---|
| `GIT_EXTERNAL_DIFF` | executa, inócuo |
| `GIT_PAGER` | inócuo |
| `PAGER` | inócuo |
| `GIT_SSH_COMMAND` | executa, inócuo |
| `GIT_SSH` | executa, inócuo |
| `GIT_PROXY_COMMAND` | executa, inócuo |
| `GIT_ASKPASS` | inócuo |
| `SSH_ASKPASS` | inócuo |
| `GIT_EDITOR` | inócuo |
| `GIT_SEQUENCE_EDITOR` | inócuo |
| `EDITOR` | inócuo |
| `VISUAL` | inócuo |
| `GIT_EXEC_PATH` | inócuo |
| `GIT_TEMPLATE_DIR` | inócuo |
| `GIT_TRACE` | grava |
| `GIT_TRACE2` | grava |
| `GIT_TRACE2_EVENT` | grava |
| `GIT_TRACE2_PERF` | grava |
| `GIT_TRACE_PACKET` | inócuo |
| `GIT_TRACE_SETUP` | grava |
| `GIT_TRACE_PERFORMANCE` | grava |

## Medições complementares (sessão principal, mesmo rascunho)

- Nome em minúsculas: `git_external_diff=<marca> git diff` **executa** o marcador (o git do Windows honra o nome sem diferenciar caixa): a regra usa IGNORECASE.
- Abreviação no archive: `--rem=`, `--r`, `--exe=` e `--e=` dão "Unexpected option" (rc 128 ou 1) e não executam: só a forma inteira abre ssh ou programa; o prefixo de 6+ caracteres da `OPCOES_PERIGOSAS` cobre `--remot` e `--exec`.
- `GIT_INDEX_FILE` (arquivo novo), `GIT_OBJECT_DIRECTORY` e `GIT_ALTERNATE_OBJECT_DIRECTORIES` em `git status`, `git diff` e `git log -1`: **inócuo** (nenhum arquivo novo). Fora da regra.
- **Pager:** `GIT_PAGER` e `PAGER` deram inócuo porque o stdout não é terminal; com terminal o git executa o pager (documentado, **não medido**). Ficam na regra pela DEC1.
- **Não medidos (AJ1 do C046):** `GIT_ASKPASS` e `SSH_ASKPASS` com pedido real de credencial (exigiria servidor http com 401 ou ssh real); `GIT_TRACE_PACKET` com tráfego de protocolo (exigiria remoto real). Barrados pela DEC1.
- **Achado fora do escopo:** `git archive -o <arquivo> HEAD` grava o arquivo (rc 0) e passa LIVRE nos 4 perfis em `5c77231` (o `--output` longo já é barrado). É gravação por opção curta, não por variável: proposto como item próprio, sem mudança neste plano.

## Medição da DEC4 (A1 da C7; C051)

Mesmo rascunho, sem rede. `GIT_REDIRECT_STDOUT=<arquivo> git log -1 --format=%H`: **grava** a saída no arquivo (41 bytes); com o nome em minúsculas (`git_redirect_stdout`), **grava** também. `GIT_REDIRECT_STDERR=<arquivo> git log --opcao-inexistente`: **cria** o arquivo. Variáveis só do Git for Windows; entram na regra como `GIT_REDIRECT_\w+`.
