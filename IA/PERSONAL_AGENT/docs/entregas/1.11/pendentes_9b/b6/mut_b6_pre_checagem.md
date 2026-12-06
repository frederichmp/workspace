# Controle de mutação `mut_b6_pre_checagem`

Alvo `docs/entregas/1.11/sqlv2/janela/pre/pre_checagem.sql`; testes `tests/test_roteiros_janela.py`; cópia `git archive HEAD` + `docs/entregas/1.11/sqlv2/janela/pre/pre_checagem.sql`, `tests/test_roteiros_janela.py`.

Coletados (selecionados, deselecionados): projeto (145, 0), cópia (145, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 145 passed, 13 warnings in 5.90s | OK |
| M_B6_LITERAL_INTEIRO | '%PKG' \|\| '\_OPS\_KILL.KILL\_SESSION%' -> '%PKG\_OPS\_KILL.KILL\_SE… | 1 substituição | 1 failed, 144 passed, 13 warnings in 5.79s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_SEM_ESCAPE |  ESCAPE '\' ->  | 1 substituição | 1 failed, 144 passed, 13 warnings in 6.50s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_SUBLINHADO_CURINGA | '\_OPS\_KILL.KILL\_SESSION%' -> '_OPS_KILL.KILL_SESSION%' | 1 substituição | 1 failed, 144 passed, 13 warnings in 5.91s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_EXCLUI_DIAG | NOT IN ('STARTUP_KILL', 'STARTUPADMIN'); -> NOT IN ('STARTUP_KILL', '… | 1 substituição | 1 failed, 144 passed, 13 warnings in 6.21s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_VOLTA_A_MENCAO | LIKE '%PKG' \|\| '\_OPS\_KILL.KILL\_SESSION%' ESCAPE '\' -> LIKE '%PK… | 1 substituição | 1 failed, 144 passed, 13 warnings in 5.95s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_SEM_TRANSLATE | UPPER(TRANSLATE(sql_text, 'x' \|\| CHR(9) \|\| CHR(10) \|\| CHR(13) \… | 1 substituição | 1 failed, 144 passed, 13 warnings in 5.99s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_SO_ESPACO | 'x' \|\| CHR(9) \|\| CHR(10) \|\| CHR(13) \|\| ' ', 'x' -> 'x' \|\| '… | 1 substituição | 1 failed, 144 passed, 13 warnings in 6.09s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_OUTRA_PROCEDURE | KILL.KILL\_SESSION%' -> KILL.KILL\_SESSAO%' | 1 substituição | 1 failed, 144 passed, 13 warnings in 5.87s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_SEM_FILTRO_DE_CONTA | \n   AND parsing_schema_name NOT IN ('STARTUP_KILL', 'STARTUPADMIN');… | 1 substituição | 1 failed, 144 passed, 13 warnings in 5.68s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_CHAMADA_NUMA_CONSULTA | SELECT privilege FROM dba_sys_privs WHERE grantee = 'OPS_OWNER'; -> S… | 1 substituição | 1 failed, 144 passed, 13 warnings in 5.90s \| caíram: tests/test_rote… | DETECTADA |

Mutações: DETECTADAS 10, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
