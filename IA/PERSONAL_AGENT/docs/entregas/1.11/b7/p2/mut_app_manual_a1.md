# Mutantes mut_app_manual_a1 (cópia manual, L115)

Alvo `app.py`; teste `tests/test_entrada_web.py`; cópia `git archive HEAD` + `app.py`, `tools/preparar_entrada_web.ps1`, `tests/_entrada_web.py`, `tests/test_entrada_web.py`, `tests/test_fluxo_web.py`, `tests/test_carga_env_entrada.py`, `tests/test_rag_offline.py`; logs vazios criados antes.

| Mutação | Resultado | Caíram | Status |
|---|---|---|---|
| m0 | 39 passed, 13 warnings in 43.21s | - | OK |
| M_B7_AUTENTICACAO_TAMBEM_POR_PROCESSO | 1 failed, 38 passed, 13 warnings in 43.34s | test_autenticacao_e_por_sessao_nao_por_processo | DETECTADA |

Mutações: DETECTADAS 1, PASSOU 0, INVÁLIDAS 0. m0: OK.
