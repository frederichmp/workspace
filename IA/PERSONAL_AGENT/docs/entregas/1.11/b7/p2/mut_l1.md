# Controle de mutação `mut_l1`

Alvo `tests/test_carga_env_entrada.py`; testes `tests/test_entrada_web.py::test_l1_harness_nunca_chama_python_pelo_nome`; cópia `git archive HEAD` + `app.py`, `tools/preparar_entrada_web.ps1`, `tests/_entrada_web.py`, `tests/test_entrada_web.py`, `tests/test_fluxo_web.py`, `tests/test_carga_env_entrada.py`, `tests/test_rag_offline.py`.

Coletados (selecionados, deselecionados): projeto (1, 0), cópia (1, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 1 passed, 13 warnings in 0.72s | OK |
| M_B7_L1_HARNESS_ALIAS | [sys.executable, "-c", _SCRIPT, str(RAIZ), entrada, -> ["python", "-c… | 1 substituição | 1 failed, 13 warnings in 0.83s \| caíram: tests/test_entrada_web.py::… | DETECTADA |

Mutações: DETECTADAS 1, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
