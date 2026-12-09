# Mutantes mut_e3 (cópia manual, L115)

Alvo `.claude/agents/verificador.md`; teste `tests/test_fiacao_b7.py`; cópia `git archive HEAD` + `.claude/agents/verificador.md`, `tests/test_fiacao_b7.py`; logs vazios criados antes.

| Mutação | Resultado | Caíram | Status |
|---|---|---|---|
| m0 | 10 passed, 13 warnings in 1.38s | - | OK |
| M_E3_FRASE_REMOVIDA | 1 failed, 9 passed, 13 warnings in 0.71s | test_e3_checagens_da_leitura_so_de_leitura_sem_pytest_nem_script | DETECTADA |
| M_E3_LEITURA_PODE_RODAR_PYTEST | 1 failed, 9 passed, 13 warnings in 0.59s | test_e3_checagens_da_leitura_so_de_leitura_sem_pytest_nem_script | DETECTADA |

Mutações: DETECTADAS 2, PASSOU 0, INVÁLIDAS 0. m0: OK.
