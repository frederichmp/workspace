# Controle de mutação `p6_loopback`

Alvo `docs/entregas/1.11/sqlv2/roteiro_janela.md`; testes `tests/test_web_loopback.py`; cópia `git archive HEAD` + `docs/entregas/1.11/sqlv2/roteiro_janela.md`, `tests/test_roteiros_janela.py`, `tests/test_web_loopback.py`.

Coletados (selecionados, deselecionados): projeto (5, 0), cópia (5, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 5 passed, 13 warnings in 0.59s | OK |
| M_P6_LB_9B_ENDERECO_0000 | sobe de novo com `streamlit run app.py --server.address 127.0.0.1 --s… | 1 substituição | 2 failed, 3 passed, 13 warnings in 0.60s \| caíram: tests/test_web_lo… | DETECTADA |
| M_P6_LB_9B_SEM_COMANDO | sobe de novo com `streamlit run app.py --server.address 127.0.0.1 --s… | 1 substituição | 1 failed, 4 passed, 13 warnings in 0.61s \| caíram: tests/test_web_lo… | DETECTADA |
| M_P6_LB_9B_PORTA_8502 | sobe de novo com `streamlit run app.py --server.address 127.0.0.1 --s… | 1 substituição | 2 failed, 3 passed, 13 warnings in 0.59s \| caíram: tests/test_web_lo… | DETECTADA |

Mutações: DETECTADAS 3, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
