# Ajustes do ensaio geral: entrada do plano `1.11-ensaio-geral-ajustes`

Nada desta lista foi corrigido neste plano. Cada ajuste indica o desvio de origem (`desvios.md`) e a natureza da mudança. Os ajustes de código (AJ8 a AJ10) tocam `app.py` e `src/main.py`, onde a regra de escrita do CLAUDE.md vale.

| # | Origem | Ajuste proposto | Natureza |
|---|---|---|---|
| AJ1 | D1 | Trocar `conn_modelo.sql` por `conn_startupadmin.sql` no `janela/pre/pre_checagem.sql`, ou por uma referência genérica ao script de conexão de cada conta, e nomear no roteiro os três scripts (STARTUPADMIN, STARTUP_DIAG, STARTUP_KILL) | doc/SQL de apoio |
| AJ2 | D7 | Passo 8 do roteiro: esperado "21 passed e 1 skipped (o teste que exige o v1)", e não "todos passed" | roteiro |
| AJ3 | D2, D4 | Pré-requisitos da janela: Ollama instalado, `qwen2.5:7b` baixado e porta 11434 só em loopback, conferidos na pré-checagem. Registrar o tempo do LLM em CPU (cerca de 5 min por resposta da CLI) | roteiro |
| AJ4 | D4 | Passo 9: a CLI sobe e termina antes de alguém usar a Web, porque o Ollama atende um pedido por vez. Dizer onde fica o aviso na Web (acima do título) | roteiro |
| AJ5 | D8 | Na seção do fechamento manual, registrar que um `ref.sql` antigo só leitura dá `SP2-0606` com "No such file or directory" (o pacote não é chamado) e que o -20004 só aparece com adulteração entre o `SPOOL OFF` e o `@ref.sql` (R4) | roteiro |
| AJ6 | D6 | Explicar a "janela própria" quando quem executa é a sessão principal: um processo `pwsh` filho por passo, com a 7c entre o 7 e o 8 | roteiro |
| AJ7 | D9 | Dizer como chamar os scripts a partir da pasta da rodada: copiar com o sha256 conferido na cópia, ou usar `@"caminho"` | roteiro |
| AJ8 | D5 | Subir a Web só em loopback (`streamlit run app.py --server.address 127.0.0.1`, ou `.streamlit/config.toml`). Até lá, o roteiro manda usar o parâmetro | segurança operacional; roteiro e config |
| AJ9 | D11 | Indicar o canal (CLI ou Web) na linha do aviso HABILITADO do `auditoria_oracle.log`, ou separar os logs | código (`app.py`, `src/main.py`) |
| AJ10 | D14 | Usar o modelo de embeddings da RAG de cache local (`HF_HUB_OFFLINE=1` depois do primeiro download, ou caminho local), sem chamada ao HF Hub em produção | código/config |
| AJ11 | D3 | Encerrar o `sqlplus.exe` órfão de 2026-11-30 (PID 47604) e incluir na pré-checagem a lista de `sqlplus.exe` locais | operacional |
| AJ12 | D10, D12 | Decidir se o kill de prova pelo agente (Web, HITL e alvo descartável) entra no roteiro como passo 9b. Se entrar: alvo pela janela A, conferência desde o t0 e aviso de que a notificação SMTP é enviada | roteiro (decisão do responsável) |
| AJ13 | D13 | Documentar o destino efetivo do `kill_approval.log` (`C:\AgentDBA\logs`) e o `data\logs\kill_approval.log` antigo, e conferir o `AGENTDBA_LOG_DIR` sem ler o `.env` (pela própria app, por exemplo) | doc/operacional |
