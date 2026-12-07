# Mutantes mut_app_manual (cópia manual, L115)

Alvo `app.py`; teste `tests/test_entrada_web.py`; cópia `git archive HEAD` + `app.py`, `tools/preparar_entrada_web.ps1`, `tests/_entrada_web.py`, `tests/test_entrada_web.py`, `tests/test_fluxo_web.py`, `tests/test_carga_env_entrada.py`, `tests/test_rag_offline.py`; logs vazios criados antes.

| Mutação | Resultado | Caíram | Status |
|---|---|---|---|
| m0 | 38 passed, 13 warnings in 37.94s | - | OK |
| M_B7_CHECAGEM_DEPOIS_DA_BARRA | 26 failed, 12 passed, 13 warnings in 39.00s | test_e14_retomada_hostil_com_aprovar_clicado_para_e_e15_reconexao_legitima_decide, test_k_invalido_para_antes_de_tudo[k_com_sufixo], test_k_invalido_para_antes_de_tudo[k_de_outro_processo], test_k_invalido_para_antes_de_tudo[k_errado] … | DETECTADA |
| M_B7_APP_GERA_TOKEN | 12 failed, 26 passed, 13 warnings in 30.48s | test_e14_retomada_hostil_com_aprovar_clicado_para_e_e15_reconexao_legitima_decide, test_k_certo_libera_limpa_a_query_e_marca_a_sessao, test_origens_acompanham_a_porta_efetiva[8501-127.0.0.1], test_origens_acompanham_a_porta_efetiva[8501-localhost] … | DETECTADA |
| M_B7_SEM_CONFERIR_ARQUIVO | 2 failed, 36 passed, 13 warnings in 42.68s | test_sem_token_valido_toda_sessao_para[arquivo_com_duas_urls], test_sem_token_valido_toda_sessao_para[arquivo_divergente] | DETECTADA |
| M_B7_TOKEN_NO_STDOUT | 1 failed, 37 passed, 13 warnings in 38.64s | test_token_fora_do_stdout_stderr_log_e_environ | DETECTADA |
| M_B7_TOKEN_NO_LOG | 1 failed, 37 passed, 13 warnings in 38.05s | test_token_fora_do_stdout_stderr_log_e_environ | DETECTADA |
| M_B7_SEM_STOP | 26 failed, 12 passed, 13 warnings in 53.31s | test_e14_retomada_hostil_com_aprovar_clicado_para_e_e15_reconexao_legitima_decide, test_k_invalido_para_antes_de_tudo[k_com_sufixo], test_k_invalido_para_antes_de_tudo[k_de_outro_processo], test_k_invalido_para_antes_de_tudo[k_errado] … | DETECTADA |
| M_B7_PREFIXO | 1 failed, 37 passed, 13 warnings in 39.56s | test_k_invalido_para_antes_de_tudo[k_prefixo] | DETECTADA |
| M_B7_PREFIXO_INVERSO | 1 failed, 37 passed, 13 warnings in 39.41s | test_k_invalido_para_antes_de_tudo[k_com_sufixo] | DETECTADA |
| M_B7_SEM_CLEAR | 2 failed, 36 passed, 13 warnings in 35.07s | test_e14_retomada_hostil_com_aprovar_clicado_para_e_e15_reconexao_legitima_decide, test_k_certo_libera_limpa_a_query_e_marca_a_sessao | DETECTADA |
| M_B7_K_NONE_TRACEBACK | 3 failed, 35 passed, 13 warnings in 41.12s | test_k_invalido_para_antes_de_tudo[k_repetido_certo_ultimo], test_k_invalido_para_antes_de_tudo[k_repetido_dois_certos], test_k_invalido_para_antes_de_tudo[sem_k] | DETECTADA |
| M_B7_ULTIMO_K | 2 failed, 36 passed, 13 warnings in 38.32s | test_k_invalido_para_antes_de_tudo[k_repetido_certo_ultimo], test_k_invalido_para_antes_de_tudo[k_repetido_dois_certos] | DETECTADA |
| M_B7_FLAG_EM_KEY_DE_WIDGET | 6 failed, 32 passed, 13 warnings in 36.87s | test_e14_retomada_hostil_com_aprovar_clicado_para_e_e15_reconexao_legitima_decide, test_k_certo_libera_limpa_a_query_e_marca_a_sessao, test_origens_acompanham_a_porta_efetiva[8501-127.0.0.1], test_origens_acompanham_a_porta_efetiva[8501-localhost] … | DETECTADA |
| M_B7_VARIAVEL_NO_ENVIRON | 7 failed, 31 passed, 13 warnings in 36.87s | test_k_certo_libera_limpa_a_query_e_marca_a_sessao, test_sem_token_valido_toda_sessao_para[arquivo_ausente], test_sem_token_valido_toda_sessao_para[arquivo_com_duas_urls], test_sem_token_valido_toda_sessao_para[arquivo_divergente] … | DETECTADA |
| M_B7_ORIGIN_IGNORADA | 11 failed, 27 passed, 13 warnings in 43.17s | test_e14_retomada_hostil_com_aprovar_clicado_para_e_e15_reconexao_legitima_decide, test_origin_fora_da_loopback_para_mesmo_com_k_certo[host_ausente-cabecalhos7], test_origin_fora_da_loopback_para_mesmo_com_k_certo[origin_ausente-cabecalhos3], test_origin_fora_da_loopback_para_mesmo_com_k_certo[origin_hostil-cabecalhos0] … | DETECTADA |
| M_B7_ORIGIN_SO_NA_AUTENTICACAO | 1 failed, 37 passed, 13 warnings in 37.46s | test_e14_retomada_hostil_com_aprovar_clicado_para_e_e15_reconexao_legitima_decide | DETECTADA |
| M_B7_ORIGIN_SO_COM_K | 1 failed, 37 passed, 13 warnings in 37.15s | test_e14_retomada_hostil_com_aprovar_clicado_para_e_e15_reconexao_legitima_decide | DETECTADA |
| M_B7_ORIGIN_AUSENTE_ACEITA | 3 failed, 35 passed, 13 warnings in 40.93s | test_origin_fora_da_loopback_para_mesmo_com_k_certo[origin_ausente-cabecalhos3], test_origin_fora_da_loopback_para_mesmo_com_k_certo[origin_repetida-cabecalhos6], test_origin_fora_da_loopback_para_mesmo_com_k_certo[sem_cabecalhos-cabecalhos9] | DETECTADA |
| M_B7_PORTA_FIXA_8501 | 2 failed, 36 passed, 13 warnings in 35.47s | test_origens_acompanham_a_porta_efetiva[8599-127.0.0.1], test_origens_acompanham_a_porta_efetiva[8599-localhost] | DETECTADA |
| M_B7_SO_PELO_NOME | 4 failed, 34 passed, 13 warnings in 38.64s | test_e14_retomada_hostil_com_aprovar_clicado_para_e_e15_reconexao_legitima_decide, test_origin_fora_da_loopback_para_mesmo_com_k_certo[origin_hostil-cabecalhos0], test_origin_fora_da_loopback_para_mesmo_com_k_certo[origin_https-cabecalhos2], test_origin_fora_da_loopback_para_mesmo_com_k_certo[origin_mesmo_nome_outra_porta-cabecalhos1] | DETECTADA |
| M_B7_CABECALHO_REPETIDO_ACEITO | 1 failed, 37 passed, 13 warnings in 37.59s | test_origin_fora_da_loopback_para_mesmo_com_k_certo[origin_repetida-cabecalhos6] | DETECTADA |

Mutações: DETECTADAS 20, PASSOU 0, INVÁLIDAS 0. m0: OK.
