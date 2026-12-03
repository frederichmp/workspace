# Controle de mutação `main`

Alvo `src/main.py`; testes `tests/test_rag_offline.py`; cópia `git archive HEAD` + `app.py`, `src/main.py`, `src/tools/rag_search.py`, `src/tools/rag_indexer.py`, `docs/OPERACAO.md`, `tests/test_rag_offline.py`, `tests/test_rag_search_env.py`.

Coletados (selecionados, deselecionados): projeto (14, 0), cópia (14, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 14 passed, 13 warnings in 36.02s | OK |
| M_MAIN_HF_APOS_TERCEIROS | os.environ["HF_HUB_OFFLINE"] = "1" -> import huggingface_hub; os.envi… | 1 substituição | 1 failed, 13 passed, 13 warnings in 37.37s \| caíram: tests/test_rag_… | DETECTADA |
| M_MAIN_TRANSFORMERS_APOS_TERCEIROS | os.environ["TRANSFORMERS_OFFLINE"] = "1" -> import dotenv; os.environ… | 1 substituição | 1 failed, 13 passed, 13 warnings in 36.42s \| caíram: tests/test_rag_… | DETECTADA |
| M_MAIN_HF_SETDEFAULT | os.environ["HF_HUB_OFFLINE"] = "1" -> os.environ.setdefault("HF_HUB_O… | 1 substituição | 3 failed, 11 passed, 13 warnings in 35.85s \| caíram: tests/test_rag_… | DETECTADA |
| M_MAIN_TRANSFORMERS_SETDEFAULT | os.environ["TRANSFORMERS_OFFLINE"] = "1" -> os.environ.setdefault("TR… | 1 substituição | 3 failed, 11 passed, 13 warnings in 35.38s \| caíram: tests/test_rag_… | DETECTADA |

Mutações: DETECTADAS 4, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
