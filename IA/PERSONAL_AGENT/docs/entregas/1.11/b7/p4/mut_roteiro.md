# Mutantes mut_roteiro (cópia manual, L115)

Alvo `docs/entregas/1.11/sqlv2/roteiro_janela.md`; teste `tests/test_roteiro_entrada_web.py`; cópia `git archive HEAD` + `docs/entregas/1.11/sqlv2/roteiro_janela.md`, `docs/OPERACAO.md`, `tests/test_roteiro_entrada_web.py`; logs vazios criados antes.

| Mutação | Resultado | Caíram | Status |
|---|---|---|---|
| m0 | 13 passed, 13 warnings in 2.47s | - | OK |
| M_P4_ARQUIVO_NAO_APAGADO | 1 failed, 12 passed, 13 warnings in 2.26s | test_p4_parada_para_a_web_confere_a_8501_e_so_entao_apaga_arquivo_e_variavel | DETECTADA |
| M_P4_ARQUIVO_APAGADO_ANTES_DE_PARAR | 1 failed, 12 passed, 13 warnings in 1.77s | test_p4_parada_para_a_web_confere_a_8501_e_so_entao_apaga_arquivo_e_variavel | DETECTADA |
| M_P4_VARIAVEL_NAO_REMOVIDA | 1 failed, 12 passed, 13 warnings in 2.17s | test_p4_parada_para_a_web_confere_a_8501_e_so_entao_apaga_arquivo_e_variavel | DETECTADA |
| M_P4_LANCADOR_DEPOIS_DA_SUBIDA_PASSO9 | 1 failed, 12 passed, 13 warnings in 1.46s | test_p4_passo_9_lancador_antes_da_subida_no_mesmo_pwsh_e_aj13_antes_do_9b | DETECTADA |
| M_P4_LANCADOR_NOUTRO_PROCESSO | 1 failed, 12 passed, 13 warnings in 1.88s | test_p4_paragrafo_da_entrada_na_ordem_lancador_subida_arquivo_aj13_parada | DETECTADA |
| M_P4_ABERTURA_SEM_K | 2 failed, 11 passed, 13 warnings in 1.62s | test_p4_abertura_so_pelo_arquivo_e_recarga_pede_o_arquivo, test_p4_paragrafo_da_entrada_na_ordem_lancador_subida_arquivo_aj13_parada | DETECTADA |
| M_P4_AJ13_DEPOIS_DO_KILL | 1 failed, 12 passed, 13 warnings in 1.77s | test_p4_aj13_lido_antes_de_qualquer_kill_e_antes_da_parada | DETECTADA |
| M_P4_ROLLBACK_SEM_LANCADOR | 2 failed, 11 passed, 13 warnings in 1.48s | test_p4_rollback_e_retomada_sem_o_gate_sobem_com_o_lancador, test_p4_toda_linha_com_o_comando_de_subida_aponta_para_a_entrada_pelo_arquivo | DETECTADA |

Mutações: DETECTADAS 8, PASSOU 0, INVÁLIDAS 0. m0: OK.
