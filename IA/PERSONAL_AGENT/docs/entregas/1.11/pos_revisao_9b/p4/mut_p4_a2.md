# Controle de mutação `mut_p4_a2`

Alvo `docs/entregas/1.11/sqlv2/janela/pre/pre_checagem.sql`; testes `tests/test_roteiros_janela.py`; cópia `git archive HEAD` + `docs/entregas/1.11/sqlv2/janela/pre/pre_checagem.sql`, `tests/test_roteiros_janela.py`.

Coletados (selecionados, deselecionados): projeto (148, 0), cópia (148, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 148 passed, 13 warnings in 9.30s | OK |
| M_A2_SEM_ASPAS_NO_TRANSLATE |  \|\| ' ' \|\| CHR(34), 'x')) ->  \|\| ' ', 'x')) | 1 substituição | 2 failed, 146 passed, 13 warnings in 10.12s \| caíram: tests/test_rot… | DETECTADA |
| M_A2_VOLTA_A_SQL_TEXT | TRANSLATE(sql_fulltext, -> TRANSLATE(sql_text, | 1 substituição | 2 failed, 146 passed, 13 warnings in 9.57s \| caíram: tests/test_rote… | DETECTADA |
| M_A2_ASPAS_FORA_DO_TRANSLATE | \|\| ' ' \|\| CHR(34), 'x'))\n       LIKE '%PKG' \|\| '\_OPS -> \|\| … | 1 substituição | 2 failed, 146 passed, 13 warnings in 9.29s \| caíram: tests/test_rote… | DETECTADA |
| M_A2_SEM_NOTA_DE_PRODUCAO |  Em producao, a 0.4 e so indicio: o gv$sql ve apenas o que ainda esta… | 1 substituição | 1 failed, 147 passed, 13 warnings in 9.40s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_LITERAL_INTEIRO | '%PKG' \|\| '\_OPS\_KILL.KILL\_SESSION%' -> '%PKG\_OPS\_KILL.KILL\_SE… | 1 substituição | 1 failed, 147 passed, 13 warnings in 9.60s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_SEM_ESCAPE |  ESCAPE '\' ->  | 1 substituição | 1 failed, 147 passed, 13 warnings in 9.41s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_SUBLINHADO_CURINGA | '\_OPS\_KILL.KILL\_SESSION%' -> '_OPS_KILL.KILL_SESSION%' | 1 substituição | 1 failed, 147 passed, 13 warnings in 9.44s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_EXCLUI_DIAG | NOT IN ('STARTUP_KILL', 'STARTUPADMIN'); -> NOT IN ('STARTUP_KILL', '… | 1 substituição | 1 failed, 147 passed, 13 warnings in 9.33s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_VOLTA_A_MENCAO | LIKE '%PKG' \|\| '\_OPS\_KILL.KILL\_SESSION%' ESCAPE '\' -> LIKE '%PK… | 1 substituição | 1 failed, 147 passed, 13 warnings in 9.51s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_SEM_TRANSLATE | UPPER(TRANSLATE(sql_fulltext, 'x' \|\| CHR(9) \|\| CHR(10) \|\| CHR(1… | 1 substituição | 2 failed, 146 passed, 13 warnings in 10.37s \| caíram: tests/test_rot… | DETECTADA |
| M_B6_SO_ESPACO | 'x' \|\| CHR(9) \|\| CHR(10) \|\| CHR(13) \|\| ' ' \|\| CHR(34), 'x' … | 1 substituição | 1 failed, 147 passed, 13 warnings in 9.43s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_OUTRA_PROCEDURE | KILL.KILL\_SESSION%' -> KILL.KILL\_SESSAO%' | 1 substituição | 1 failed, 147 passed, 13 warnings in 8.93s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_SEM_FILTRO_DE_CONTA | \n   AND parsing_schema_name NOT IN ('STARTUP_KILL', 'STARTUPADMIN');… | 1 substituição | 1 failed, 147 passed, 13 warnings in 8.63s \| caíram: tests/test_rote… | DETECTADA |
| M_B6_CHAMADA_NUMA_CONSULTA | SELECT privilege FROM dba_sys_privs WHERE grantee = 'OPS_OWNER'; -> S… | 1 substituição | 2 failed, 146 passed, 13 warnings in 8.03s \| caíram: tests/test_rote… | DETECTADA |

Mutações: DETECTADAS 14, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
