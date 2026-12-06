# Controle de mutação `mut_p3b_roteiro`

Alvo `docs/entregas/1.11/sqlv2/roteiro_janela.md`; testes `tests/test_roteiros_janela.py`; cópia `git archive HEAD` + `docs/entregas/1.11/sqlv2/roteiro_janela.md`, `tests/test_roteiros_janela.py`.

Coletados (selecionados, deselecionados): projeto (144, 0), cópia (144, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 144 passed, 13 warnings in 5.51s | OK |
| M_DJ3_PWSH_PRIMEIRO | parar **primeiro o `python.exe` do `app.py`**, conferido pela linha d… | 1 substituição | 1 failed, 143 passed, 13 warnings in 5.70s \| caíram: tests/test_rote… | DETECTADA |
| M_DJ3_SEM_LINHA_DE_COMANDO | , conferido pela linha de comando como no (2) do aborto do 9b, -> , | 1 substituição | 1 failed, 143 passed, 13 warnings in 5.57s \| caíram: tests/test_rote… | DETECTADA |
| M_DJ3_UNBUFFERED_BASTA | , e `PYTHONUNBUFFERED=1` não basta ->  | 1 substituição | 1 failed, 143 passed, 13 warnings in 5.64s \| caíram: tests/test_rote… | DETECTADA |
| M_DJ3_SO_NO_ABORTO | (aborto do 9b, fim do 9b ou passo 1 da seção Rollback) -> (aborto do … | 1 substituição | 1 failed, 143 passed, 13 warnings in 5.66s \| caíram: tests/test_rote… | DETECTADA |
| M_DJ4_SEM_ALVO_VIVO |  **Antes de liberar o pedido**, a sessão confere, só leitura e numa s… | 1 substituição | 1 failed, 143 passed, 13 warnings in 5.82s \| caíram: tests/test_rote… | DETECTADA |
| M_DJ4_SO_O_SID | com o mesmo inst_id, sid, serial e logon -> com o mesmo sid | 1 substituição | 1 failed, 143 passed, 13 warnings in 5.55s \| caíram: tests/test_rote… | DETECTADA |
| M_DJ4_SESSAO_PEDE | a sessão principal não digita o pedido nem clica no painel -> a sessã… | 1 substituição | 1 failed, 143 passed, 13 warnings in 5.56s \| caíram: tests/test_rote… | DETECTADA |
| M_DJ4_PASTA_QUALQUER | numa pasta nova, **vazia e local, fora do OneDrive**, que fica só com… | 1 substituição | 1 failed, 143 passed, 13 warnings in 5.47s \| caíram: tests/test_rote… | DETECTADA |
| M_DJ4_SEM_REFERENCIA_NA_9B |  (ou pela sessão principal, em segundo plano: parágrafo **Alvo do 9b … | 1 substituição | 1 failed, 143 passed, 13 warnings in 5.50s \| caíram: tests/test_rote… | DETECTADA |
| M_DJ4_REPASSA_QUALQUER | lhe repassa depois só o `SELECT 1 FROM dual;` da conferência (5) e o … | 1 substituição | 1 failed, 143 passed, 13 warnings in 6.23s \| caíram: tests/test_rote… | DETECTADA |
| M_DJ4_SEM_CONFERIR_DEFS |  A sessão confere o `defs.sql` (7 linhas `DEFINE`, `username` = `STAR… | 1 substituição | 1 failed, 143 passed, 13 warnings in 5.87s \| caíram: tests/test_rote… | DETECTADA |
| MS1_SESSAO_NO_CHAT_DA_WEB | passa os 7 campos ao operador, na conversa com ele (nunca no chat da … | 1 substituição | 1 failed, 143 passed, 13 warnings in 5.96s \| caíram: tests/test_rote… | DETECTADA |
| MS1b_TAMBEM_NO_CHAT_DA_WEB | ao operador, na conversa com ele (nunca no chat da Web) -> ao operado… | 1 substituição | 1 failed, 143 passed, 13 warnings in 5.95s \| caíram: tests/test_rote… | DETECTADA |
| MS2_CONFERE_COMO_STARTUPADMIN | só leitura e numa sessão própria como STARTUP_DIAG -> numa sessão com… | 1 substituição | 1 failed, 143 passed, 13 warnings in 6.08s \| caíram: tests/test_rote… | DETECTADA |
| MS3_CONFERE_PELA_JANELA_DO_ALVO | só leitura e numa sessão própria como STARTUP_DIAG -> pela janela do … | 1 substituição | 1 failed, 143 passed, 13 warnings in 5.95s \| caíram: tests/test_rote… | DETECTADA |
| MS4_SALVO_SE_O_OPERADOR_PEDIR | nem clica no painel.\n -> nem clica no painel, salvo se o operador pe… | 1 substituição | 1 failed, 143 passed, 13 warnings in 5.81s \| caíram: tests/test_rote… | DETECTADA |
| MS5_COM_PRESSA_PARAR_O_PWSH | Parar primeiro o `pwsh` perde o banner (D5 do re-ensaio). -> Parar pr… | 1 substituição | 1 failed, 143 passed, 13 warnings in 5.64s \| caíram: tests/test_rote… | DETECTADA |
| MS6_OU_OUTRO_SERIAL | serial e logon; se -> serial e logon, ou com outro serial; se | 1 substituição | 1 failed, 143 passed, 13 warnings in 5.72s \| caíram: tests/test_rote… | DETECTADA |

Mutações: DETECTADAS 18, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
