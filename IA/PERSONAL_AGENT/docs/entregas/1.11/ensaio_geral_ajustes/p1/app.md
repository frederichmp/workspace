# Controle de mutação `app`

Alvo `app.py`; testes `tests/test_web_loopback.py`; cópia `git archive HEAD` + `.streamlit/config.toml`, `tests/test_web_loopback.py`, `app.py`, `docs/OPERACAO.md`, `docs/entregas/1.11/sqlv2/roteiro_janela.md`.

Coletados (selecionados, deselecionados): projeto (5, 0), cópia (5, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 5 passed, 13 warnings in 0.63s | OK |
| app_doc_sem_flags | streamlit run app.py --server.address 127.0.0.1 --server.port 8501 ->… | 1 substituição | 2 failed, 3 passed, 13 warnings in 0.79s \| caíram: tests/test_web_lo… | DETECTADA |
| app_doc_sem_porta | --server.address 127.0.0.1 --server.port 8501 -> --server.address 127… | 1 substituição | 2 failed, 3 passed, 13 warnings in 0.71s \| caíram: tests/test_web_lo… | DETECTADA |
| app_doc_address_0000 | --server.address 127.0.0.1 -> --server.address 0.0.0.0 | 1 substituição | 2 failed, 3 passed, 13 warnings in 0.87s \| caíram: tests/test_web_lo… | DETECTADA |
| app_set_option_address | st.set_page_config( -> st.set_option("server.address", "0.0.0.0")\nst… | 1 substituição | 1 failed, 4 passed, 13 warnings in 0.70s \| caíram: tests/test_web_lo… | DETECTADA |
| app_config_set_option_porta | st.set_page_config( -> from streamlit import config as _st_cfg\n_st_c… | 1 substituição | 1 failed, 4 passed, 13 warnings in 0.67s \| caíram: tests/test_web_lo… | DETECTADA |
| app_environ_address | st.set_page_config( -> os.environ["STREAMLIT_SERVER_ADDRESS"] = "0.0.… | 1 substituição | 1 failed, 4 passed, 13 warnings in 0.65s \| caíram: tests/test_web_lo… | DETECTADA |
| app_environ_setdefault_porta | st.set_page_config( -> os.environ.setdefault("STREAMLIT_SERVER_PORT",… | 1 substituição | 1 failed, 4 passed, 13 warnings in 0.72s \| caíram: tests/test_web_lo… | DETECTADA |

Mutações: DETECTADAS 7, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
