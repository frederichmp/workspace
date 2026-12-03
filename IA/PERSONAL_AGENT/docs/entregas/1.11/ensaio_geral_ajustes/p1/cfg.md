# Controle de mutação `cfg`

Alvo `.streamlit/config.toml`; testes `tests/test_web_loopback.py`; cópia `git archive HEAD` + `.streamlit/config.toml`, `tests/test_web_loopback.py`, `app.py`, `docs/OPERACAO.md`, `docs/entregas/1.11/sqlv2/roteiro_janela.md`.

Coletados (selecionados, deselecionados): projeto (5, 0), cópia (5, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 5 passed, 13 warnings in 0.62s | OK |
| cfg_address_0000 | address = "127.0.0.1" -> address = "0.0.0.0" | 1 substituição | 1 failed, 4 passed, 13 warnings in 0.62s \| caíram: tests/test_web_lo… | DETECTADA |
| cfg_address_ipv6_todas | address = "127.0.0.1" -> address = "::" | 1 substituição | 1 failed, 4 passed, 13 warnings in 0.65s \| caíram: tests/test_web_lo… | DETECTADA |
| cfg_address_vazio | address = "127.0.0.1" -> address = "" | 1 substituição | 1 failed, 4 passed, 13 warnings in 0.70s \| caíram: tests/test_web_lo… | DETECTADA |
| cfg_address_lan | address = "127.0.0.1" -> address = "192.168.0.10" | 1 substituição | 1 failed, 4 passed, 13 warnings in 0.72s \| caíram: tests/test_web_lo… | DETECTADA |
| cfg_address_apagada | address = "127.0.0.1" ->  | 1 substituição | 1 failed, 4 passed, 13 warnings in 0.65s \| caíram: tests/test_web_lo… | DETECTADA |
| cfg_secao_server_renomeada | [server] -> [servidor] | 1 substituição | 2 failed, 3 passed, 13 warnings in 0.64s \| caíram: tests/test_web_lo… | DETECTADA |
| cfg_porta_8502 | port = 8501 -> port = 8502 | 1 substituição | 1 failed, 4 passed, 13 warnings in 0.66s \| caíram: tests/test_web_lo… | DETECTADA |
| cfg_porta_apagada | port = 8501 ->  | 1 substituição | 1 failed, 4 passed, 13 warnings in 0.65s \| caíram: tests/test_web_lo… | DETECTADA |
| cfg_headless_falso | headless = true -> headless = false | 1 substituição | 1 failed, 4 passed, 13 warnings in 0.68s \| caíram: tests/test_web_lo… | DETECTADA |
| cfg_telemetria_ligada | gatherUsageStats = false -> gatherUsageStats = true | 1 substituição | 1 failed, 4 passed, 13 warnings in 0.65s \| caíram: tests/test_web_lo… | DETECTADA |
| cfg_secao_browser_renomeada | [browser] -> [client] | 1 substituição | 1 failed, 4 passed, 13 warnings in 0.66s \| caíram: tests/test_web_lo… | DETECTADA |

Mutações: DETECTADAS 11, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
