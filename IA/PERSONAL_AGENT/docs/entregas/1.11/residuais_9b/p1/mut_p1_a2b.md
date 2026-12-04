# Controle de mutação `mut_p1_a2b`

Alvo `app.py`; testes `tests/test_web_loopback.py`; cópia `git archive HEAD` + `.streamlit/config.toml`, `docs/entregas/1.11/sqlv2/janela/pre/pre_ambiente.ps1`, `tests/test_web_loopback.py`, `tests/test_roteiros_janela.py`, `docs/OPERACAO.md`.

Coletados (selecionados, deselecionados): projeto (7, 0), cópia (7, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 7 passed, 13 warnings in 2.17s | OK |
| M_A2_ALLOWED_HOSTS_NA_LINHA | streamlit run app.py --server.address 127.0.0.1 --server.port 8501 ->… | 1 substituição | 1 failed, 6 passed, 13 warnings in 2.39s \| caíram: tests/test_web_lo… | DETECTADA |

Mutações: DETECTADAS 1, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
