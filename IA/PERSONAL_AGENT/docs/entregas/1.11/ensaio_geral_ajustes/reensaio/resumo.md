# Re-ensaio parcial no MODELO (plano `1.11-ensaio-geral-ajustes`, passo 8), 2026-12-04

Executado pela sessão principal (claude-opus-5-5). As autorizações estão registradas literalmente no `GOVERNANCA_LOG.md`, com a hora, antes de cada passo. A evidência foi redigida (L57) a partir das pastas brutas em `C:\AgentDBA\ensaio_geral_ajustes\`.

## Veredito por rodada

| # | O que | Resultado | Evidência |
|---|---|---|---|
| R1 | `pre_ambiente.ps1` e `pre_checagem.sql` como STARTUP_DIAG (prova do §3.2) | **passou**: 13 OK; rc=0 sem ORA-/SP2-; `r1_parte1.txt` idêntico ao `j1_parte1.txt` (STARTUPADMIN, 2026-12-03); backup IGUAIS ao `rollback_ops_kill_v1.sql` (491 lexemas). O AJ1 vale | `r1_pre/` |
| R2 | ▶: t0 e parte 2; conferências 4–5 | **passou**: rc=0; S1 sem parada; `DBA_ERRORS` vazio; VALID; 9 argumentos; grant só STARTUP_KILL; `DBA_SOURCE` conferido. Saída igual à de 2026-12-03, com horários normalizados | `r2_janela/r2_*` |
| R3 | 6, 7, 7c e 8, num único `pwsh` filho com as duas variáveis | **passou**: 6 conferido; 7 com `1 passed`; 7c com `T0 (t0.sql)` e uma tentativa ENCERRADA; 8 com `21 passed, 1 skipped` | `r2_janela/r3_*` |
| R4 | 9: CLI e depois Web com o gate (AJ8, AJ9, AJ10) | **passou, com a ressalva D5**: a CLI mostrou HABILITADO, logou "Canal: CLI" e terminou sozinha; usou o snapshot local, sem "HF Hub"; só fez conexões a `loopback:11434`, nenhuma externa. A Web, subida de fora da raiz com `STREAMLIT_SERVER_ADDRESS=::1` só no processo dela, teve **um listener, em 127.0.0.1**, e logou "Canal: WEB"; os clientes vieram só de 127.0.0.1 | `r2_janela/r4_*` |
| R5 | 9b, kill de prova pela Web | **não rodou** (D7) | `../r5_pedido_revisao_gemini.md` |
| R6 | Rollback 1 → 2 → 3 e conferência do t0 depois do DDL | **passou**: gate desligado; conferência salva antes; rollback com rc=0, sem ORA-; v1 VALID, 4 argumentos, `DBA_ERRORS` 0, grant só STARTUP_KILL. **Depois do DDL, a conferência lista as mesmas 17 tentativas, linha a linha, com `referencia` = `T0 (t0.sql)`** (prova do G6, pergunta 3) | `r6_rollback/r6_*` |
| R7 | Estado final e pytest sem conexão | **passou**: PKG v1; nenhum processo da CLI ou da Web; variáveis ausentes em User, Machine e no shell; `2052 passed, 32 skipped` (baseline 2042 + 10 testes do passo 7; skipped sem mudança) | `r6_rollback/r6_5_estado.txt`, `r6_rollback/r7_pytest.txt` |

## Tempos

| Trecho | Início | Fim | Duração |
|---|---|---|---|
| R1, pré-checagem do banco | 11:54:19 | 11:54:28 | 9 s |
| ▶ (t0) até o fim da parte 2 | 11:58:20 | 11:58:22 | 2 s |
| R3 (6, 7, 7c e 8) | 12:05:48 | 12:06:38 | 50 s |
| **▶ → ■** (■ = fim da 7c) | 11:58:20 | 12:06:00 | **7 min 40 s** (limite 30) |
| R4, CLI | 12:07:56 | 12:12:45 | 4 min 49 s (o qwen2.5:7b roda na CPU) |
| R6, rollback 1 → 3 | 13:38:38 | 13:38:53 | 15 s |
| **Pior caso:** ▶→■ mais o rollback inteiro | | | **cerca de 7 min 55 s** (limite 30) |

O intervalo entre 12:06 e 13:38 foi espera de decisão do responsável e não entra no pior caso.

## Desvios

1. **D1, PATH da sessão:** o `pre_ambiente.ps1` deu FALHA em "ollama" porque o PATH do processo da sessão era anterior ao do Ollama. Com o PATH atual de User e Machine, deu 13 OK. Num terminal novo do operador, isso não acontece.
2. **D2, `sqlplus.exe` fora do PATH:** ele fica em `C:\app\oracle\client\instantclient_23_26\` e não está no PATH de User nem de Machine. A sessão usou o caminho completo. O roteiro não diz de onde vem o `sqlplus`.
3. **D3, VPN:** às 11:36 a 1521 não respondia, porque a VPN do MODELO não estava conectada. Às 11:52 respondeu.
4. **D4, comentário do backup:** o backup de hoje difere do de 2026-12-03 só num comentário ("Usu??rios" → "Usuarios"). A causa é o rollback de 2026-12-03, que reinstalou o v1 a partir do texto do repositório. A ferramenta compara sem comentários e deu IGUAIS.
5. **D5, stdout da Web vazio:** o banner do Streamlit ficou no buffer e se perdeu na parada forçada. "Sem Network URL" fica sem prova nesta rodada; a prova do AJ8 é o listener único em 127.0.0.1.
6. **D6, aviso acima do título:** o responsável abriu a página e o log registrou "Canal: WEB". A confirmação visual explícita de que o aviso aparece acima do título não foi registrada.
7. **D7, R5 (9b) não rodou:** o responsável ficou ausente, e a aprovação HITL é sempre humana. Também faltavam o aviso aos destinatários do SMTP e a revisão do Gemini que o plano exige antes do R5. O pedido da revisão está pronto. O 9b exige uma nova janela, com o v2 reinstalado (R2).
8. **D8, passo 3 fora do re-ensaio:** como o passo 3 não foi refeito, a conferência de processos do passo 6 deu 0 processos, e não "só os do passo 3".
9. **D9, AJ11:** o `sqlplus.exe` órfão de 30/11 foi encerrado com "pode". O processo pai dele, um `bash` da mesma hora, continua aberto.
10. **D10, prova do listener sem arquivo (C7, C2):** a saída do `Get-NetTCPConnection -State Listen -LocalPort 8501` foi vista pela sessão às 12:13 ("listeners 8501: 1", `127.0.0.1:8501`), mas não foi gravada. Com o D5, o AJ8 no ambiente real tem só a declaração da sessão; a configuração e os comandos estão conformes pela C7. No próximo R4/R5, a saída vai para arquivo (L102).

## Ajustes sugeridos (não aplicados aqui)

- **Roteiro, pré-requisito 5:** abrir um terminal novo antes do `pre_ambiente.ps1` (cobre o D1). Dizer de onde vem o `sqlplus.exe`, ou acrescentar ao `pre_ambiente.ps1` um item "sqlplus encontrado" (cobre o D2).
- **Roteiro, passos 9 e 9b:** subir a Web com `PYTHONUNBUFFERED=1` quando a saída for redirecionada, para que o banner fique na evidência (cobre o D5).
