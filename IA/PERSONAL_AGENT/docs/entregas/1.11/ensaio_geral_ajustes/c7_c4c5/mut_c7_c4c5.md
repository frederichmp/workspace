# Controle de mutação `mut_c7_c4c5`

Alvo `docs/entregas/1.11/sqlv2/roteiro_janela.md`; testes `tests/test_roteiros_janela.py::test_c7_c1_ordem_do_aborto_do_9b_painel_web_e_so_depois_o_exit`; cópia `git archive HEAD` + `docs/entregas/1.11/sqlv2/roteiro_janela.md`, `tests/test_roteiros_janela.py`.

Coletados (selecionados, deselecionados): projeto (1, 0), cópia (1, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 1 passed, 13 warnings in 0.62s | OK |
| M_C4_RS3_DEPOIS_DO_EXIT | (2b) se apareceu "resultado desconhecido", fazer os passos 1 e 2 da s… | 1 substituição | 1 failed, 13 warnings in 1.00s \| caíram: tests/test_roteiros_janela.… | DETECTADA |
| M_C4_SEM_ALVO_ABERTO | **com a janela do alvo ainda aberta** -> **depois de fechar a janela … | 1 substituição | 1 failed, 13 warnings in 0.79s \| caíram: tests/test_roteiros_janela.… | DETECTADA |
| M_C4_SEM_RS3 | (2b) se apareceu "resultado desconhecido", fazer os passos 1 e 2 da s… | 1 substituição | 1 failed, 13 warnings in 0.79s \| caíram: tests/test_roteiros_janela.… | DETECTADA |
| M_C5_SEM_ERRORACTION | -LocalPort 8501 -ErrorAction SilentlyContinue` sem saída -> -LocalPor… | 1 substituição | 1 failed, 13 warnings in 0.79s \| caíram: tests/test_roteiros_janela.… | DETECTADA |
| M_C5_SEM_STOP_PROCESS | ; se o listener continuar, `Stop-Process -Id <OwningProcess>` e confe… | 1 substituição | 1 failed, 13 warnings in 0.81s \| caíram: tests/test_roteiros_janela.… | DETECTADA |

Mutações: DETECTADAS 5, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
