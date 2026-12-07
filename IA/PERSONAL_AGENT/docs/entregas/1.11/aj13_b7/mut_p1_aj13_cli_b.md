# Controle de mutação `mut_p1_aj13_cli_b`

Alvo `src/main.py`; testes `tests/test_aj13_destino_log.py::test_aj13_origem_agentdba_log_dir`, `tests/test_aj13_destino_log.py::test_aj13_origem_padrao_do_codigo`, `tests/test_aj13_destino_log.py::test_aj13_gancho_vence_o_ambiente`, `tests/test_aj13_destino_log.py::test_aj13_existe_sim_e_texto_sem_outros_valores`, `tests/test_carga_env_entrada.py::test_aj13_destino_do_log_depois_da_carga`; cópia `git archive HEAD` + `src/tools/oracle_dba.py`, `src/main.py`, `app.py`, `tests/test_aj13_destino_log.py`, `tests/test_carga_env_entrada.py`.

Coletados (selecionados, deselecionados): projeto (7, 0), cópia (7, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 7 passed, 13 warnings in 19.72s | OK |
| M_AJ13_SEM_LINHA_CLI | if _CARREGOU_AGORA:  # AJ13 -> if False:  # AJ13 | 1 substituição | 1 failed, 6 passed, 13 warnings in 19.45s \| caíram: tests/test_carga… | DETECTADA |
| M_AJ13_ANTES_DA_CARGA | # >>> carga-env (texto idêntico em app.py e src/main.py; isolamento d… | 1 substituição | 1 failed, 6 passed, 13 warnings in 19.80s \| caíram: tests/test_carga… | DETECTADA |

Mutações: DETECTADAS 2, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
