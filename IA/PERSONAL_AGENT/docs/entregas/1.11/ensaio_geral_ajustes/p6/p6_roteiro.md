# Controle de mutação `p6_roteiro`

Alvo `docs/entregas/1.11/sqlv2/roteiro_janela.md`; testes `tests/test_roteiros_janela.py`; cópia `git archive HEAD` + `docs/entregas/1.11/sqlv2/roteiro_janela.md`, `tests/test_roteiros_janela.py`, `tests/test_web_loopback.py`.

Coletados (selecionados, deselecionados): projeto (122, 0), cópia (122, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 122 passed, 13 warnings in 0.92s | OK |
| M_P6_SEM_AVISO_PREVIO | (a) o responsável **avisou os destinatários de produção**, antes da j… | 1 substituição | 1 failed, 121 passed, 13 warnings in 1.01s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_SMTP_SIMULADO | **a notificação SMTP é real e vai para os destinatários de produção**… | 1 substituição | 1 failed, 121 passed, 13 warnings in 1.04s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_12MIN_DENTRO_DOS_30 | **12 min, fora dos 30 min da janela** -> **12 min, dentro dos 30 min … | 1 substituição | 1 failed, 121 passed, 13 warnings in 1.02s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_ALVO_DE_APLICACAO | **Nunca uma sessão de aplicação.** -> Pode ser uma sessão de aplicaçã… | 1 substituição | 1 failed, 121 passed, 13 warnings in 1.01s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_ALVO_STARTUPADMIN | aberta pelo operador como STARTUP_DIAG -> aberta pelo operador como S… | 1 substituição | 1 failed, 121 passed, 13 warnings in 1.02s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_HITL_AUTOMATICO | **aprovação HITL é humana**, dada pelo operador no painel, nunca auto… | 1 substituição | 1 failed, 121 passed, 13 warnings in 1.03s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_9B_ENDERECO_0000 | sobe de novo com `streamlit run app.py --server.address 127.0.0.1 --s… | 1 substituição | 2 failed, 120 passed, 13 warnings in 1.05s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_9B_SEM_COMANDO_WEB | sobe de novo com `streamlit run app.py --server.address 127.0.0.1 --s… | 1 substituição | 1 failed, 121 passed, 13 warnings in 1.02s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_ABORTA_SEM_12MIN | o HITL não aparece em 12 min -> o HITL não aparece | 1 substituição | 1 failed, 121 passed, 13 warnings in 1.01s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_ABORTA_SEM_ALVO_ERRADO | o alvo mostrado no HITL não é o da janela A;  ->  | 1 substituição | 1 failed, 121 passed, 13 warnings in 1.06s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_ABORTA_SEM_DESCONHECIDO | ; aparece "resultado desconhecido"; ou a Web não -> ; ou a Web não | 1 substituição | 1 failed, 121 passed, 13 warnings in 1.02s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_ABORTA_SEM_HABILITADO | ; ou a Web não mostra o aviso "HABILITADO" \| ->  \| | 1 substituição | 1 failed, 121 passed, 13 warnings in 1.04s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_ABORTA_SEM_EXIT | com a janela do alvo fechada (`exit`), se: -> se: | 1 substituição | 1 failed, 121 passed, 13 warnings in 1.02s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_ROLLBACK_AUTOMATICO | **Nunca dispara o rollback do v2 automaticamente:** -> Dispara o roll… | 1 substituição | 1 failed, 121 passed, 13 warnings in 1.02s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_SEM_EXCECAO_9B | **Exceção: as linhas 9b** nunca disparam o rollback automaticamente; … | 1 substituição | 1 failed, 121 passed, 13 warnings in 1.01s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_D1_DUVIDA_E_INFRA | **Na dúvida: conta como contrato.** -> Na dúvida: conta como infra. | 1 substituição | 1 failed, 121 passed, 13 warnings in 1.02s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_D1_ORDEM_TROCADA | **pela seção Rollback, na ordem 1 → 2 → 3** -> **pela seção Rollback,… | 1 substituição | 1 failed, 121 passed, 13 warnings in 0.95s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_D1_REPETE_NO_DIA | **não se repete no mesmo dia** -> repete-se no mesmo dia | 1 substituição | 1 failed, 121 passed, 13 warnings in 0.95s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_D1_SEM_PLS | (PLS-00306, ORA-06550, ORA-04063, ORA-06508, `p_status` -> (ORA-06550… | 1 substituição | 1 failed, 121 passed, 13 warnings in 0.95s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_REGISTRO_SEM_GOVLOG |  e para o `GOVERNANCA_LOG` ->  | 1 substituição | 1 failed, 121 passed, 13 warnings in 0.96s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_VOLTAM_COM_GATE | A CLI e a Web voltam a subir **sem o gate** até a decisão -> A CLI e … | 1 substituição | 1 failed, 121 passed, 13 warnings in 0.95s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_9B_LIGA_O_GATE | no mesmo shell do passo 9 -> com `$env:OPS_KILL_PKG_VERSAO = "2"` | 1 substituição | 2 failed, 120 passed, 13 warnings in 0.95s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_9B_RENOMEADO | \| 9b \| **(Opcional) -> \| 9c \| **(Opcional) | 1 substituição | 9 failed, 113 passed, 13 warnings in 1.05s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_SEM_ORA03113 | **ORA-03113** na janela do alvo -> a janela do alvo | 1 substituição | 1 failed, 121 passed, 13 warnings in 0.96s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_SEM_T0_NA_CONFERENCIA | e a `conferencia_janela.sql` com o t0 (`referencia` -> e a (`referenc… | 1 substituição | 1 failed, 121 passed, 13 warnings in 0.94s \| caíram: tests/test_rote… | DETECTADA |
| M_P6_NAO_OPCIONAL | **(Opcional) Kill de prova -> **Kill de prova | 1 substituição | 1 failed, 121 passed, 13 warnings in 0.95s \| caíram: tests/test_rote… | DETECTADA |

Mutações: DETECTADAS 26, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
