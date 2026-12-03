# Controle de mutação `op`

Alvo `docs/OPERACAO.md`; testes `tests/test_web_loopback.py`; cópia `git archive HEAD` + `.streamlit/config.toml`, `tests/test_web_loopback.py`, `app.py`, `docs/OPERACAO.md`, `docs/entregas/1.11/sqlv2/roteiro_janela.md`.

Coletados (selecionados, deselecionados): projeto (5, 0), cópia (5, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 5 passed, 13 warnings in 0.67s | OK |
| op_sem_address | `streamlit run app.py --server.address 127.0.0.1 --server.port 8501`.… | 1 substituição | 2 failed, 3 passed, 13 warnings in 0.70s \| caíram: tests/test_web_lo… | DETECTADA |
| op_sem_porta | `streamlit run app.py --server.address 127.0.0.1 --server.port 8501`.… | 1 substituição | 2 failed, 3 passed, 13 warnings in 0.70s \| caíram: tests/test_web_lo… | DETECTADA |
| op_sem_flags | `streamlit run app.py --server.address 127.0.0.1 --server.port 8501`.… | 1 substituição | 2 failed, 3 passed, 13 warnings in 0.67s \| caíram: tests/test_web_lo… | DETECTADA |
| op_address_0000 | `streamlit run app.py --server.address 127.0.0.1 --server.port 8501`.… | 1 substituição | 2 failed, 3 passed, 13 warnings in 0.76s \| caíram: tests/test_web_lo… | DETECTADA |
| op_porta_8502 | `streamlit run app.py --server.address 127.0.0.1 --server.port 8501`.… | 1 substituição | 2 failed, 3 passed, 13 warnings in 0.68s \| caíram: tests/test_web_lo… | DETECTADA |
| op_comando_apagado | Comando, na raiz do projeto: `streamlit run app.py --server.address 1… | 1 substituição | 2 failed, 3 passed, 13 warnings in 0.72s \| caíram: tests/test_web_lo… | DETECTADA |

Mutações: DETECTADAS 6, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
