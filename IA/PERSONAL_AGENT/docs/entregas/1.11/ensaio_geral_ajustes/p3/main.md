# Controle de mutação `main`

Alvo `src/main.py`; testes `tests/test_carga_env_entrada.py::test_k6_t4_aviso_de_subida_com_o_kill_habilitado`, `tests/test_carga_env_entrada.py::test_k6_t4_web_aviso_de_habilitado_em_todo_rerun`, `tests/test_carga_env_entrada.py::test_k1_t11_gate_vem_do_env_e_o_shell_desliga`, `tests/test_carga_env_entrada.py::test_aj9_canal_certo_no_log_do_aviso_de_habilitado`, `tests/test_carga_env_entrada.py::test_t1_bloco_carga_env_identico_nas_entradas`; cópia `git archive HEAD` + `app.py`, `src/main.py`, `tests/test_carga_env_entrada.py`.

Coletados (selecionados, deselecionados): projeto (10, 0), cópia (10, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 10 passed, 13 warnings in 51.12s | OK |
| M_AJ9_MAIN_CANAL_TROCADO | _AVISO_KILL_HABILITADO + " Canal: CLI") -> _AVISO_KILL_HABILITADO + "… | 1 substituição | 3 failed, 7 passed, 13 warnings in 51.12s \| caíram: tests/test_carga… | DETECTADA |
| M_AJ9_MAIN_CANAL_REMOVIDO | _AVISO_KILL_HABILITADO + " Canal: CLI") -> _AVISO_KILL_HABILITADO) | 1 substituição | 3 failed, 7 passed, 13 warnings in 48.67s \| caíram: tests/test_carga… | DETECTADA |
| M_AJ9_MAIN_CANAL_DUPLICADO | _AVISO_KILL_HABILITADO + " Canal: CLI") -> _AVISO_KILL_HABILITADO + "… | 1 substituição | 3 failed, 7 passed, 13 warnings in 47.57s \| caíram: tests/test_carga… | DETECTADA |
| M_AJ9_MAIN_LOG_DUPLICADO_PURO | _AVISO_KILL_HABILITADO + " Canal: CLI") -> _AVISO_KILL_HABILITADO + "… | 1 substituição | 1 failed, 9 passed, 13 warnings in 47.54s \| caíram: tests/test_carga… | DETECTADA |
| M_AJ9_MAIN_LOG_DOIS_CANAIS | _AVISO_KILL_HABILITADO + " Canal: CLI") -> _AVISO_KILL_HABILITADO + "… | 1 substituição | 1 failed, 9 passed, 13 warnings in 50.12s \| caíram: tests/test_carga… | DETECTADA |
| M_AJ9_MAIN_CANAL_NO_STDERR | print(f"[Sistema]: AVISO: {_AVISO_KILL_HABILITADO}", file=sys.stderr)… | 1 substituição | 1 failed, 9 passed, 13 warnings in 50.84s \| caíram: tests/test_carga… | DETECTADA |
| M_AJ9_MAIN_CONSTANTE | "Windows). Confira se é intencional." -> "Windows). Confira se é inte… | 1 substituição | 4 failed, 6 passed, 13 warnings in 49.10s \| caíram: tests/test_carga… | DETECTADA |

Mutações: DETECTADAS 7, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
