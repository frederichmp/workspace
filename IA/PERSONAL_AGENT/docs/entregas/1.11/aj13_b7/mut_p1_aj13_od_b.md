# Controle de mutação `mut_p1_aj13_od_b`

Alvo `src/tools/oracle_dba.py`; testes `tests/test_aj13_destino_log.py::test_aj13_origem_agentdba_log_dir`, `tests/test_aj13_destino_log.py::test_aj13_origem_padrao_do_codigo`, `tests/test_aj13_destino_log.py::test_aj13_gancho_vence_o_ambiente`, `tests/test_aj13_destino_log.py::test_aj13_existe_sim_e_texto_sem_outros_valores`, `tests/test_carga_env_entrada.py::test_aj13_destino_do_log_depois_da_carga`; cópia `git archive HEAD` + `src/tools/oracle_dba.py`, `src/main.py`, `app.py`, `tests/test_aj13_destino_log.py`, `tests/test_carga_env_entrada.py`.

Coletados (selecionados, deselecionados): projeto (7, 0), cópia (7, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 7 passed, 13 warnings in 18.98s | OK |
| M_AJ13_ORIGEM_FIXA | origem = "AGENTDBA_LOG_DIR" -> origem = "padrao do codigo" | 1 substituição | 4 failed, 3 passed, 13 warnings in 20.47s \| caíram: tests/test_aj13_… | DETECTADA |
| M_AJ13_ORDEM_DA_ORIGEM |     if CAMINHO_LOG_APROVACAO_PADRAO is not None:\n        origem = "… | 1 substituição | 1 failed, 6 passed, 13 warnings in 19.41s \| caíram: tests/test_aj13_… | DETECTADA |
| M_AJ13_CAMINHO_PROPRIO |     caminho = _caminho_log_efetivo(None)\n ->     caminho = _diretor… | 1 substituição | 7 failed, 13 warnings in 19.71s \| caíram: tests/test_aj13_destino_lo… | DETECTADA |
| M_AJ13_VAZIO_COMO_PASTA |     elif os.getenv("AGENTDBA_LOG_DIR"): ->     elif os.getenv("AGENTD… | 1 substituição | 1 failed, 6 passed, 13 warnings in 19.63s \| caíram: tests/test_aj13_… | DETECTADA |
| M_AJ13_CRIA_PASTA |     existe = "sim" if os.path.exists(caminho) else "não" ->     os.ma… | 1 substituição | 4 failed, 3 passed, 13 warnings in 19.71s \| caíram: tests/test_aj13_… | DETECTADA |
| M_AJ13_VAZA_AMBIENTE | (origem: {origem}; arquivo existe: {existe})" -> (origem: {origem}; a… | 1 substituição | 3 failed, 4 passed, 13 warnings in 19.78s \| caíram: tests/test_aj13_… | DETECTADA |

Mutações: DETECTADAS 6, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
