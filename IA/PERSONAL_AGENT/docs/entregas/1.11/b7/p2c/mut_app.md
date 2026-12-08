# Mutantes mut_app (cópia manual, L115)

Alvo `app.py`; teste `tests/test_entrada_web.py`; cópia `git archive HEAD` + `app.py`, `tests/test_entrada_web.py`, `tests/test_carga_env_entrada.py`, `tests/_entrada_web.py`, `tests/test_fluxo_web.py`; logs vazios criados antes.

| Mutação | Resultado | Caíram | Status |
|---|---|---|---|
| m0 | 45 passed, 13 warnings in 81.60s (0:01:21) | - | OK |
| M_E2B_SEM_POP_DEPOIS_DA_CARGA | 1 failed, 44 passed, 13 warnings in 75.14s (0:01:15) | test_e2b_token_do_env_fica_fora_do_ambiente_e_nao_derruba_a_entrada | DETECTADA |

Mutações: DETECTADAS 1, PASSOU 0, INVÁLIDAS 0. m0: OK.
