# Controle de mutação `rot`

Alvo `docs/entregas/1.11/sqlv2/roteiro_janela.md`; testes `tests/test_web_loopback.py`; cópia `git archive HEAD` + `.streamlit/config.toml`, `tests/test_web_loopback.py`, `app.py`, `docs/OPERACAO.md`, `docs/entregas/1.11/sqlv2/roteiro_janela.md`.

Coletados (selecionados, deselecionados): projeto (5, 0), cópia (5, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 5 passed, 13 warnings in 0.70s | OK |
| rot_p3_sem_porta | `streamlit run app.py --server.address 127.0.0.1 --server.port 8501` … | 1 substituição | 2 failed, 3 passed, 13 warnings in 0.72s \| caíram: tests/test_web_lo… | DETECTADA |
| rot_p3_address_0000 | `streamlit run app.py --server.address 127.0.0.1 --server.port 8501` … | 1 substituição | 2 failed, 3 passed, 13 warnings in 0.71s \| caíram: tests/test_web_lo… | DETECTADA |
| rot_p3_sem_comando | . A Web sobe, na raiz do projeto, com `streamlit run app.py --server.… | 1 substituição | 1 failed, 4 passed, 13 warnings in 0.71s \| caíram: tests/test_web_lo… | DETECTADA |
| rot_p9_sem_address | A Web, com `streamlit run app.py --server.address 127.0.0.1 --server.… | 1 substituição | 2 failed, 3 passed, 13 warnings in 0.71s \| caíram: tests/test_web_lo… | DETECTADA |
| rot_p9_porta_8502 | A Web, com `streamlit run app.py --server.address 127.0.0.1 --server.… | 1 substituição | 2 failed, 3 passed, 13 warnings in 0.74s \| caíram: tests/test_web_lo… | DETECTADA |
| rot_p9_address_repetido_0000 | A Web, com `streamlit run app.py --server.address 127.0.0.1 --server.… | 1 substituição | 1 failed, 4 passed, 13 warnings in 0.77s \| caíram: tests/test_web_lo… | DETECTADA |
| rot_p9_sem_comando | . A Web, com `streamlit run app.py --server.address 127.0.0.1 --serve… | 1 substituição | 1 failed, 4 passed, 13 warnings in 0.72s \| caíram: tests/test_web_lo… | DETECTADA |
| rot_rb1_sem_flags | (a Web com `streamlit run app.py --server.address 127.0.0.1 --server.… | 1 substituição | 2 failed, 3 passed, 13 warnings in 0.72s \| caíram: tests/test_web_lo… | DETECTADA |
| rot_rb1_address_igual_0000 | (a Web com `streamlit run app.py --server.address 127.0.0.1 --server.… | 1 substituição | 2 failed, 3 passed, 13 warnings in 0.70s \| caíram: tests/test_web_lo… | DETECTADA |
| rot_rb1_sem_comando |  (a Web com `streamlit run app.py --server.address 127.0.0.1 --server… | 1 substituição | 1 failed, 4 passed, 13 warnings in 0.72s \| caíram: tests/test_web_lo… | DETECTADA |
| rot_linha_9b_sem_flags | \| **sim (v2)** \| `j9_gate_ligado.txt` \| -> \| **sim (v2)** \| `j9_… | 1 substituição | 1 failed, 4 passed, 13 warnings in 0.74s \| caíram: tests/test_web_lo… | DETECTADA |

Mutações: DETECTADAS 11, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
