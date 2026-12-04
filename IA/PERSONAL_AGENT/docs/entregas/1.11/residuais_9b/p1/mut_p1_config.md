# Controle de mutação `mut_p1_config`

Alvo `.streamlit/config.toml`; testes `tests/test_web_loopback.py`; cópia `git archive HEAD` + `.streamlit/config.toml`, `docs/entregas/1.11/sqlv2/janela/pre/pre_ambiente.ps1`, `tests/test_web_loopback.py`, `tests/test_roteiros_janela.py`, `docs/OPERACAO.md`.

Coletados (selecionados, deselecionados): projeto (7, 0), cópia (7, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 7 passed, 13 warnings in 2.49s | OK |
| M_C3_SEM_ALLOWED_HOSTS | allowedHosts = ["127.0.0.1", "localhost"]\n ->  | 1 substituição | 2 failed, 5 passed, 13 warnings in 1.32s \| caíram: tests/test_web_lo… | DETECTADA |
| M_C3_HOST_CURINGA | allowedHosts = ["127.0.0.1", "localhost"] -> allowedHosts = ["127.0.0… | 1 substituição | 2 failed, 5 passed, 13 warnings in 1.29s \| caíram: tests/test_web_lo… | DETECTADA |
| M_C3_HOST_VAZIO | allowedHosts = ["127.0.0.1", "localhost"] -> allowedHosts = [] | 1 substituição | 2 failed, 5 passed, 13 warnings in 1.29s \| caíram: tests/test_web_lo… | DETECTADA |
| M_C3_HOST_LAN | allowedHosts = ["127.0.0.1", "localhost"] -> allowedHosts = ["127.0.0… | 1 substituição | 1 failed, 6 passed, 13 warnings in 1.88s \| caíram: tests/test_web_lo… | DETECTADA |
| M_C3_CORS_DESLIGADO | enableCORS = true -> enableCORS = false | 1 substituição | 1 failed, 6 passed, 13 warnings in 1.91s \| caíram: tests/test_web_lo… | DETECTADA |
| M_C3_ORIGEM_EXTERNA | "http://localhost:8501"] -> "http://localhost:8501", "http://evil.exa… | 1 substituição | 1 failed, 6 passed, 13 warnings in 2.07s \| caíram: tests/test_web_lo… | DETECTADA |
| M_C3_XSRF_DESLIGADO | enableXsrfProtection = true -> enableXsrfProtection = false | 1 substituição | 1 failed, 6 passed, 13 warnings in 1.90s \| caíram: tests/test_web_lo… | DETECTADA |
| M_C3_AGENT_API | enableAgentApi = false -> enableAgentApi = true | 1 substituição | 1 failed, 6 passed, 13 warnings in 1.87s \| caíram: tests/test_web_lo… | DETECTADA |

Mutações: DETECTADAS 8, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
