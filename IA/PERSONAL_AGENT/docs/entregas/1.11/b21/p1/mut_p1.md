# Controle de mutação `mut_p1`

Alvo `tools/guarda_agentes.py`; testes `tests/test_guarda_git_ambiente.py`; cópia `git archive HEAD` + `tools/guarda_agentes.py`, `tests/test_guarda_git_ambiente.py`.

Coletados (selecionados, deselecionados): projeto (986, 0), cópia (986, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 986 passed, 13 warnings in 2.80s | OK |
| M_SEM_GIT_EXTERNAL_DIFF |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 945 passed, 13 warnings in 3.56s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_PAGER |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 945 passed, 13 warnings in 3.21s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_SSH |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 945 passed, 13 warnings in 3.32s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_SSH_COMMAND |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 945 passed, 13 warnings in 3.39s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_PROXY_COMMAND |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 945 passed, 13 warnings in 3.47s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_ASKPASS |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 945 passed, 13 warnings in 3.23s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_EDITOR |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 945 passed, 13 warnings in 3.51s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_SEQUENCE_EDITOR |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 945 passed, 13 warnings in 3.07s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_EXEC_PATH |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 945 passed, 13 warnings in 3.31s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_TEMPLATE_DIR |     r"\|TEMPLATE_DIR\|DIR\|WORK_TREE\|TRACE\w*)\|SSH_ASKPASS)\b" ->  … | 1 substituição | 41 failed, 945 passed, 13 warnings in 3.48s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_DIR |     r"\|TEMPLATE_DIR\|DIR\|WORK_TREE\|TRACE\w*)\|SSH_ASKPASS)\b" ->  … | 1 substituição | 41 failed, 945 passed, 13 warnings in 3.61s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_WORK_TREE |     r"\|TEMPLATE_DIR\|DIR\|WORK_TREE\|TRACE\w*)\|SSH_ASKPASS)\b" ->  … | 1 substituição | 41 failed, 945 passed, 13 warnings in 3.85s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_TRACE |     r"\|TEMPLATE_DIR\|DIR\|WORK_TREE\|TRACE\w*)\|SSH_ASKPASS)\b" ->  … | 1 substituição | 241 failed, 745 passed, 13 warnings in 3.98s \| caíram: tests/test_gu… | DETECTADA |
| M_SEM_SSH_ASKPASS |     r"\|TEMPLATE_DIR\|DIR\|WORK_TREE\|TRACE\w*)\|SSH_ASKPASS)\b" ->  … | 1 substituição | 41 failed, 945 passed, 13 warnings in 4.14s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_PAGER_NO_RAMO_ENV |     r"\|\benv:\\?(?:PAGER\|EDITOR\|VISUAL)\b\|\b(?:PAGER\|EDITOR\|VIS… | 1 substituição | 8 failed, 978 passed, 13 warnings in 4.01s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_PAGER_NA_ATRIBUICAO |     r"\|\benv:\\?(?:PAGER\|EDITOR\|VISUAL)\b\|\b(?:PAGER\|EDITOR\|VIS… | 1 substituição | 21 failed, 965 passed, 13 warnings in 3.31s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_EDITOR_NO_RAMO_ENV |     r"\|\benv:\\?(?:PAGER\|EDITOR\|VISUAL)\b\|\b(?:PAGER\|EDITOR\|VIS… | 1 substituição | 8 failed, 978 passed, 13 warnings in 3.34s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_EDITOR_NA_ATRIBUICAO |     r"\|\benv:\\?(?:PAGER\|EDITOR\|VISUAL)\b\|\b(?:PAGER\|EDITOR\|VIS… | 1 substituição | 21 failed, 965 passed, 13 warnings in 3.36s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_VISUAL_NO_RAMO_ENV |     r"\|\benv:\\?(?:PAGER\|EDITOR\|VISUAL)\b\|\b(?:PAGER\|EDITOR\|VIS… | 1 substituição | 8 failed, 978 passed, 13 warnings in 4.04s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_VISUAL_NA_ATRIBUICAO |     r"\|\benv:\\?(?:PAGER\|EDITOR\|VISUAL)\b\|\b(?:PAGER\|EDITOR\|VIS… | 1 substituição | 21 failed, 965 passed, 13 warnings in 3.46s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_RAMO_POWERSHELL |     r"\|\benv:\\?(?:PAGER\|EDITOR\|VISUAL)\b\|\b(?:PAGER\|EDITOR\|VIS… | 1 substituição | 24 failed, 962 passed, 13 warnings in 3.34s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_IGNORECASE |     r"\|\benv:\\?(?:PAGER\|EDITOR\|VISUAL)\b\|\b(?:PAGER\|EDITOR\|VIS… | 1 substituição | 112 failed, 874 passed, 13 warnings in 3.75s \| caíram: tests/test_gu… | DETECTADA |
| M_SEM_REMOTE | "--output", "--remote", "--exec") -> "--output", "--exec") | 1 substituição | 17 failed, 969 passed, 13 warnings in 3.40s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_EXEC | "--output", "--remote", "--exec") -> "--output", "--remote") | 1 substituição | 1 failed, 985 passed, 13 warnings in 3.25s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_OPCOES_REDIRECIONAM | OPCOES_GLOBAIS_REDIRECIONAM = ("--git-dir", "--work-tree") -> OPCOES_… | 1 substituição | 25 failed, 961 passed, 13 warnings in 3.28s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_DIR_OPCAO | OPCOES_GLOBAIS_REDIRECIONAM = ("--git-dir", "--work-tree") -> OPCOES_… | 1 substituição | 13 failed, 973 passed, 13 warnings in 3.43s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_CHAMADA |         m = RE_AMBIENTE_PROGRAMA_GIT.search(limpo) ->         m = None | 1 substituição | 868 failed, 118 passed, 13 warnings in 6.16s \| caíram: tests/test_gu… | DETECTADA |
| M_SO_GIT_NA_MESMA_LINHA |         m = RE_AMBIENTE_PROGRAMA_GIT.search(limpo) ->         m = nex… | 1 substituição | 604 failed, 382 passed, 13 warnings in 5.45s \| caíram: tests/test_gu… | DETECTADA |

Mutações: DETECTADAS 28, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
