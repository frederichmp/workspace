# Controle de mutação `p5_sql`

Alvo `docs/entregas/1.11/sqlv2/janela/pre/pre_checagem.sql`; testes `tests/test_roteiros_janela.py`; cópia `git archive HEAD` + `docs/entregas/1.11/sqlv2/roteiro_janela.md`, `docs/entregas/1.11/sqlv2/janela/pre/pre_checagem.sql`, `tests/test_roteiros_janela.py`.

Coletados (selecionados, deselecionados): projeto (111, 0), cópia (111, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 111 passed, 13 warnings in 0.88s | OK |
| M_P5_CONN_MODELO | @C:\app\oracle\conn_startup_diag.sql -> @C:\app\oracle\conn_modelo.sql | 1 substituição | 1 failed, 110 passed, 13 warnings in 0.96s \| caíram: tests/test_rote… | DETECTADA |
| M_P5_CONN_ADMIN | @C:\app\oracle\conn_startup_diag.sql -> @C:\app\oracle\conn_startupad… | 1 substituição | 1 failed, 110 passed, 13 warnings in 0.97s \| caíram: tests/test_rote… | DETECTADA |
| M_P5_CONN_EXTRA | @C:\app\oracle\conn_startup_diag.sql\n -> @C:\app\oracle\conn_startup… | 1 substituição | 1 failed, 110 passed, 13 warnings in 1.00s \| caíram: tests/test_rote… | DETECTADA |

Mutações: DETECTADAS 3, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
