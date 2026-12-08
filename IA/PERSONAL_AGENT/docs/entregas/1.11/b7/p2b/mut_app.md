# Mutantes mut_app (cópia manual, L115)

Alvo `app.py`; teste `tests/test_entrada_web.py`; cópia `git archive HEAD` + `app.py`, `tests/test_entrada_web.py`, `tests/test_carga_env_entrada.py`, `tests/_entrada_web.py`, `tests/test_fluxo_web.py`; logs vazios criados antes.

| Mutação | Resultado | Caíram | Status |
|---|---|---|---|
| m0 | 44 passed, 13 warnings in 58.29s | - | OK |
| M_E2_CHECAGEM_DEPOIS_DO_CARGA_ENV | 30 failed, 14 passed, 13 warnings, 25 errors in 60.50s (0:01:00) | test_e2_checagem_antes_da_carga_do_env_e_dos_imports_do_projeto, test_e2_recusada_nao_dispara_a_carga_nem_recebe_a_falha[env_diretorio-hostil], test_e2_recusada_nao_dispara_a_carga_nem_recebe_a_falha[env_diretorio-sem_k], test_e2_recusada_nao_dispara_a_carga_nem_recebe_a_falha[leitura_permissionerror-hostil] … | DETECTADA |
| M_E2_SEM_STOP_DA_RECUSA | 31 failed, 13 passed, 13 warnings, 25 errors in 75.86s (0:01:15) | test_autenticacao_e_por_sessao_nao_por_processo, test_e14_retomada_hostil_com_aprovar_clicado_para_e_e15_reconexao_legitima_decide, test_e2_recusada_nao_dispara_a_carga_nem_recebe_a_falha[env_diretorio-hostil], test_e2_recusada_nao_dispara_a_carga_nem_recebe_a_falha[env_diretorio-sem_k] … | DETECTADA |
| M_E2_BLOCOS_DEPOIS_DO_BASICCONFIG | 30 failed, 14 passed, 13 warnings, 25 errors in 56.90s | test_e2_checagem_antes_da_carga_do_env_e_dos_imports_do_projeto, test_e2_recusada_nao_dispara_a_carga_nem_recebe_a_falha[env_diretorio-hostil], test_e2_recusada_nao_dispara_a_carga_nem_recebe_a_falha[env_diretorio-sem_k], test_e2_recusada_nao_dispara_a_carga_nem_recebe_a_falha[leitura_permissionerror-hostil] … | DETECTADA |

Mutações: DETECTADAS 3, PASSOU 0, INVÁLIDAS 0. m0: OK.
