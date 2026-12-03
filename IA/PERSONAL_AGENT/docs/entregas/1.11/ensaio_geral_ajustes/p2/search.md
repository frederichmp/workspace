# Controle de mutação `search`

Alvo `src/tools/rag_search.py`; testes `tests/test_rag_offline.py`; cópia `git archive HEAD` + `app.py`, `src/main.py`, `src/tools/rag_search.py`, `src/tools/rag_indexer.py`, `docs/OPERACAO.md`, `tests/test_rag_offline.py`, `tests/test_rag_search_env.py`.

Coletados (selecionados, deselecionados): projeto (14, 0), cópia (14, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 14 passed, 13 warnings in 37.06s | OK |
| M_RS_MODEL_NAME_HUB | HuggingFaceEmbeddings(model_name=_caminho_modelo_local()) -> HuggingF… | 1 substituição | 3 failed, 11 passed, 13 warnings in 53.47s \| caíram: tests/test_rag_… | DETECTADA |
| M_RS_MODEL_NAME_ORIGINAL | HuggingFaceEmbeddings(model_name=_caminho_modelo_local()) -> HuggingF… | 1 substituição | 3 failed, 11 passed, 13 warnings in 52.33s \| caíram: tests/test_rag_… | DETECTADA |
| M_RS_LOCAL_FILES_ONLY_FALSE | local_files_only=True -> local_files_only=False | 1 substituição | 3 failed, 11 passed, 13 warnings in 35.52s \| caíram: tests/test_rag_… | DETECTADA |
| M_RS_SEM_ANONYMIZED_TELEMETRY | , anonymized_telemetry=False) -> ) | 1 substituição | 3 failed, 11 passed, 13 warnings in 35.87s \| caíram: tests/test_rag_… | DETECTADA |
| M_RS_TELEMETRY_TRUE | , anonymized_telemetry=False) -> , anonymized_telemetry=True) | 1 substituição | 3 failed, 11 passed, 13 warnings in 36.90s \| caíram: tests/test_rag_… | DETECTADA |
| M_RS_REVISAO_MAIN | revision=EMBEDDING_MODEL_REVISAO, local_files_only=True -> revision="… | 1 substituição | 1 failed, 13 passed, 13 warnings in 37.81s \| caíram: tests/test_rag_… | DETECTADA |
| M_RS_FALLBACK_HUB | raise CacheEmbeddingsAusente(TEXTO_CACHE_EMBEDDINGS_AUSENTE) from Non… | 1 substituição | 2 failed, 12 passed, 13 warnings in 53.85s \| caíram: tests/test_rag_… | DETECTADA |

Mutações: DETECTADAS 7, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
