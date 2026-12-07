# Controle de mutação `mut_p1`

Alvo `tools/verificacao_padrao.py`; testes `tests/test_verificacao_padrao.py`; cópia `git archive HEAD` + `tools/verificacao_padrao.py`, `tests/test_verificacao_padrao.py`.

Coletados (selecionados, deselecionados): projeto (85, 0), cópia (85, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 85 passed, 13 warnings in 1.59s | OK |
| M_C8_TETO_ANTIGO | TIMEOUT_PYTEST = 900\n -> TIMEOUT_PYTEST = 560\n | 1 substituição | 1 failed, 84 passed, 13 warnings in 1.80s \| caíram: tests/test_verif… | DETECTADA |
| M_C8_LITERAL_NO_EXECUTAR | RAIZ, env, TIMEOUT_PYTEST) -> RAIZ, env, 560) | 1 substituição | 1 failed, 84 passed, 13 warnings in 1.72s \| caíram: tests/test_verif… | DETECTADA |

Mutações: DETECTADAS 2, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
