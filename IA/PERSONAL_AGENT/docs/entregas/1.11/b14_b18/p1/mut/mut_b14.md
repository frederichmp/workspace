# Mutantes mut_b14 (cópia manual, L115)

Teste `tests/test_carga_env_entrada.py`; cópia `git archive 9a6a907` + `app.py`, `src/main.py`, `tests/test_carga_env_entrada.py`; logs vazios criados antes; alvo por mutação.

| Mutação | Alvo | Resultado | Caíram | Status |
|---|---|---|---|---|
| m0 | - | 56 passed, 13 warnings in 202.24s (0:03:22) | - | OK |
| m1_marcador_app_removido | `app.py` | 2 failed, 54 passed, 13 warnings in 193.09s (0:03:13) | test_b14_aviso_cita_o_nome_do_token_do_env_sem_o_valor[web], test_b14_carga_parcial_nao_deixa_o_token_no_ambiente[web-env] | DETECTADA |
| m2_marcador_cli_removido | `src/main.py` | 3 failed, 53 passed, 13 warnings in 193.93s (0:03:13) | test_b14_aviso_cita_o_nome_do_token_do_env_sem_o_valor[cli], test_b14_carga_parcial_nao_deixa_o_token_no_ambiente[cli-env], test_b14_carga_parcial_nao_deixa_o_token_no_ambiente[cli-pai] | DETECTADA |
| m3_pop_cli_removido | `src/main.py` | 3 failed, 53 passed, 13 warnings in 192.98s (0:03:12) | test_b14_aviso_cita_o_nome_do_token_do_env_sem_o_valor[cli], test_b14_cli_tira_o_token_do_ambiente[env], test_b14_cli_tira_o_token_do_ambiente[pai] | DETECTADA |
| m4_marcador_app_depois_do_bloco | `app.py` | 2 failed, 54 passed, 13 warnings in 191.65s (0:03:11) | test_b14_aviso_cita_o_nome_do_token_do_env_sem_o_valor[web], test_b14_carga_parcial_nao_deixa_o_token_no_ambiente[web-env] | DETECTADA |
| m5_marcador_app_antes_da_leitura_do_token | `app.py` | 25 failed, 31 passed, 13 warnings in 141.80s (0:02:21) | test_a3_src_tools_antes_da_entrada_mesmo_destino[web], test_aj13_destino_do_log_depois_da_carga[web], test_aj9_canal_certo_no_log_do_aviso_de_habilitado[web] … | DETECTADA |
| m6_marcador_cli_com_setdefault | `src/main.py` | 1 failed, 55 passed, 13 warnings in 194.39s (0:03:14) | test_b14_carga_parcial_nao_deixa_o_token_no_ambiente[cli-pai] | DETECTADA |

Mutações: DETECTADAS 6, PASSOU 0, INVÁLIDAS 0. m0: OK.
