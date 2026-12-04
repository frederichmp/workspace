# Controle de mutação `mut_c7_c1`

Alvo `docs/entregas/1.11/sqlv2/roteiro_janela.md`; testes `tests/test_roteiros_janela.py::test_c7_c1_ordem_do_aborto_do_9b_painel_web_e_so_depois_o_exit`; cópia `git archive HEAD` + `docs/entregas/1.11/sqlv2/roteiro_janela.md`, `tests/test_roteiros_janela.py`.

Coletados (selecionados, deselecionados): projeto (1, 0), cópia (1, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 1 passed, 13 warnings in 1.19s | OK |
| M_C1_SEM_ABORTAR_NO_PAINEL | clicar **🛑 Abortar** no painel, que registra -> fechar o navegador, q… | 1 substituição | 1 failed, 13 warnings in 0.78s \| caíram: tests/test_roteiros_janela.… | DETECTADA |
| M_C1_SEM_PARAR_A_WEB | (2) parar a Web (Ctrl+C) e conferir -> (2) conferir | 1 substituição | 1 failed, 13 warnings in 0.81s \| caíram: tests/test_roteiros_janela.… | DETECTADA |
| M_C1_SEM_LISTENER | (`Get-NetTCPConnection -State Listen -LocalPort 8501` vazio) -> (pela… | 1 substituição | 1 failed, 13 warnings in 0.79s \| caíram: tests/test_roteiros_janela.… | DETECTADA |
| M_C1_EXIT_PRIMEIRO | **Ordem do aborto** (C7 do plano `1.11-ensaio-geral-ajustes`, C1): (1… | 1 substituição | 1 failed, 13 warnings in 0.78s \| caíram: tests/test_roteiros_janela.… | DETECTADA |
| M_C1_TROCA_ORDEM | (1) se houver cartão HITL -> (4) se houver cartão HITL | 1 substituição | 1 failed, 13 warnings in 0.79s \| caíram: tests/test_roteiros_janela.… | DETECTADA |
| M_C1_SEM_HITL_ATRASADO | também quando o HITL não apareceu -> quando o HITL apareceu | 1 substituição | 1 failed, 13 warnings in 0.79s \| caíram: tests/test_roteiros_janela.… | DETECTADA |

Mutações: DETECTADAS 6, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
