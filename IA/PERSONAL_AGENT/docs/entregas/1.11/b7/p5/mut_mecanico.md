# Mutantes mut_mecanico (cópia manual, L115)

Alvo `.claude/agents/mecanico.md`; teste `tests/test_fiacao_b7.py`; cópia `git archive HEAD` + `.claude/agents/verificador.md`, `.claude/agents/mecanico.md`, `docs/PROCESSO.md`, `tests/test_fiacao_b7.py`; logs vazios criados antes.

| Mutação | Resultado | Caíram | Status |
|---|---|---|---|
| m0 | 9 passed, 13 warnings in 0.60s | - | OK |
| M_P5_MECANICO_SEM_LANCADOR | 1 failed, 8 passed, 13 warnings in 0.58s | test_p5_lista_do_mecanico_traz_o_lancador | DETECTADA |
| M_P5_MECANICO_FERRAMENTA_A_MAIS | 1 failed, 8 passed, 13 warnings in 0.60s | test_p5_frontmatter_do_mecanico_igual_sem_permissao_a_mais | DETECTADA |
| M_P5_MECANICO_MAXTURNS_MAIOR | 1 failed, 8 passed, 13 warnings in 0.61s | test_p5_frontmatter_do_mecanico_igual_sem_permissao_a_mais | DETECTADA |

Mutações: DETECTADAS 3, PASSOU 0, INVÁLIDAS 0. m0: OK.
