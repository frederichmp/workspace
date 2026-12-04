# Controle de mutação `p5_roteiro`

Alvo `docs/entregas/1.11/sqlv2/roteiro_janela.md`; testes `tests/test_roteiros_janela.py`; cópia `git archive HEAD` + `docs/entregas/1.11/sqlv2/roteiro_janela.md`, `docs/entregas/1.11/sqlv2/janela/pre/pre_checagem.sql`, `tests/test_roteiros_janela.py`.

Coletados (selecionados, deselecionados): projeto (111, 0), cópia (111, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 111 passed, 13 warnings in 0.99s | OK |
| M_P5_SEM_SCRIPT_KILL | \| `conn_startup_kill.sql` \| STARTUP_KILL \| a janela B do fechament… | 1 substituição | 1 failed, 110 passed, 13 warnings in 0.98s \| caíram: tests/test_rote… | DETECTADA |
| M_P5_DIAG_SEM_PRE | a pré-checagem (`janela/pre/pre_checagem.sql`) e a janela A do fecham… | 1 substituição | 1 failed, 110 passed, 13 warnings in 0.96s \| caíram: tests/test_rote… | DETECTADA |
| M_P5_TODOS_PASSED | **21 passed e 1 skipped** (o teste que exige o v1) -> todos passed | 1 substituição | 1 failed, 110 passed, 13 warnings in 1.11s \| caíram: tests/test_rote… | DETECTADA |
| M_P5_SEM_SP2 | dá `SP2-0606` com "No such file or directory" -> dá erro | 1 substituição | 1 failed, 110 passed, 13 warnings in 1.00s \| caíram: tests/test_rote… | DETECTADA |
| M_P5_PACOTE_CHAMADO | e o pacote não é chamado. O `ORA-20004` -> e o pacote é chamado. O `O… | 1 substituição | 1 failed, 110 passed, 13 warnings in 1.11s \| caíram: tests/test_rote… | DETECTADA |
| M_P5_PWSH_UNICO | **um processo `pwsh` filho por passo** -> **um único processo `pwsh` … | 1 substituição | 1 failed, 110 passed, 13 warnings in 1.03s \| caíram: tests/test_rote… | DETECTADA |
| M_P5_7C_FORA_DO_LUGAR | A **7c** roda entre o 7 e o 8 -> A **7c** roda depois do 8 | 1 substituição | 1 failed, 110 passed, 13 warnings in 1.05s \| caíram: tests/test_rote… | DETECTADA |
| M_P5_COPIA_SEM_SHA | conferir o `sha256` **da cópia** contra o valor aprovado -> copiar se… | 1 substituição | 1 failed, 110 passed, 13 warnings in 1.00s \| caíram: tests/test_rote… | DETECTADA |
| M_P5_SEM_ARROBA_ASPAS | `@"caminho completo do script"` -> `@caminho completo do script` | 1 substituição | 1 failed, 110 passed, 13 warnings in 1.04s \| caíram: tests/test_rote… | DETECTADA |
| M_P5_CONN_MODELO_NO_ROTEIRO | \| `conn_startupadmin.sql` \| STARTUPADMIN \| -> \| `conn_modelo.sql`… | 1 substituição | 2 failed, 109 passed, 13 warnings in 0.99s \| caíram: tests/test_rote… | DETECTADA |

Mutações: DETECTADAS 10, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
