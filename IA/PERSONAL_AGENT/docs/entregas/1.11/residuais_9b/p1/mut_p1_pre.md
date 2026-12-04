# Controle de mutação `mut_p1_pre`

Alvo `docs/entregas/1.11/sqlv2/janela/pre/pre_ambiente.ps1`; testes `tests/test_roteiros_janela.py`; cópia `git archive HEAD` + `.streamlit/config.toml`, `docs/entregas/1.11/sqlv2/janela/pre/pre_ambiente.ps1`, `tests/test_web_loopback.py`, `tests/test_roteiros_janela.py`, `docs/OPERACAO.md`.

Coletados (selecionados, deselecionados): projeto (124, 0), cópia (124, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 124 passed, 13 warnings in 2.42s | OK |
| M_C3_PRE_SEM_ITEM | Item 'nenhuma variavel STREAMLIT_* em shell, User e Machine' ($stream… | 1 substituição | 2 failed, 122 passed, 13 warnings in 1.27s \| caíram: tests/test_rote… | DETECTADA |
| M_C3_PRE_SO_ENDERECO | $_ -like 'STREAMLIT_*' -> $_ -like 'STREAMLIT_SERVER_ADDRESS' | 1 substituição | 1 failed, 123 passed, 13 warnings in 1.11s \| caíram: tests/test_rote… | DETECTADA |
| M_C3_PRE_SEM_PROCESS | foreach ($escopo in 'Process', 'User', 'Machine') -> foreach ($escopo… | 1 substituição | 1 failed, 123 passed, 13 warnings in 1.22s \| caíram: tests/test_rote… | DETECTADA |
| M_C3_PRE_SEMPRE_OK | ($streamlitVars.Count -eq 0) -> ($streamlitVars.Count -ge 0) | 1 substituição | 1 failed, 123 passed, 13 warnings in 1.13s \| caíram: tests/test_rote… | DETECTADA |

Mutações: DETECTADAS 4, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
