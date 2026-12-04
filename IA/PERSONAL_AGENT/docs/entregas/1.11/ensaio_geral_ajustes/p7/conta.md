# Controle de mutação `conta`

Alvo `docs/entregas/1.11/sqlv2/kill_fechamento/ensaio_releitura.ps1`; testes `tests/test_ensaio_releitura.py`; cópia `git archive HEAD` + `docs/entregas/1.11/sqlv2/kill_fechamento/ensaio_releitura.ps1`, `tests/test_ensaio_releitura.py`.

Coletados (selecionados, deselecionados): projeto (28, 0), cópia (28, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 28 passed, 13 warnings in 10.22s | OK |
| M_P7_CONTA_KILL | conn_startup_diag.sql -> conn_startup_kill.sql | 1 substituição | 3 failed, 25 passed, 13 warnings in 11.05s \| caíram: tests/test_ensa… | DETECTADA |

Mutações: DETECTADAS 1, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
