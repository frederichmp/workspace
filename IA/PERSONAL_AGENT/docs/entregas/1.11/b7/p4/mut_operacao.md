# Mutantes mut_operacao (cópia manual, L115)

Alvo `docs/OPERACAO.md`; teste `tests/test_roteiro_entrada_web.py`; cópia `git archive HEAD` + `docs/entregas/1.11/sqlv2/roteiro_janela.md`, `docs/OPERACAO.md`, `tests/test_roteiro_entrada_web.py`; logs vazios criados antes.

| Mutação | Resultado | Caíram | Status |
|---|---|---|---|
| m0 | 13 passed, 13 warnings in 2.21s | - | OK |
| M_P4_OP_LANCADOR_DEPOIS_DO_COMANDO | 1 failed, 12 passed, 13 warnings in 1.28s | test_p4_operacao_ordem_lancador_comando_arquivo | DETECTADA |
| M_P4_OP_VARIAVEL_NAO_REMOVIDA | 1 failed, 12 passed, 13 warnings in 2.20s | test_p4_operacao_recarga_e_parada_na_ordem | DETECTADA |
| M_P4_OP_ABRIR_SEM_K | 1 failed, 12 passed, 13 warnings in 2.00s | test_p4_operacao_ordem_lancador_comando_arquivo | DETECTADA |
| M_P4_OP_TRACEBACK_NO_STDERR | 1 failed, 12 passed, 13 warnings in 1.90s | test_p4_operacao_historico_do_navegador_e_traceback_no_stdout | DETECTADA |

Mutações: DETECTADAS 4, PASSOU 0, INVÁLIDAS 0. m0: OK.
