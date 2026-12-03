# Controle de mutação `indexer`

Alvo `src/tools/rag_indexer.py`; testes `tests/test_rag_offline.py`; cópia `git archive HEAD` + `app.py`, `src/main.py`, `src/tools/rag_search.py`, `src/tools/rag_indexer.py`, `docs/OPERACAO.md`, `tests/test_rag_offline.py`, `tests/test_rag_search_env.py`.

Coletados (selecionados, deselecionados): projeto (14, 0), cópia (14, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 14 passed, 13 warnings in 35.99s | OK |
| M_IDX_HF_APOS_TERCEIROS | os.environ["HF_HUB_OFFLINE"] = "1" -> import huggingface_hub; os.envi… | 1 substituição | 1 failed, 13 passed, 13 warnings in 40.42s \| caíram: tests/test_rag_… | DETECTADA |
| M_IDX_TRANSFORMERS_APOS_TERCEIROS | os.environ["TRANSFORMERS_OFFLINE"] = "1" -> import langchain_communit… | 1 substituição | 1 failed, 13 passed, 13 warnings in 36.34s \| caíram: tests/test_rag_… | DETECTADA |
| M_IDX_HF_SETDEFAULT | os.environ["HF_HUB_OFFLINE"] = "1" -> os.environ.setdefault("HF_HUB_O… | 1 substituição | 1 failed, 13 passed, 13 warnings in 35.91s \| caíram: tests/test_rag_… | DETECTADA |
| M_IDX_TRANSFORMERS_SETDEFAULT | os.environ["TRANSFORMERS_OFFLINE"] = "1" -> os.environ.setdefault("TR… | 1 substituição | 1 failed, 13 passed, 13 warnings in 35.77s \| caíram: tests/test_rag_… | DETECTADA |
| M_IDX_MODEL_NAME_HUB | HuggingFaceEmbeddings(model_name=_caminho_modelo_local()) -> HuggingF… | 1 substituição | 1 failed, 13 passed, 13 warnings in 36.72s \| caíram: tests/test_rag_… | DETECTADA |
| M_IDX_LOCAL_FILES_ONLY_FALSE | local_files_only=True -> local_files_only=False | 1 substituição | 3 failed, 11 passed, 13 warnings in 20.19s \| caíram: tests/test_rag_… | DETECTADA |
| M_IDX_SEM_ANONYMIZED_TELEMETRY | , anonymized_telemetry=False) -> ) | 1 substituição | 3 failed, 11 passed, 13 warnings in 38.43s \| caíram: tests/test_rag_… | DETECTADA |
| M_IDX_FALLBACK_HUB | raise CacheEmbeddingsAusente(TEXTO_CACHE_EMBEDDINGS_AUSENTE) from Non… | 1 substituição | 2 failed, 12 passed, 13 warnings in 36.17s \| caíram: tests/test_rag_… | DETECTADA |

Mutações: DETECTADAS 8, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
