# Conferência C7: passos 1 a 7 do plano `1.11-ensaio-geral-ajustes` e evidência do re-ensaio (R4)

- **Quem:** subagente `seguranca`, modelo `claude-opus-5-5`, 2026-12-04. Só leitura; não conectei ao Oracle nem rodei pytest.
- **Escopo:** `git diff 1439077..d2b8ddd` (commits 131fe65, 547783d, 8c64726, 8c16a98, 25d04bb, 3fc28af e d2b8ddd), com os passos 4 e 5 incluídos por decisão do responsável, e a evidência do re-ensaio `reensaio/` (e809990).
- **Veredito:** **NÃO CONFORME (restrito)**. O código dos passos 1, 2, 3 e 7 e o `pre_ambiente.ps1` estão conformes. Antes do R5 há 2 correções: o texto de aborto do 9b (C1) e a evidência bruta do AJ8 (C2). Há também 1 residual novo que fica para o responsável (C3, PENDENTE APROVAÇÃO).

## 1. Veredito por ponto (fatos conferidos agora)

| Ponto | Veredito | Fato (`arquivo:linha`) |
|---|---|---|
| AJ8, config | conforme | `.streamlit/config.toml:5-10`: address 127.0.0.1, port 8501, headless, gatherUsageStats false. Não há `~/.streamlit/config.toml` global: a pasta do perfil só tem `credentials.toml` e `machine_id_v4` (ls, conteúdo não lido). |
| AJ8, comando | conforme | `app.py:6-7`, `docs/OPERACAO.md` §4 e `roteiro_janela.md` (passos 3, 9, 9b e Rollback 1) trazem `--server.address 127.0.0.1 --server.port 8501`. |
| AJ10, ordem | conforme | `app.py:9-24` e `src/main.py:2-16`: só stdlib antes de `os.environ[...] = "1"`. `rag_indexer.py:7-17`: o mesmo, antes do `langchain_community`. |
| AJ10, cache | conforme, fecha em falha | `rag_search.py:32-41` e `rag_indexer.py:45-55`: `snapshot_download(..., local_files_only=True)`; qualquer exceção vira `CacheEmbeddingsAusente` com texto fixo; `anonymized_telemetry=False` (`rag_search.py:69`, `rag_indexer.py:138`). |
| AJ10, teste | conforme | `tests/test_rag_offline.py:217-252`: controle positivo com TEST-NET-1, `hub_antes_da_entrada is False` (também depois do import do `AppTest`), `leituras_env_reais == 0` e `.env` fictício com `0`. Ele rodou: no `r7_pytest.txt:49-50`, os 32 skipped são todos `conftest.py:188` (sandbox), nenhum é do `test_busca_com_cache_sem_rede`. |
| AJ9 | conforme | `app.py:163` " Canal: WEB" e `src/main.py:156` " Canal: CLI", só no log; o `print` da tela não muda. |
| `pre_ambiente.ps1` | conforme (só leitura) | `:32-34`: conn_ só por `Test-Path`. `:54`: `ReadAllText` só no `config.toml`. Nenhuma gravação, `Stop-Process` ou conexão. `:22` executa o `ollama list` do PATH (ver D1 do resumo). |
| `ensaio_releitura.ps1` | conforme | `:70`: conta DIAG (`conn_startup_diag.sql`, só o texto do `@`). Não invoca o `sqlplus`. `:28` recusa sobrescrever; `:14` erro de .NET para. O trecho do cabeçalho copiado do B (`B_chama.sql:10-17`) não tem conexão. |
| Texto do 9b | **parcial** | `roteiro_janela.md:119`: SMTP real e destinatários de produção, HITL humano "nunca automática", alvo dedicado DIAG, pré-requisito do aviso. `:160-161`: sem rollback automático, D1, "na dúvida, contrato". **Falta o C1.** |
| Re-ensaio: AJ9 | sustentado | `reensaio/r2_janela/r4_cli_log.txt:1` "Canal: CLI"; `r4_web_log.txt:1` "Canal: WEB". |
| Re-ensaio: AJ10 (CLI) | sustentado | `r4_cli_log.txt:4` carrega o modelo do snapshot local na revisão fixa; nenhum "HF Hub" em `reensaio/` (Grep); `r4_cli_conexoes.txt:2-5` só `loopback:11434`, `EXTERNO: 0`. |
| Re-ensaio: AJ10 (Web) | não exercitado | `r4_web_log.txt` tem só a linha do aviso: não houve RAG pela Web no ambiente real. Cobertura só pelo `AppTest` do teste. |
| Re-ensaio: AJ8 | **não sustentado por arquivo** | Não há saída do `Get-NetTCPConnection -State Listen -LocalPort 8501` nem em `reensaio/` nem na pasta bruta `C:\AgentDBA\ensaio_geral_ajustes\1158_r2_janela\` (ls). O "um listener, em 127.0.0.1" está só na declaração de `resumo.md:12` e `GOVERNANCA_LOG.md:245`. `r4_web_stdout.txt` vazio (D5). A mesma linha 245 diz "sem 'Network URL'" e, adiante, "prova fraca". |

## 2. Achados

### C1 (média, texto de kill, corrigir antes do R5): o aborto do 9b não manda recusar a pendência no painel nem parar a Web

- **Onde:** `roteiro_janela.md:160`. A ação é "com a janela do alvo fechada (`exit`)". O texto não manda clicar em **🛑 Abortar** (`app.py:948-956`), que grava a recusa e limpa a `hitl_pendente`, nem parar a Web antes do `exit`.
- **Cenário:** o critério "o alvo mostrado no HITL não é o da janela A" dispara. O operador fecha a janela A. O cartão continua com **✅ Aprovar** ativo (`app.py:910-946`), apontando para uma sessão que **não** é a de prova. Um clique depois, ou outra aba, aprova o kill de uma sessão real. Fechar a janela A só protege o alvo certo, por `ALVO_AUSENTE`. A recusa também some da evidência do `kill_approval.log`.
- **Mesmo cenário com HITL atrasado:** o HITL não apareceu em 12 min, mas o pedido segue na fila do Ollama. O cartão aparece depois do aborto, com o gate ainda ligado. A linha `:161` ("voltam a subir sem o gate") não diz **quando**.
- **Mudança mínima:** na linha `:160`, antes do `exit`, nesta ordem:
  1. se houver cartão HITL, clicar **🛑 Abortar** no painel, o que registra a recusa;
  2. parar a Web (Ctrl+C) e conferir nenhum listener na 8501;
  3. só então fazer o `exit` na janela do alvo.
- **Teste** (`tests/test_roteiros_janela.py`): a linha 9b de aborto contém "Abortar` no painel" (ou o texto escolhido) e "parar a Web", e os dois vêm antes de "`exit`".
  - **Controle negativo:** falha no HEAD atual. A linha tem "**Abortar,**" só como verbo, então o teste tem de exigir o botão e o painel, não a palavra solta.
  - **Mutante:** tirar a frase ou trocar a ordem tem de sair DETECTADO.

### C2 (média, evidência): o AJ8 no ambiente real não tem arquivo bruto

- **Fato:** está descrito no último item da tabela da seção 1. O plano §6 ("O R4 prova o AJ8") e o §4, passo 1 ("resposta vazia é FALHA") pedem a saída do socket. Hoje, isso é atestação da sessão principal, sem arquivo.
- **Mudança mínima, no R5:**
  - salvar `Get-NetTCPConnection -State Listen -LocalPort 8501 | Select-Object LocalAddress, LocalPort, OwningProcess` num arquivo da rodada;
  - subir a Web com `PYTHONUNBUFFERED=1`, como o resumo já sugere;
  - conferir no stdout **a presença** de `http://127.0.0.1:8501` (controle positivo de que o banner foi capturado) e a ausência de "Network URL".
- **Teste estático no roteiro:** o passo 9 manda gravar essa saída no `j9_gate_ligado.txt`. Controle negativo: o texto atual não manda.
- **Também:** corrigir a contradição da linha 245 do `GOVERNANCA_LOG` (sessão principal).

### C3 (média, residual novo; PENDENTE APROVAÇÃO): loopback não fecha o DNS rebinding contra a Web com o gate ligado

- **Fato, no Streamlit 1.67.0 instalado:**
  - `server.allowedHosts` vem vazio por padrão (`streamlit/config.py:1151-1168`), e `is_host_allowed` devolve True com a lista vazia (`web/server/starlette/starlette_websocket.py:110-111`);
  - o WebSocket aceita quando o host do Origin é igual ao Host (`:184-186`).
- **Inferência, não testada:** uma página maliciosa aberta no navegador do operador, com DNS que passa a resolver para 127.0.0.1 (DNS rebinding), tem Origin igual ao Host. Ela abriria uma sessão própria, pediria um kill e clicaria em Aprovar com qualquer "aprovador". A notificação SMTP sairia, mas depois do kill. A proteção de rede local do navegador pode ou não bloquear isso; não verifiquei.
- **Agent API:** fica desligada por padrão (`config.py:1302-1323`), mas o `config.toml` não a fixa. Uma `STREAMLIT_SERVER_ENABLE_AGENT_API` no ambiente a ligaria, e o `pre_ambiente.ps1:61-63` só olha a `STREAMLIT_SERVER_ADDRESS`.
- **Proposta, que é do responsável:**
  - no `config.toml`, `allowedHosts = ["127.0.0.1", "localhost"]`, `enableCORS = true`, `enableXsrfProtection = true` e `enableAgentApi = false`;
  - no `pre_ambiente.ps1`, FALHA para **qualquer** `STREAMLIT_*` em Process, User e Machine.
- **Teste:** o `test_web_loopback.py` exige as 4 chaves; ele falha no HEAD (controle negativo), e o mutante sem `allowedHosts` sai DETECTADO.
- **Opcional:** carregar o `config.toml` e chamar `is_host_allowed("evil.example:8501")`, que tem de dar False, e `("127.0.0.1:8501")`, que tem de dar True. É API interna do pacote.
- **Antes de aceitar:** conferir no R5 que o navegador em `http://127.0.0.1:8501` continua funcionando.

## 3. Residuais (baixa ou informativo)

- **R-a:** o RAG da Web não foi exercitado no ambiente real (seção 1).
- **R-b:** o monitor do R4 tira uma amostra a cada 200 ms e só de TCP (`r4_monitor.ps1:20-29`). Ele não vê DNS nem UDP. O hook do teste cobre só o socket do Python, não código nativo. Isso é atenuado pelo `local_files_only=True` e pelo caminho do snapshot no log.
- **R-c:** o `pre_ambiente.ps1:45-47` olha o `HF_HOME` do processo ou o perfil. Não olha `HF_HUB_CACHE` nem um `HF_HOME` vindo do `.env`. A divergência fecha em falha (`CacheEmbeddingsAusente`).
- **R-d:** o `pre_ambiente.ps1:59` aceita `::1` no `config.toml`, mas o roteiro exige 127.0.0.1. A opção da linha de comando prevalece, e as duas são loopback.
- **R-e:** o teste dos conn_ (`test_roteiros_janela.py:1018-1036`) olha a linha que cita `conn_`. Um caminho indireto o evade; é evasão deliberada, residual aceito.
- **R-f:** loopback não autentica. Qualquer processo local, de qualquer usuário da estação, alcança a 8501 e o HITL. Isso já existia antes destes passos.
- **R-g:** o `@ref.sql` do bloco isolado é relativo: o `sqlplus` precisa abrir na pasta da rodada. Como a conta é DIAG, não há risco ao pacote. Que a DIAG não tem EXECUTE no PKG está no `resumo.md:10` ("grant só STARTUP_KILL"); é leitura da sessão principal, não verifiquei no banco (L7).

## 4. Decisões do responsável (PENDENTE APROVAÇÃO)

1. **C3:** fixar `allowedHosts`, CORS, XSRF e Agent API no `config.toml` e generalizar o item 6 do `pre_ambiente.ps1`, ou aceitar o residual de DNS rebinding durante o 9 e o 9b.
2. **R-f:** aceitar que o loopback, sem autenticação, é suficiente para a estação do operador.
3. **C1 e C2:** entram antes do R5, junto com a revisão do Gemini já pedida (`r5_pedido_revisao_gemini.md`).
