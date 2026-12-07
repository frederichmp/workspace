# Regras de operação do PERSONAL_AGENT

Regras que o código não consegue garantir sozinho e que valem na estação do operador. Origem: R1 ampliada, fase 2
(`docs/plans/1.11-R1-ampliada.md` §9.8 e §9.9; `docs/entregas/1.11/r1_ampliada/fase2/decisao_c1.md` §4 e §8).

## 1. Coordenador local (porta 11434), residual R-d

O código só trata o coordenador como local quando o cliente aponta para `http://127.0.0.1:11434/v1` (ou `[::1]`),
criado pela fábrica `criar_cliente_coordenador_local()`, sem proxy de ambiente ou do sistema e sem seguir
redirecionamento (K5). Com o coordenador local, os dados do banco (sessões, SQL, planos) vão ao LLM. O que o código
não vê é para onde a porta 11434 leva. Por isso:

1. **O Ollama escuta só em loopback.** `OLLAMA_HOST` ausente ou `127.0.0.1`; nunca `0.0.0.0` nem IP de rede. No Docker,
   `-p 127.0.0.1:11434:11434`.
2. **Nenhum encaminhamento da 11434.** Sem `ssh -L` ou `-R`, sem `netsh interface portproxy`, sem túnel nem proxy
   reverso. Um encaminhamento em `127.0.0.1:11434` para outra máquina faria o tráfego com dados do banco sair da
   estação com o agente achando que é local.
   - Conferir: `netstat -ano | findstr :11434` mostra só `127.0.0.1` ou `[::1]` em LISTENING, pelo processo do Ollama;
   - `netsh interface portproxy show all` não lista a 11434.
3. **Proxy:** o cliente do coordenador local ignora `HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY` e o proxy do sistema
   (K5, `trust_env=False`). Isso não vale para os outros clientes HTTP do processo (o Gemini usa o proxy normalmente).
4. **Nome:** o coordenador usa o IP literal `127.0.0.1`, igual à sonda; o arquivo `hosts` e a resolução de `localhost`
   não mudam o destino.
5. **Variáveis:** nenhuma variável muda o destino do coordenador local (`OLLAMA_BASE_URL`, `OLLAMA_HOST` e
   `OPENAI_BASE_URL` não são lidos para isso).
6. Depois de mudar qualquer item acima, reiniciar a CLI ou a Web.

## 2. Encerramento de sessão (gate `OPS_KILL_PKG_VERSAO`)

- O encerramento de sessão só fica disponível com `OPS_KILL_PKG_VERSAO=2` **no ambiente da sessão** (shell), depois do
  `PKG_OPS_KILL` v2 instalado no banco. O gate não confirma a versão no banco (residual).
- No `.env`, a chave é **descartada** na carga, com aviso (D1). Definida no perfil do Windows, ela vale como ambiente:
  toda subida com o kill habilitado mostra o aviso "Encerramento de sessão HABILITADO nesta subida" (P4). Se o aviso
  aparecer sem intenção, remover a variável do perfil e reiniciar.
- Para desligar numa sessão: `OPS_KILL_PKG_VERSAO=0` (ou ausente) no shell antes de subir a CLI ou a Web.
- **Depois de atualizar o código, reiniciar a Web e a CLI.** A carga do `.env` roda uma vez por processo (o estado
  fica no processo) e não é refeita num rerun do Streamlit: um processo antigo mantém o que carregou, inclusive um
  `OPS_KILL_PKG_VERSAO` do `.env` anterior ao descarte (O2 do C7 da fase 2).

## 3. Residuais aceitos (plano 9.8.3)

- **R-b:** os textos ao LLM não citam `OPS_KILL_AUDIT`; a auditoria fica no banco e no log local.
- **R-c:** o retorno das ferramentas de SO leva o tipo da exceção (por exemplo, `FileNotFoundError`), o que revela a
  existência ou não do caminho; o texto e o caminho vão só ao log local (K3). O disco só aceita raiz de unidade local
  (D3); uma letra mapeada para rede pelo próprio usuário ainda é consultada.
- **R-d:** a seção 1 deste documento.

## 4. Subida da Web (só loopback, plano `1.11-ensaio-geral-ajustes`, AJ8)

- Comando, na raiz do projeto: `streamlit run app.py --server.address 127.0.0.1 --server.port 8501`. Abrir `http://127.0.0.1:8501` no navegador da própria estação.
- O `.streamlit/config.toml` versionado repete o endereço, a porta, `headless = true` e `gatherUsageStats = false`.
  O Streamlit lê esse arquivo da pasta onde o processo começa e, no 1.67, também da pasta do `app.py`; versões
  anteriores podem ler só o da pasta de início. A opção na linha de comando vale de qualquer forma e tem precedência
  sobre o arquivo e sobre `STREAMLIT_SERVER_ADDRESS`.
- `STREAMLIT_SERVER_ADDRESS` não pode estar definida no shell, em User nem em Machine.
- Contra DNS rebinding (plano `1.11-residuais-9b`, C3), o mesmo arquivo aceita no WebSocket só os Hosts `127.0.0.1` e
  `localhost` (`allowedHosts`), liga o CORS com as origens `http://127.0.0.1:8501` e `http://localhost:8501`, mantém o
  XSRF e desliga a API de agente. No 1.67 o CORS compara a origem só pelo nome, sem a porta, e aceita sempre também o
  IP interno e o externo da estação: a proteção contra rebinding é o `allowedHosts`, não o CORS. Abrir a Web por um
  desses dois endereços; outro nome que aponte para a estação é recusado.
  Essas opções só vêm do arquivo: suba da raiz do projeto, e nenhuma variável `STREAMLIT_*` pode estar definida (o
  `pre_ambiente.ps1` confere).
- Conferência: `Get-NetTCPConnection -State Listen -LocalPort 8501` mostra exatamente um listener, em `127.0.0.1`
  (vazio, mais de um, `0.0.0.0` ou `::` é falha), e a saída do Streamlit não traz "Network URL".

## 5. Modelo de embeddings da RAG (só do cache local, plano `1.11-ensaio-geral-ajustes`, AJ10)

- A RAG usa `sentence-transformers/all-MiniLM-L6-v2` na revisão fixa `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`,
  lida só do cache local do `huggingface_hub` (`HF_HOME` ou o padrão do pacote). A CLI, a Web e o indexador forçam
  `HF_HUB_OFFLINE=1` e `TRANSFORMERS_OFFLINE=1` no topo, antes de qualquer import de terceiros; um `0` no ambiente
  ou no `.env` não muda isso. Sem o snapshot, a busca falha com "cache do modelo de embeddings ausente; rode a
  preparação offline" e nada é baixado.
- **Preparação** (uma vez por estação, com rede, fora da execução da CLI e da Web): num `pwsh` próprio, fechado ao
  fim, só com o download e nenhum ponto de entrada do projeto:

  ```powershell
  $env:HF_HUB_OFFLINE = "0"
  python -c "from huggingface_hub import snapshot_download; snapshot_download('sentence-transformers/all-MiniLM-L6-v2', revision='1110a243fdf4706b3f48f1d95db1a4f5529b4d41')"
  exit
  ```

  O `HF_HUB_OFFLINE=0` vale só nesse processo. Equivalente pela linha de comando do pacote:
  `hf download sentence-transformers/all-MiniLM-L6-v2 --revision 1110a243fdf4706b3f48f1d95db1a4f5529b4d41`.
- A revisão só muda por plano próprio: a constante `EMBEDDING_MODEL_REVISAO` e esta seção mudam juntas, e a base
  vetorial é reindexada depois da nova preparação.

## 6. Log de aprovação de kill (plano `1.11-aj13-b7`, AJ13)

- **Destino:** é o que a linha de diagnóstico mostra a cada subida: `Log de aprovação de kill: <caminho> (origem: ...;
  arquivo existe: ...)`. Na CLI, ela sai no stderr. Na Web, sai na barra lateral. Nas duas, também sai como `INFO` no
  log de auditoria. O caminho é o mesmo que a gravação usa. A origem diz de onde ele vem:
  - `AGENTDBA_LOG_DIR`, quando a variável está definida e não é vazia;
  - `padrao do codigo`, quando ela está ausente ou vazia. O padrão é `C:\AgentDBA\logs\kill_approval.log`, fora de
    pasta sincronizada.
- **Alcance da variável:** um `AGENTDBA_LOG_DIR` no `.env` vale para a CLI e para a Web. Um definido só no shell vale
  só para os processos abertos daquele shell. A linha mostra o que vale no processo que subiu, sem ler o `.env`.
- **`data\logs\kill_approval.log`:**
  - é o destino antigo, de 2026-11-17, de antes do padrão fora do OneDrive;
  - o código atual não grava nele;
  - o `.gitignore` o ignora e a guarda dos testes (`tests/conftest.py`) acusa falha de governança se ele mudar;
  - não se apaga, porque é evidência.
- **Antes da janela:** subir a Web (§4) e conferir na barra lateral que o caminho e a origem são os esperados. O
  caption renderiza Markdown: num caminho com `\_`, `~` ou `$`, confira o valor no `INFO` do log de auditoria.
