# Controle de mutação `mut_p1b`

Alvo `tools/guarda_agentes.py`; testes `tests/test_guarda_git_ambiente.py`; cópia `git archive HEAD` + `tools/guarda_agentes.py`, `tests/test_guarda_git_ambiente.py`.

Coletados (selecionados, deselecionados): projeto (990, 0), cópia (990, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 990 passed, 13 warnings in 3.20s | OK |
| M_SEM_GIT_EXTERNAL_DIFF |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 949 passed, 13 warnings in 3.89s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_PAGER |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 949 passed, 13 warnings in 3.79s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_SSH |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 949 passed, 13 warnings in 3.80s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_SSH_COMMAND |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 949 passed, 13 warnings in 3.48s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_PROXY_COMMAND |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 949 passed, 13 warnings in 3.90s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_ASKPASS |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 949 passed, 13 warnings in 4.86s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_EDITOR |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 949 passed, 13 warnings in 3.40s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_SEQUENCE_EDITOR |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 949 passed, 13 warnings in 3.52s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_EXEC_PATH |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 949 passed, 13 warnings in 3.44s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_TEMPLATE_DIR |     r"\|TEMPLATE_DIR\|DIR\|WORK_TREE\|TRACE\w*)\|SSH_ASKPASS)\b" ->  … | 1 substituição | 41 failed, 949 passed, 13 warnings in 3.56s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_DIR |     r"\|TEMPLATE_DIR\|DIR\|WORK_TREE\|TRACE\w*)\|SSH_ASKPASS)\b" ->  … | 1 substituição | 41 failed, 949 passed, 13 warnings in 3.72s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_WORK_TREE |     r"\|TEMPLATE_DIR\|DIR\|WORK_TREE\|TRACE\w*)\|SSH_ASKPASS)\b" ->  … | 1 substituição | 41 failed, 949 passed, 13 warnings in 3.45s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_TRACE |     r"\|TEMPLATE_DIR\|DIR\|WORK_TREE\|TRACE\w*)\|SSH_ASKPASS)\b" ->  … | 1 substituição | 241 failed, 749 passed, 13 warnings in 4.04s \| caíram: tests/test_gu… | DETECTADA |
| M_SEM_SSH_ASKPASS |     r"\|TEMPLATE_DIR\|DIR\|WORK_TREE\|TRACE\w*)\|SSH_ASKPASS)\b" ->  … | 1 substituição | 41 failed, 949 passed, 13 warnings in 3.61s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_PAGER_NO_RAMO_ENV |     r"\|\benv:\\?(?:PAGER\|EDITOR\|VISUAL)\b\|\b(?:PAGER\|EDITOR\|VIS… | 1 substituição | 8 failed, 982 passed, 13 warnings in 3.24s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_PAGER_NA_ATRIBUICAO |     r"\|\benv:\\?(?:PAGER\|EDITOR\|VISUAL)\b\|\b(?:PAGER\|EDITOR\|VIS… | 1 substituição | 21 failed, 969 passed, 13 warnings in 3.35s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_EDITOR_NO_RAMO_ENV |     r"\|\benv:\\?(?:PAGER\|EDITOR\|VISUAL)\b\|\b(?:PAGER\|EDITOR\|VIS… | 1 substituição | 8 failed, 982 passed, 13 warnings in 3.32s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_EDITOR_NA_ATRIBUICAO |     r"\|\benv:\\?(?:PAGER\|EDITOR\|VISUAL)\b\|\b(?:PAGER\|EDITOR\|VIS… | 1 substituição | 21 failed, 969 passed, 13 warnings in 3.92s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_VISUAL_NO_RAMO_ENV |     r"\|\benv:\\?(?:PAGER\|EDITOR\|VISUAL)\b\|\b(?:PAGER\|EDITOR\|VIS… | 1 substituição | 8 failed, 982 passed, 13 warnings in 3.43s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_VISUAL_NA_ATRIBUICAO |     r"\|\benv:\\?(?:PAGER\|EDITOR\|VISUAL)\b\|\b(?:PAGER\|EDITOR\|VIS… | 1 substituição | 21 failed, 969 passed, 13 warnings in 3.39s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_RAMO_POWERSHELL |     r"\|\benv:\\?(?:PAGER\|EDITOR\|VISUAL)\b\|\b(?:PAGER\|EDITOR\|VIS… | 1 substituição | 24 failed, 966 passed, 13 warnings in 3.63s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_IGNORECASE |     r"\|\benv:\\?(?:PAGER\|EDITOR\|VISUAL)\b\|\b(?:PAGER\|EDITOR\|VIS… | 1 substituição | 112 failed, 878 passed, 13 warnings in 3.99s \| caíram: tests/test_gu… | DETECTADA |
| M_SEM_REMOTE | "--output", "--remote", "--exec") -> "--output", "--exec") | 1 substituição | 17 failed, 973 passed, 13 warnings in 4.21s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_EXEC | "--output", "--remote", "--exec") -> "--output", "--remote") | 1 substituição | 5 failed, 985 passed, 13 warnings in 3.35s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_OPCOES_REDIRECIONAM | OPCOES_GLOBAIS_REDIRECIONAM = ("--git-dir", "--work-tree") -> OPCOES_… | 1 substituição | 25 failed, 965 passed, 13 warnings in 3.63s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_GIT_DIR_OPCAO | OPCOES_GLOBAIS_REDIRECIONAM = ("--git-dir", "--work-tree") -> OPCOES_… | 1 substituição | 13 failed, 977 passed, 13 warnings in 3.41s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_CHAMADA |         m = RE_AMBIENTE_PROGRAMA_GIT.search(limpo) ->         m = None | 1 substituição | 868 failed, 122 passed, 13 warnings in 6.55s \| caíram: tests/test_gu… | DETECTADA |
| M_SO_GIT_NA_MESMA_LINHA |         m = RE_AMBIENTE_PROGRAMA_GIT.search(limpo) ->         m = nex… | 1 substituição | 604 failed, 386 passed, 13 warnings in 5.59s \| caíram: tests/test_gu… | DETECTADA |

Mutações: DETECTADAS 28, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
