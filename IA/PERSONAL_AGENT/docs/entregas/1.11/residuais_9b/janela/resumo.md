# Janela no MODELO com o 9b (plano `1.11-residuais-9b`, passo 4), 2026-12-06

Executado pela sessão principal (claude-opus-5-5), com o responsável presente. O responsável fez o pedido e a aprovação HITL do 9b. As autorizações estão registradas literalmente no `GOVERNANCA_LOG.md`, antes de cada passo a que se aplicam:
- abertura e "pode" do ▶: 10:43 e 10:51;
- aviso do SMTP e `ORACLE_SANDBOX=1`: 10:51;
- "pode" do 9b: 11:58;
- "pode" do rollback: 12:07.

A evidência foi redigida (L57: usuário do Windows, organização, e-mail, máquina e nome do aprovador), com o loopback preservado (L103). As pastas brutas estão em `C:\AgentDBA\residuais_9b\` (`1044_j1_pre`, `1052_j2_janela`, `1105_j5_alvo`).

## Veredito por rodada

| # | O que | Resultado | Evidência |
|---|---|---|---|
| J1 | `pre_ambiente.ps1` e `pre_checagem.sql` como STARTUP_DIAG | **Passou.** `pre_ambiente.ps1`: 14 OK, inclusive o item novo do C3 (nenhuma `STREAMLIT_*`). `pre_checagem.sql`: rc=0, sem ORA-/SP2-; v1 VALID com 4 argumentos. Backup IGUAIS ao `rollback_ops_kill_v1.sql` (491 lexemas); os 4 sha256 iguais aos aprovados. Desvio DJ1 na 0.4 | `j1_pre/` |
| J2 | ▶: t0 e parte 2; conferências 4–5 | **Passou.** t0 `2026-12-06 10:52:29.459870`; rc=0; saída igual à do re-ensaio, com os horários normalizados (S1 sem parada, `DBA_ERRORS` vazio, VALID, 9 argumentos, grant só para STARTUP_KILL, `DBA_SOURCE` conferido) | `j2_janela/j2_*`, `j4_parte2.txt`, `t0.sql` |
| J3 | 6, 7, 7c e 8, num `pwsh` filho com as duas variáveis | **Passou.** 6 conferido (0 processos, perfil e `settings.json` limpos); 7 com `1 passed`; 7c com `T0 (t0.sql)` e uma tentativa ENCERRADA; 8 com `21 passed, 1 skipped` (o teste do v1) | `j6_*`, `j7_*`, `j8_*`, `j3_janela.ps1` |
| J4 | 9: CLI e depois Web com o gate | **Passou.** CLI: HABILITADO na tela, "Canal: CLI" no log, snapshot local sem "HF Hub", conexões só a `loopback:11434`, terminou sozinha (rc=0). Web: **um listener, em 127.0.0.1:8501**, do `python.exe` do `app.py`; "Canal: WEB" no log; banner **só com `URL: http://127.0.0.1:8501`**, sem "Network URL" (fecha o D5). **O responsável confirmou o aviso HABILITADO na página** (fecha o D6), Ollama Online e o 📧 Alertas HITL igual ao destinatário avisado | `j9_cli*`, `j9_listener_8501.txt`, `j9_web_*` |
| J4, C3 | Sonda do C3 no ambiente real (handshake WebSocket em `/_stcore/stream`) | **Passou.** `Host` `127.0.0.1:8501` e `localhost:8501` receberam `101 Switching Protocols`; `evil.example:8501` e `127.0.0.1.evil.example:8501` receberam **`403 Forbidden`**, e o stderr do Streamlit registra "Rejecting WebSocket connection with disallowed Origin or Host header" para os dois | `j9_sonda_c3.txt`, `j4_sonda_c3.ps1`, `j9_web_stderr.txt` |
| J5 | 9b, kill de prova pela Web | **Passou (D1: sucesso).** Alvo STARTUP_DIAG dedicado (1/307/932, logon 11:05:55) em pasta nova e local, `defs.sql` com 7 linhas; o alvo foi conferido vivo às 11:59. O responsável pediu e aprovou (aprovação às 12:02:59). Conferências: (1) banner ✅ ENCERRADA, com "Notificação SMTP: E-mail enviado com sucesso", e o e-mail recebido; (2) `ref` `c4fbdc5dc2be4bfd829dfb13e0eed5e1` pelo comando do roteiro, trio igual ao `defs.sql`, hora local 12:02:57; (3) gerador com `fase=RESULTADO`, ENCERRADA; auditoria pela `ref` com 1 linha ENCERRADA, `campos_divergentes` nulo, sessão ausente, conclusão **ENCERRADA**; (4) `conferencia_janela.sql` com `T0 (t0.sql)`, pacote VALID e a última tentativa com a mesma `ref` e o trio, ENCERRADA; (5) `ORA-03113` no alvo (sessão 307, serial 932); (6) `exit` | `j9b_*`, `j5_alvo/` |
| J6 | Rollback 1 → 2 → 3 e a conferência do t0 depois do DDL | **Passou.** (1) Web parada, sem listener na 8501, 0 processos, gate ausente no perfil, no shell e nos `settings.json`; (2) `jrb_conferencia_janela.txt` com 18 tentativas e `T0 (t0.sql)`, sem tocar o `j7_` nem os `j9b_`; (3) rollback com rc=0, sem ORA-, saída igual à do re-ensaio; v1 VALID, 4 argumentos, `DBA_ERRORS` 0, grant só para STARTUP_KILL, nenhuma sessão STARTUP_DIAG. **Depois do DDL, a conferência lista as mesmas 18 tentativas, linha a linha** | `jrb_*`, `jr_rollback.txt` |
| J7 | Estado final e pytest sem conexão | **Passou.** PKG v1; nenhum processo da CLI ou da Web, nenhum `sqlplus.exe`, nenhum listener na 8501; `OPS_KILL_PKG_VERSAO` e `ORACLE_SANDBOX` ausentes em User, Machine e no shell; `2075 passed, 32 skipped` (igual ao baseline) | `j7_estado_final.txt`, `j7_pytest.txt` |

## Tempos

| Trecho | Início | Fim | Duração |
|---|---|---|---|
| J1, pré-checagem do banco | 10:44:48 | 10:44:59 | 11 s |
| ▶ (t0) até o fim da parte 2 | 10:52:29 | 10:52:31 | 2 s |
| J3 (6, 7, 7c e 8) | 10:53:13 | 10:54:00 | 47 s |
| **▶ → ■** (■ = fim da 7c) | 10:52:29 | 10:53:23 | **54 s** (limite 30 min) |
| J4, CLI | 10:54:25 | 11:03:11 | 8 min 46 s (o qwen2.5:7b roda na CPU) |
| 9b: do primeiro acionamento do agente à aprovação | 12:01:51 | 12:02:59 | 1 min 8 s (prazo do cartão: 12 min) |
| 9b: conferências (2) a (6) | 12:04 | 12:05:42 | cerca de 2 min |
| Rollback, passo 3 | 12:07:58 | 12:08:00 | 2 s |

Entre 11:06 e 12:01, a espera pela confirmação do responsável (D6) e pelo "pode" do 9b. Esse tempo não entra nos limites.

## Desvios

1. **DJ1, checagem 0.4 com 1 linha:** a consulta deu `1 STARTUP_DIAG`, contra "no rows" no re-ensaio. A investigação (`j1_04_investigacao.txt`, só leitura) mostrou que as 15 linhas são as próprias consultas da pré-checagem, de 10:44, que citam `PKG_OPS_KILL` no texto. Nenhum outro programa chamou o pacote. A consulta, como o script já diz, é só indício e casa com o próprio texto.
2. **DJ2, `--server.headless true` na subida da Web:** a opção não está no comando do roteiro. Ela evita abrir o navegador e a pergunta de e-mail do Streamlit num processo oculto. Endereço e porta não mudam.
3. **DJ3, banner preso no redirecionamento:** com `PYTHONUNBUFFERED=1`, o stdout da Web continuou vazio enquanto ela rodava. O buffer é o do redirecionamento `>` do `pwsh`, não o do Python. O banner foi gravado ao parar primeiro o `python.exe` do `app.py`, porque assim o `pwsh` fecha o arquivo. Na parada forçada do `pwsh` (re-ensaio), ele se perdia.
4. **DJ4, alvo aberto pela sessão principal:** como manda o plano (J5), o alvo foi aberto por um controlador em segundo plano (`j5_alvo_controlador.ps1`), que repassou depois o `SELECT 1 FROM dual` e o `exit`. O roteiro diz "aberta pelo operador". A primeira tentativa falhou antes de abrir o SQL\*Plus, porque o `Start-Process` partiu o caminho com espaços; a pasta continuou vazia e foi reusada. Depois do ORA-03113, o `WHENEVER SQLERROR EXIT` deu ORA-03114 e rc=1, o que é esperado com a conexão perdida.
5. **DJ5, passo 3 fora da janela:** como no re-ensaio (D8), a CLI e a Web não subiram sem o gate antes do ▶. Por isso a conferência de processos do passo 6 deu 0.
6. **DJ6, CLI mais lenta:** 8 min 46 s, contra 4 min 49 s no re-ensaio; o modelo roda na CPU. Não afeta a janela, porque vem depois do ■.

## Ajustes sugeridos (não aplicados aqui)

- **Roteiro, passos 9 e 9b:** trocar o `PYTHONUNBUFFERED=1` pela instrução de parar o `python.exe` do `app.py` antes do `pwsh` quando a saída for redirecionada (DJ3). Outra opção é subir por `cmd /c` com o redirecionamento do próprio processo.
- **Roteiro, passo 9b:** dizer que o alvo pode ser aberto pela sessão principal em segundo plano, com o trio passado no chat (DJ4), como o plano já previa.
- **`pre_checagem.sql`, 0.4:** excluir do resultado o próprio texto da checagem (por exemplo, `sql_text NOT LIKE '%dba_dependencies%'`, ou filtrar pelo `module` da sessão). Muda texto aprovado: só com plano próprio.

## Pendentes com o responsável

- A trava de conta no código (R5-02, PENDENTE APROVAÇÃO), os residuais R1 a R4 do C3 e o D9 (o `bash` pai do `sqlplus` órfão de 30/11).
- Passo 5 do plano: fechamento, lições no PROCESSO §7 e C8 com `--base 896a32e`.
