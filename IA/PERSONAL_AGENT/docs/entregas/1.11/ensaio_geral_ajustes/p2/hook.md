# Controle de mutação `hook`

Alvo `tests/test_rag_offline.py`; testes `tests/test_rag_offline.py`; cópia `git archive HEAD` + `app.py`, `src/main.py`, `src/tools/rag_search.py`, `src/tools/rag_indexer.py`, `docs/OPERACAO.md`, `tests/test_rag_offline.py`, `tests/test_rag_search_env.py`.

Coletados (selecionados, deselecionados): projeto (14, 0), cópia (14, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 14 passed, 13 warnings in 35.99s | OK |
| M_HOOK_NADA_TROCADO | socket.socket.connect = _connect_vigiado -> _connect_vigiado, _connec… | 1 substituição | 4 failed, 10 passed, 13 warnings in 48.63s \| caíram: tests/test_rag_… | DETECTADA |
| M_HOOK_SEM_CONNECT | socket.socket.connect = _connect_vigiado -> socket.socket.connect = _… | 1 substituição | 4 failed, 10 passed, 13 warnings in 38.60s \| caíram: tests/test_rag_… | DETECTADA |
| M_HOOK_FILHO_COM_S | [sys.executable, "-c", _FILHO -> [sys.executable, "-S", "-c", _FILHO | 1 substituição | 4 failed, 10 passed, 13 warnings in 1.21s \| caíram: tests/test_rag_o… | DETECTADA |
| M_HOOK_FILHO_COM_I | [sys.executable, "-c", _FILHO -> [sys.executable, "-I", "-c", _FILHO | 1 substituição | 4 failed, 10 passed, 13 warnings in 1.24s \| caíram: tests/test_rag_o… | DETECTADA |
| M_HOOK_FORA_DO_PYTHONPATH | env["PYTHONPATH"] = str(sc) -> env["PYTHONPATH"] = str(tmp_path) | 1 substituição | 4 failed, 10 passed, 13 warnings in 1.21s \| caíram: tests/test_rag_o… | DETECTADA |

Mutações: DETECTADAS 5, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
