# Controle de mutação `mut_p1c`

Alvo `tools/guarda_agentes.py`; testes `tests/test_guarda_git_ambiente.py`; cópia `git archive HEAD` + `tools/guarda_agentes.py`, `tests/test_guarda_git_ambiente.py`.

Coletados (selecionados, deselecionados): projeto (1110, 0), cópia (1110, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 1110 passed, 13 warnings in 12.21s | OK |
| M_SEM_GIT_EXTERNAL_DIFF |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 1069 passed, 13 warnings in 11.62s \| caíram: tests/test_g… | DETECTADA |
| M_SEM_GIT_PAGER |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 1069 passed, 13 warnings in 9.87s \| caíram: tests/test_gu… | DETECTADA |
| M_SEM_GIT_SSH |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 1069 passed, 13 warnings in 9.93s \| caíram: tests/test_gu… | DETECTADA |
| M_SEM_GIT_SSH_COMMAND |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 1069 passed, 13 warnings in 11.22s \| caíram: tests/test_g… | DETECTADA |
| M_SEM_GIT_PROXY_COMMAND |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 1069 passed, 13 warnings in 11.75s \| caíram: tests/test_g… | DETECTADA |
| M_SEM_GIT_ASKPASS |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 1069 passed, 13 warnings in 10.60s \| caíram: tests/test_g… | DETECTADA |
| M_SEM_GIT_EDITOR |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 1069 passed, 13 warnings in 14.56s \| caíram: tests/test_g… | DETECTADA |
| M_SEM_GIT_SEQUENCE_EDITOR |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 1069 passed, 13 warnings in 10.66s \| caíram: tests/test_g… | DETECTADA |
| M_SEM_GIT_EXEC_PATH |     r"\b(?:GIT_(?:EXTERNAL_DIFF\|PAGER\|SSH\|SSH_COMMAND\|PROXY_COMMA… | 1 substituição | 41 failed, 1069 passed, 13 warnings in 10.26s \| caíram: tests/test_g… | DETECTADA |
| M_SEM_GIT_TEMPLATE_DIR |     r"\|TEMPLATE_DIR\|DIR\|WORK_TREE\|TRACE\w*\|REDIRECT_\w+)\|SSH_AS… | 1 substituição | 41 failed, 1069 passed, 13 warnings in 10.00s \| caíram: tests/test_g… | DETECTADA |
| M_SEM_GIT_DIR |     r"\|TEMPLATE_DIR\|DIR\|WORK_TREE\|TRACE\w*\|REDIRECT_\w+)\|SSH_AS… | 1 substituição | 41 failed, 1069 passed, 13 warnings in 9.21s \| caíram: tests/test_gu… | DETECTADA |
| M_SEM_GIT_WORK_TREE |     r"\|TEMPLATE_DIR\|DIR\|WORK_TREE\|TRACE\w*\|REDIRECT_\w+)\|SSH_AS… | 1 substituição | 41 failed, 1069 passed, 13 warnings in 9.74s \| caíram: tests/test_gu… | DETECTADA |
| M_SEM_GIT_TRACE |     r"\|TEMPLATE_DIR\|DIR\|WORK_TREE\|TRACE\w*\|REDIRECT_\w+)\|SSH_AS… | 1 substituição | 241 failed, 869 passed, 13 warnings in 12.55s \| caíram: tests/test_g… | DETECTADA |
| M_SEM_GIT_REDIRECT |     r"\|TEMPLATE_DIR\|DIR\|WORK_TREE\|TRACE\w*\|REDIRECT_\w+)\|SSH_AS… | 1 substituição | 121 failed, 989 passed, 13 warnings in 11.51s \| caíram: tests/test_g… | DETECTADA |
| M_SEM_SSH_ASKPASS |     r"\|TEMPLATE_DIR\|DIR\|WORK_TREE\|TRACE\w*\|REDIRECT_\w+)\|SSH_AS… | 1 substituição | 41 failed, 1069 passed, 13 warnings in 8.71s \| caíram: tests/test_gu… | DETECTADA |
| M_SEM_PAGER_NO_RAMO_ENV |     r"\|\benv:\\?(?:PAGER\|EDITOR\|VISUAL)\b\|\b(?:PAGER\|EDITOR\|VIS… | 1 substituição | 8 failed, 1102 passed, 13 warnings in 8.97s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_PAGER_NA_ATRIBUICAO |     r"\|\benv:\\?(?:PAGER\|EDITOR\|VISUAL)\b\|\b(?:PAGER\|EDITOR\|VIS… | 1 substituição | 21 failed, 1089 passed, 13 warnings in 7.40s \| caíram: tests/test_gu… | DETECTADA |
| M_SEM_EDITOR_NO_RAMO_ENV |     r"\|\benv:\\?(?:PAGER\|EDITOR\|VISUAL)\b\|\b(?:PAGER\|EDITOR\|VIS… | 1 substituição | 8 failed, 1102 passed, 13 warnings in 7.64s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_EDITOR_NA_ATRIBUICAO |     r"\|\benv:\\?(?:PAGER\|EDITOR\|VISUAL)\b\|\b(?:PAGER\|EDITOR\|VIS… | 1 substituição | 21 failed, 1089 passed, 13 warnings in 9.86s \| caíram: tests/test_gu… | DETECTADA |
| M_SEM_VISUAL_NO_RAMO_ENV |     r"\|\benv:\\?(?:PAGER\|EDITOR\|VISUAL)\b\|\b(?:PAGER\|EDITOR\|VIS… | 1 substituição | 8 failed, 1102 passed, 13 warnings in 10.18s \| caíram: tests/test_gu… | DETECTADA |
| M_SEM_VISUAL_NA_ATRIBUICAO |     r"\|\benv:\\?(?:PAGER\|EDITOR\|VISUAL)\b\|\b(?:PAGER\|EDITOR\|VIS… | 1 substituição | 21 failed, 1089 passed, 13 warnings in 8.88s \| caíram: tests/test_gu… | DETECTADA |
| M_SEM_RAMO_POWERSHELL |     r"\|\benv:\\?(?:PAGER\|EDITOR\|VISUAL)\b\|\b(?:PAGER\|EDITOR\|VIS… | 1 substituição | 24 failed, 1086 passed, 13 warnings in 4.08s \| caíram: tests/test_gu… | DETECTADA |
| M_SEM_IGNORECASE |     r"\|\benv:\\?(?:PAGER\|EDITOR\|VISUAL)\b\|\b(?:PAGER\|EDITOR\|VIS… | 1 substituição | 124 failed, 986 passed, 13 warnings in 4.26s \| caíram: tests/test_gu… | DETECTADA |
| M_SEM_REMOTE | "--output", "--remote", "--exec") -> "--output", "--exec") | 1 substituição | 17 failed, 1093 passed, 13 warnings in 3.29s \| caíram: tests/test_gu… | DETECTADA |
| M_SEM_EXEC | "--output", "--remote", "--exec") -> "--output", "--remote") | 1 substituição | 5 failed, 1105 passed, 13 warnings in 3.47s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_OPCOES_REDIRECIONAM | OPCOES_GLOBAIS_REDIRECIONAM = ("--git-dir", "--work-tree") -> OPCOES_… | 1 substituição | 25 failed, 1085 passed, 13 warnings in 3.35s \| caíram: tests/test_gu… | DETECTADA |
| M_SEM_GIT_DIR_OPCAO | OPCOES_GLOBAIS_REDIRECIONAM = ("--git-dir", "--work-tree") -> OPCOES_… | 1 substituição | 13 failed, 1097 passed, 13 warnings in 3.61s \| caíram: tests/test_gu… | DETECTADA |
| M_SEM_CHAMADA |         m = RE_AMBIENTE_PROGRAMA_GIT.search(limpo) ->         m = None | 1 substituição | 988 failed, 122 passed, 13 warnings in 6.68s \| caíram: tests/test_gu… | DETECTADA |
| M_SO_GIT_NA_MESMA_LINHA |         m = RE_AMBIENTE_PROGRAMA_GIT.search(limpo) ->         m = nex… | 1 substituição | 688 failed, 422 passed, 13 warnings in 6.19s \| caíram: tests/test_gu… | DETECTADA |

Mutações: DETECTADAS 29, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
