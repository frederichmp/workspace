# Controle de mutação `mut_p4_a2e1`

Alvo `docs/entregas/1.11/sqlv2/janela/pre/pre_checagem.sql`; testes `tests/test_roteiros_janela.py`; cópia `git archive HEAD` + `docs/entregas/1.11/sqlv2/janela/pre/pre_checagem.sql`, `tests/test_roteiros_janela.py`.

Coletados (selecionados, deselecionados): projeto (148, 0), cópia (148, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 148 passed, 13 warnings in 7.14s | OK |
| M_A2_SEM_ASPAS | UPPER(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(sql_fulltext, CHR(9)), … | 1 substituição | 2 failed, 146 passed, 13 warnings in 7.36s \| caíram: tests/test_rote… | DETECTADA |
| M_A2_VOLTA_A_SQL_TEXT | (sql_fulltext, CHR(9)) -> (sql_text, CHR(9)) | 1 substituição | 2 failed, 146 passed, 13 warnings in 7.55s \| caíram: tests/test_rote… | DETECTADA |
| M_A2_ASPAS_FORA_DA_LIMPEZA | , ' '), CHR(34)))\n       LIKE '%PKG' \|\| '\_OPS -> , ' '))\n       … | 1 substituição | 2 failed, 146 passed, 13 warnings in 7.83s \| caíram: tests/test_rote… | DETECTADA |
| M_A2_VOLTA_AO_TRANSLATE | UPPER(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(sql_fulltext, CHR(9)), … | 1 substituição | 2 failed, 146 passed, 13 warnings in 7.56s \| caíram: tests/test_rote… | DETECTADA |
| M_A2_ESPACO_TROCADO_NAO_REMOVIDO | CHR(13)), ' '), CHR(34) -> CHR(13)), ' ', '_'), CHR(34) | 1 substituição | 1 failed, 147 passed, 13 warnings in 7.37s \| caíram: tests/test_rote… | DETECTADA |
| M_A2_SEM_NOTA_DE_PRODUCAO |  Em producao, a 0.4 e so indicio: o gv$sql ve apenas o que ainda esta… | 1 substituição | 1 failed, 147 passed, 13 warnings in 7.88s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_LITERAL_INTEIRO | '%PKG' \|\| '\_OPS\_KILL.KILL\_SESSION%' -> '%PKG\_OPS\_KILL.KILL\_SE… | 1 substituição | 1 failed, 147 passed, 13 warnings in 7.53s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_SEM_ESCAPE |  ESCAPE '\' ->  | 1 substituição | 1 failed, 147 passed, 13 warnings in 7.45s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_SUBLINHADO_CURINGA | '\_OPS\_KILL.KILL\_SESSION%' -> '_OPS_KILL.KILL_SESSION%' | 1 substituição | 1 failed, 147 passed, 13 warnings in 7.39s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_EXCLUI_DIAG | NOT IN ('STARTUP_KILL', 'STARTUPADMIN'); -> NOT IN ('STARTUP_KILL', '… | 1 substituição | 1 failed, 147 passed, 13 warnings in 7.77s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_VOLTA_A_MENCAO | LIKE '%PKG' \|\| '\_OPS\_KILL.KILL\_SESSION%' ESCAPE '\' -> LIKE '%PK… | 1 substituição | 1 failed, 147 passed, 13 warnings in 7.52s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_SEM_LIMPEZA | UPPER(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(sql_fulltext, CHR(9)), … | 1 substituição | 2 failed, 146 passed, 13 warnings in 7.46s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_SO_ESPACO | REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(sql_fulltext, CHR(9)), CHR(10… | 1 substituição | 2 failed, 146 passed, 13 warnings in 7.58s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_OUTRA_PROCEDURE | KILL.KILL\_SESSION%' -> KILL.KILL\_SESSAO%' | 1 substituição | 1 failed, 147 passed, 13 warnings in 7.38s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_SEM_FILTRO_DE_CONTA | \n   AND parsing_schema_name NOT IN ('STARTUP_KILL', 'STARTUPADMIN');… | 1 substituição | 1 failed, 147 passed, 13 warnings in 7.51s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_CHAMADA_NUMA_CONSULTA | SELECT privilege FROM dba_sys_privs WHERE grantee = 'OPS_OWNER'; -> S… | 1 substituição | 2 failed, 146 passed, 13 warnings in 7.49s \| caíram: tests/test_rote… | DETECTADA |

Mutações: DETECTADAS 16, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
