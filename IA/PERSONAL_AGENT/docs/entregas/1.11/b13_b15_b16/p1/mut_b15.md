# Mutantes mut_b15 (cópia manual, L115)

Teste `tests/test_fiacao_b15.py`; cópia `git archive HEAD` + `tests/test_fiacao_b15.py`, `.claude/agents/mecanico.md`, `docs/PROCESSO.md`; logs vazios criados antes; alvo por mutação.

| Mutação | Alvo | Resultado | Caíram | Status |
|---|---|---|---|---|
| m0 | - | 11 passed, 13 warnings in 0.56s | - | OK |
| m1_volta_5_min | `.claude/agents/mecanico.md` | 2 failed, 9 passed, 13 warnings in 0.59s | test_b15_mecanico_so_subconjunto_em_primeiro_plano_com_teto_declarado, test_b15_sairam_os_5_min_e_o_primeiro_plano_obrigatorio_do_mecanico | DETECTADA |
| m2_volta_sempre_primeiro_plano | `.claude/agents/mecanico.md` | 2 failed, 9 passed, 13 warnings in 0.58s | test_b15_mecanico_so_subconjunto_em_primeiro_plano_com_teto_declarado, test_b15_sairam_os_5_min_e_o_primeiro_plano_obrigatorio_do_mecanico | DETECTADA |
| m3_mecanico_roda_a_suite | `.claude/agents/mecanico.md` | 1 failed, 10 passed, 13 warnings in 0.65s | test_b15_mecanico_nao_roda_a_suite_completa_e_devolve_suite_pendente | DETECTADA |
| m4_script_de_volta_ao_primeiro_plano | `docs/PROCESSO.md` | 1 failed, 10 passed, 13 warnings in 0.64s | test_b15_processo_5_script_sem_primeiro_plano | DETECTADA |
| m5_sem_leitura_separada | `docs/PROCESSO.md` | 1 failed, 10 passed, 13 warnings in 0.66s | test_b15_processo_3_suite_so_da_sessao_principal_em_segundo_plano_com_leitura_separada | DETECTADA |
| m6_espera_pelo_txt | `docs/PROCESSO.md` | 1 failed, 10 passed, 13 warnings in 0.62s | test_b15_espera_pelo_sentinela_nunca_pelo_txt_com_teto_e_pare | DETECTADA |
| m7_sentinela_antes_do_fim | `docs/PROCESSO.md` | 2 failed, 9 passed, 13 warnings in 0.63s | test_b15_sentinela_rc_gravado_so_depois_do_pytest, test_r2_c7_disparo_com_sentinela_livre_e_hora_anotada | DETECTADA |
| m8_maxturns_do_mecanico | `.claude/agents/mecanico.md` | 1 failed, 10 passed, 13 warnings in 0.62s | test_b15_frontmatter_dos_tres_agentes_igual_sem_permissao_a_mais | DETECTADA |
| m9_sem_excecao_do_verificador | `docs/PROCESSO.md` | 1 failed, 10 passed, 13 warnings in 0.74s | test_r1_c7_excecao_do_verificador_no_disparo_do_c8 | DETECTADA |
| m10_sem_sentinela_livre | `docs/PROCESSO.md` | 1 failed, 10 passed, 13 warnings in 0.63s | test_r2_c7_disparo_com_sentinela_livre_e_hora_anotada | DETECTADA |
| m11_sem_mtime_anterior_ao_disparo | `docs/PROCESSO.md` | 1 failed, 10 passed, 13 warnings in 0.64s | test_r2_c7_leitura_recusa_rc_anterior_ao_disparo_vazio_ou_sem_resumo | DETECTADA |

Mutações: DETECTADAS 11, PASSOU 0, INVÁLIDAS 0. m0: OK.
