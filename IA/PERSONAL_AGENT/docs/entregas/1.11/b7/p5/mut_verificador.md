# Mutantes mut_verificador (cópia manual, L115)

Alvo `.claude/agents/verificador.md`; teste `tests/test_fiacao_b7.py`; cópia `git archive HEAD` + `.claude/agents/verificador.md`, `.claude/agents/mecanico.md`, `docs/PROCESSO.md`, `tests/test_fiacao_b7.py`; logs vazios criados antes.

| Mutação | Resultado | Caíram | Status |
|---|---|---|---|
| m0 | 9 passed, 13 warnings in 1.02s | - | OK |
| M_P5_MODELO_TROCADO | 1 failed, 8 passed, 13 warnings in 0.67s | test_p5_frontmatter_do_verificador_igual_sem_permissao_a_mais | DETECTADA |
| M_P5_FERRAMENTA_A_MAIS | 1 failed, 8 passed, 13 warnings in 0.61s | test_p5_frontmatter_do_verificador_igual_sem_permissao_a_mais | DETECTADA |
| M_P5_MAXTURNS_MAIOR | 1 failed, 8 passed, 13 warnings in 0.64s | test_p5_frontmatter_do_verificador_igual_sem_permissao_a_mais | DETECTADA |
| M_P5_HOOK_SEM_BLOQUEIO | 1 failed, 8 passed, 13 warnings in 0.64s | test_p5_frontmatter_do_verificador_igual_sem_permissao_a_mais | DETECTADA |
| M_P5_DISPARO_ESPERA | 1 failed, 8 passed, 13 warnings in 0.58s | test_p5_disparo_devolve_o_status_sem_esperar_nem_ler | DETECTADA |
| M_P5_VOLTA_PRIMEIRO_PLANO | 2 failed, 7 passed, 13 warnings in 0.61s | test_p5_disparo_devolve_o_status_sem_esperar_nem_ler, test_p5_sairam_o_primeiro_plano_obrigatorio_e_os_5_min | DETECTADA |
| M_P5_LEITURA_SEM_HEAD | 1 failed, 8 passed, 13 warnings in 0.60s | test_p5_leitura_so_le_confere_mtime_e_head_e_reporta_duracao_e_razao | DETECTADA |
| M_P5_LEITURA_SEM_MTIME | 1 failed, 8 passed, 13 warnings in 0.61s | test_p5_leitura_so_le_confere_mtime_e_head_e_reporta_duracao_e_razao | DETECTADA |
| M_P5_LEITURA_RODA_O_SCRIPT | 1 failed, 8 passed, 13 warnings in 0.66s | test_p5_leitura_so_le_confere_mtime_e_head_e_reporta_duracao_e_razao | DETECTADA |
| M_P5_SEM_RAZAO_DO_TETO | 1 failed, 8 passed, 13 warnings in 0.58s | test_p5_leitura_so_le_confere_mtime_e_head_e_reporta_duracao_e_razao | DETECTADA |
| M_P5_SEM_PAPEL_SEGUE | 1 failed, 8 passed, 13 warnings in 0.61s | test_p5_sequencia_com_os_dois_papeis_do_c8_e_o_papel_vindo_do_pedido | DETECTADA |

Mutações: DETECTADAS 11, PASSOU 0, INVÁLIDAS 0. m0: OK.
