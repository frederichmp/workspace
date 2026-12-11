# C8 leitura, 1.11-b20 P4 (verificador_leitura)

Modelo: claude-haiku-5-5
Disparo: 2026-12-11 14:30:36 (-03:00). Saídas com mtime 14:38:09 (-03:00), posteriores ao disparo.
HEAD: fffc58dd235e56803ef44a114922ba8a5130c5a4, igual ao esperado e à linha 3 de c8_final.md.

Resultado: FALHA. A única FALHA é o grep 3.6 (credencial em print ou log), com 1 linha em docs/entregas/revisao-subagentes-v2/medir_subagentes.py:58. É o falso positivo previsto na L48 do docs/PROCESSO.md §7 (medir_subagentes.py versionado, "tokens"), e o plano §6 (docs/plans/1.11-b20.md:95) o cita como esperado.

Pytest: 2780 passed, 32 skipped, 0 failed, 16 warnings, 442.89 s (0:07:22). Baseline 2780 passed e 32 skipped: confere. Skipped com a razão esperada (ORACLE_SANDBOX=1 ausente).
Duração vs TIMEOUT_PYTEST (900 s, tools/verificacao_padrao.py:41): 49,2%, abaixo de 75%, sem alerta.

Demais checagens OK (do c8_final.md): perfil 0, git status 1, pytest 2, greps 3.1, 3.2, 3.3, 3.5, 3.4, 3.7, 3.8.

Saídas lidas: docs/entregas/1.11/b20/c8_final.md, c8_final_perfil.txt, c8_final_git_status.txt, c8_final_pytest.txt, c8_final_greps.txt.
Arquivo auxiliar criado pela leitura, para remoção: docs/entregas/1.11/b20/leitura_c8_tmp.txt (não há ferramenta de remoção neste papel).
