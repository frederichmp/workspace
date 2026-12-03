# Conferência do passo 2 (AJ10): embeddings só do cache local

- Quem conferiu: o subagente `seguranca` do Claude Code, com o modelo claude-opus-5-5. A conferência só leu arquivos e não rodou nenhum controle.
- Base: HEAD 131fe65 e o diff não commitado de `app.py`, `src/main.py`, `src/tools/rag_search.py`, `src/tools/rag_indexer.py`, `docs/OPERACAO.md` §5, `tests/test_rag_search_env.py` e `tests/test_rag_offline.py` (arquivo novo).
- Plano: `docs/plans/1.11-ensaio-geral-ajustes.md` §3.1 (linhas 50-59) e §4, passo 2 (linhas 118-158).

## Veredito: CONFORME

O diff cumpre o passo 2. O modelo não pode ser baixado: o código aceita só o caminho local da revisão fixa. A telemetria do Chroma foi desligada. A ordem no topo das três entradas está correta. Os resíduos abaixo não bloqueiam o commit. Os mutantes estão na seção 5.

## 1. Download, rede e telemetria

**Fatos verificados agora (arquivo:linha):**

- **Modelo pelo caminho local.** As duas funções são iguais:
  - `src/tools/rag_search.py:32-41` e `src/tools/rag_indexer.py:46-55` chamam `snapshot_download(repo_id=EMBEDDING_MODEL_REPO, revision=EMBEDDING_MODEL_REVISAO, local_files_only=True)`;
  - a revisão é um hash fixo (`rag_search.py:24`, `rag_indexer.py:38`);
  - qualquer exceção vira `CacheEmbeddingsAusente` com o texto fixo, `from None`, sem caminho na mensagem.
- **Quem usa esse caminho.** O `HuggingFaceEmbeddings` recebe o caminho local em `rag_search.py:57` e em `rag_indexer.py:124`. O nome do hub só aparece na mensagem do `print` (`rag_indexer.py:122`).
- **Falha fechada no indexador.** O `_caminho_modelo_local()` roda na linha 124, antes do `shutil.rmtree` da linha 129. Sem cache, o índice antigo não é apagado.
- **Falha fechada na busca.** A exceção é levantada antes de `_EMBEDDINGS_INSTANCE` receber valor (`rag_search.py:57`). A chamada seguinte tenta de novo e não fica com estado pela metade. Ao LLM vai só `"Erro CacheEmbeddingsAusente."` (`rag_search.py:135-151`).
- **Telemetria do Chroma desligada nos dois `Settings`.**
  - O `anonymized_telemetry=False` está em `rag_search.py:69` e em `rag_indexer.py:138`.
  - O `_env_file=None` foi mantido nos dois.
  - Precedência: o argumento explícito vence a variável `ANONYMIZED_TELEMETRY` do ambiente. Isso é o esperado pela documentação do pydantic-settings; não testei.
- **Streamlit:** o `gatherUsageStats = false` está em `.streamlit/config.toml:10`. Isso vem do AJ8 e não faz parte deste diff.
- **Saídas do pytest fornecidas:**
  - `p2/pytest_rag.txt`: "16 passed", sem skip. Os casos com cache rodaram, portanto o snapshot da revisão está no cache local desta estação.
  - `p2/pytest_suite.txt`: "1991 passed, 32 skipped".
  - `p2/controle_negativo.txt`: "FFFFFFFFF....F" e "10 failed, 4 passed". Os 4 testes que passaram no HEAD anterior são os `test_nenhum_caminho_absoluto` (por posição na linha de progresso). Isso é esperado: o código antigo também não tinha caminho absoluto.

**Inferências (não verificadas):**

- **Carga local sem acesso ao Hub.** Com um diretório local, o `sentence_transformers` e o `transformers` carregam sem chamar o Hub, mesmo sem `HF_HUB_OFFLINE`. A garantia central do AJ10 vem do `local_files_only=True` com o caminho local. As variáveis de ambiente são uma segunda camada.
- **ONNX padrão do Chroma.** A conclusão de que ele não é usado vem do plano, §3.1 (`langchain_community/vectorstores/chroma.py:128-131`). Não abri o pacote instalado. A busca real sob o hook cobre o caso na versão instalada.

## 2. Ordem no topo

**Fatos verificados:**

| Entrada | Imports da biblioteca padrão | Atribuições | Primeiro import de terceiros |
|---|---|---|---|
| `app.py` | 9-18 | 23-24 | 26 (`pandas`) |
| `src/main.py` | 2-10 | 15-16 | 18 (`dotenv`) |
| `src/tools/rag_indexer.py` | 7-11 | 16-17 | 21 (`langchain_community`) |

- O `src/__init__.py` está vazio (0 linhas), então `python -m src.main` não importa nada antes do topo.
- **O `.env` não muda o valor:** a carga usa `load_dotenv(..., override=False)` (`src/main.py:75`). O teste confere isso com o `.env` fictício (`env == ["1","1","1"]`, com sentinela) e com o `0` vindo do ambiente do filho (`tests/test_rag_offline.py:193,198-199,228`).
- **Hub importado antes da entrada:** o teste confere `hub_antes_da_entrada is False`, também depois do `import` do `AppTest` (`tests/test_rag_offline.py:131,137,226`).
- **Rerun do Streamlit:** a cada rerun, o topo do `app.py` roda de novo e força o mesmo `"1"`. O `os.environ` é compartilhado entre abas, mas o valor é sempre igual: não há corrida.
- **CLI e Web:** são processos distintos, cada um com o próprio ambiente.

**Resíduos (inferência, não bloqueiam):**

- **R-a. Script fora das três entradas.**
  - O `rag_search.py:183` tem um `__main__` sem o topo. O `src/tools/__init__.py:20` importa o `rag_search` por `import src.tools`.
  - Um script que use esses caminhos roda sem `HF_HUB_OFFLINE` forçado.
  - Mesmo assim, o modelo continua vindo só do caminho local (seção 1), então não há download do modelo.
  - Correção opcional: as mesmas duas linhas no topo do `rag_search.py`, ou remover o `__main__`. Fica com o responsável.
- **R-b. Bootstrap real do `streamlit run`.** Ele não é o do `AppTest`. O re-ensaio do plano (linha 157: log sem "HF Hub" e `Get-NetTCPConnection`) cobre esse caso.

## 3. Ataques ao teste novo (`tests/test_rag_offline.py`)

1. **O hook só vê sockets do Python.**
   - Ficam fora: o `ConnectEx` do Proactor (asyncio no Windows), as extensões em C ou Rust (`hf_xet`, núcleo do chromadb) e o DNS (`getaddrinfo` do urllib3, que roda antes do `connect`).
   - O caminho HTTP do `huggingface_hub` (httpx) e o do posthog (requests) passam por `connect` ou `create_connection` e são vistos (inferência).
   - É resíduo. Endurecimento opcional: o hook também registrar o `socket.getaddrinfo` de nome que não é loopback.
2. **A troca do `create_connection` é redundante para a biblioteca padrão.**
   - Mesmo sem ela, o `socket.create_connection` original chama o `sock.connect` vigiado. Esse `connect` levanta `RedeBloqueadaNoTeste`, que é um `OSError`, e a exceção é relançada.
   - Por isso, um mutante que tira só essa troca **sobrevive por equivalência** (inferência). Ele ficou fora do JSON e não é defeito.
3. **Alguns mutantes passam no teste dinâmico (inferência).**
   - O `local_files_only=False` e o `anonymized_telemetry` removido não são pegos pelo teste dinâmico:
     - com o `HF_HUB_OFFLINE=1` já forçado, o `snapshot_download` não sai para a rede;
     - o posthog envia numa thread de fundo, possivelmente depois da leitura de `DESTINOS`.
   - Quem os detecta é o teste AST 3 (`tests/test_rag_offline.py:297-320`). É o desenho em camadas do plano.
4. **O teste AST 2 só olha o nível do módulo** (`tests/test_rag_offline.py:256-284`).
   - Ele não pega um `import` de terceiros dentro de `try`/`if` antes da atribuição, nem um `os.environ["HF_HUB_OFFLINE"] = "0"` dentro de função.
   - O teste dinâmico pega o primeiro caso (`hf_offline_constante`), mas só para o `huggingface_hub`.
   - Endurecimento opcional: um grep que exija exatamente uma ocorrência de cada chave nos três arquivos e zero no resto do `src/`.
5. **Ambiente do filho.**
   - O teste tira os prefixos `ORACLE_`, `EMAIL_` e `GEMINI_` (`tests/test_rag_offline.py:36,194`). Nunca define `ORACLE_SANDBOX`.
   - O `.env` real fica protegido pelo `tests/_guarda_env.py`, e o teste confere `leituras_env_reais == 0`. Está conforme o CLAUDE.md.

## 4. Mudança mínima

Nenhuma é obrigatória para o commit. As opcionais são o R-a e os endurecimentos 3.1 e 3.4. Nenhuma delas toca `db/`, `registry/` ou privilégios.

## 5. Mutantes (a sessão principal grava os JSON e roda)

- **Contagem do `de`:** cada `de` aparece exatamente 1 vez no alvo. Conferi com `grep -c` sobre o working tree atual.
- **Fim de linha:** os alvos estão em CRLF. Por isso, todo `de` cabe numa linha só.
- **Testes por mutante:** `tests/test_rag_offline.py tests/test_rag_search_env.py`, com o comando padrão do CLAUDE.md, sem `ORACLE_SANDBOX`.
- **Detector esperado:** a coluna "Detector esperado" é inferência. O resultado do controle decide.

### 5.1 Alvo `tests/test_rag_offline.py` (hook desligado)

```json
[
 {"nome": "M_HOOK_NADA_TROCADO", "de": "socket.socket.connect = _connect_vigiado", "para": "_connect_vigiado, _connect_ex_vigiado, _create_connection_vigiado = _connect, _connect_ex, _create_connection; socket.socket.connect = _connect_vigiado"},
 {"nome": "M_HOOK_SEM_CONNECT", "de": "socket.socket.connect = _connect_vigiado", "para": "socket.socket.connect = _connect"},
 {"nome": "M_HOOK_FILHO_COM_S", "de": "[sys.executable, \"-c\", _FILHO", "para": "[sys.executable, \"-S\", \"-c\", _FILHO"},
 {"nome": "M_HOOK_FILHO_COM_I", "de": "[sys.executable, \"-c\", _FILHO", "para": "[sys.executable, \"-I\", \"-c\", _FILHO"},
 {"nome": "M_HOOK_FORA_DO_PYTHONPATH", "de": "env[\"PYTHONPATH\"] = str(sc)", "para": "env[\"PYTHONPATH\"] = str(tmp_path)"}
]
```

- **Detector esperado:** os 4 testes dinâmicos (`test_busca_com_cache_sem_rede[cli|web]` e `test_cache_ausente_da_excecao_fixa_sem_download[cli|web]`).
  - Nos três primeiros mutantes, o `controle` não é `BLOQUEADA` (linha 221).
  - Nos outros, o `sitecustomize` é `None` (linha 219).
- **Efeito colateral do `M_HOOK_NADA_TROCADO` e do `M_HOOK_SEM_CONNECT`:**
  - há tentativas TCP reais a `192.0.2.1:443`, com timeout de 1 s. É a faixa TEST-NET-1, não roteável;
  - na Web, o DNS de `NAO_CONFIGURADO` pode sair para o resolvedor;
  - não há chamada ao HF, porque o topo mantém o offline.

### 5.2 Alvo `app.py`

```json
[
 {"nome": "M_APP_HF_APOS_TERCEIROS", "de": "os.environ[\"HF_HUB_OFFLINE\"] = \"1\"", "para": "import huggingface_hub; os.environ[\"HF_HUB_OFFLINE\"] = \"1\""},
 {"nome": "M_APP_TRANSFORMERS_APOS_TERCEIROS", "de": "os.environ[\"TRANSFORMERS_OFFLINE\"] = \"1\"", "para": "import pandas; os.environ[\"TRANSFORMERS_OFFLINE\"] = \"1\""},
 {"nome": "M_APP_HF_SETDEFAULT", "de": "os.environ[\"HF_HUB_OFFLINE\"] = \"1\"", "para": "os.environ.setdefault(\"HF_HUB_OFFLINE\", \"1\")"},
 {"nome": "M_APP_TRANSFORMERS_SETDEFAULT", "de": "os.environ[\"TRANSFORMERS_OFFLINE\"] = \"1\"", "para": "os.environ.setdefault(\"TRANSFORMERS_OFFLINE\", \"1\")"}
]
```

- **Detector esperado:** o teste AST `test_offline_forcado_antes_do_primeiro_import_de_terceiros[app.py]`, nos 4 mutantes.
- **Detecção também pelos testes dinâmicos `[web]`:**
  - `M_APP_HF_APOS_TERCEIROS`: `hf_offline_constante` vira False;
  - `M_APP_HF_SETDEFAULT`: `env[0]` vira `"0"`;
  - `M_APP_TRANSFORMERS_SETDEFAULT`: `env[1]` vira `"0"`.

### 5.3 Alvo `src/main.py`

```json
[
 {"nome": "M_MAIN_HF_APOS_TERCEIROS", "de": "os.environ[\"HF_HUB_OFFLINE\"] = \"1\"", "para": "import huggingface_hub; os.environ[\"HF_HUB_OFFLINE\"] = \"1\""},
 {"nome": "M_MAIN_TRANSFORMERS_APOS_TERCEIROS", "de": "os.environ[\"TRANSFORMERS_OFFLINE\"] = \"1\"", "para": "import dotenv; os.environ[\"TRANSFORMERS_OFFLINE\"] = \"1\""},
 {"nome": "M_MAIN_HF_SETDEFAULT", "de": "os.environ[\"HF_HUB_OFFLINE\"] = \"1\"", "para": "os.environ.setdefault(\"HF_HUB_OFFLINE\", \"1\")"},
 {"nome": "M_MAIN_TRANSFORMERS_SETDEFAULT", "de": "os.environ[\"TRANSFORMERS_OFFLINE\"] = \"1\"", "para": "os.environ.setdefault(\"TRANSFORMERS_OFFLINE\", \"1\")"}
]
```

- **Detector esperado:** o teste AST `[main.py]`, nos 4 mutantes.
- **Detecção também pelos testes dinâmicos:**
  - nos mutantes de `HF` e nos de `setdefault`, pelos `[cli]`;
  - nos `[web]` também, se o `app.py` importar o `main` antes de chegar ao `huggingface_hub`. Isso é inferência; não verifiquei.

### 5.4 Alvo `src/tools/rag_indexer.py`

```json
[
 {"nome": "M_IDX_HF_APOS_TERCEIROS", "de": "os.environ[\"HF_HUB_OFFLINE\"] = \"1\"", "para": "import huggingface_hub; os.environ[\"HF_HUB_OFFLINE\"] = \"1\""},
 {"nome": "M_IDX_TRANSFORMERS_APOS_TERCEIROS", "de": "os.environ[\"TRANSFORMERS_OFFLINE\"] = \"1\"", "para": "import langchain_community; os.environ[\"TRANSFORMERS_OFFLINE\"] = \"1\""},
 {"nome": "M_IDX_HF_SETDEFAULT", "de": "os.environ[\"HF_HUB_OFFLINE\"] = \"1\"", "para": "os.environ.setdefault(\"HF_HUB_OFFLINE\", \"1\")"},
 {"nome": "M_IDX_TRANSFORMERS_SETDEFAULT", "de": "os.environ[\"TRANSFORMERS_OFFLINE\"] = \"1\"", "para": "os.environ.setdefault(\"TRANSFORMERS_OFFLINE\", \"1\")"},
 {"nome": "M_IDX_MODEL_NAME_HUB", "de": "HuggingFaceEmbeddings(model_name=_caminho_modelo_local())", "para": "HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_REPO)"},
 {"nome": "M_IDX_LOCAL_FILES_ONLY_FALSE", "de": "local_files_only=True", "para": "local_files_only=False"},
 {"nome": "M_IDX_SEM_ANONYMIZED_TELEMETRY", "de": ", anonymized_telemetry=False)", "para": ")"},
 {"nome": "M_IDX_FALLBACK_HUB", "de": "raise CacheEmbeddingsAusente(TEXTO_CACHE_EMBEDDINGS_AUSENTE) from None", "para": "return EMBEDDING_MODEL_REPO"}
]
```

- **Detector esperado:**
  - nos 4 primeiros, só o teste AST `[rag_indexer.py]`. O filho importa o `main` antes, então o ambiente já está em `"1"`;
  - nos 3 seguintes, o teste AST 3 `[rag_indexer.py]`;
  - no `FALLBACK`, o teste dinâmico `vazio`: `excecao` traz `SEM_EXCECAO`, nas linhas 161 e 250.

### 5.5 Alvo `src/tools/rag_search.py`

```json
[
 {"nome": "M_RS_MODEL_NAME_HUB", "de": "HuggingFaceEmbeddings(model_name=_caminho_modelo_local())", "para": "HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_REPO)"},
 {"nome": "M_RS_MODEL_NAME_ORIGINAL", "de": "HuggingFaceEmbeddings(model_name=_caminho_modelo_local())", "para": "HuggingFaceEmbeddings(model_name=\"all-MiniLM-L6-v2\")"},
 {"nome": "M_RS_LOCAL_FILES_ONLY_FALSE", "de": "local_files_only=True", "para": "local_files_only=False"},
 {"nome": "M_RS_SEM_ANONYMIZED_TELEMETRY", "de": ", anonymized_telemetry=False)", "para": ")"},
 {"nome": "M_RS_TELEMETRY_TRUE", "de": ", anonymized_telemetry=False)", "para": ", anonymized_telemetry=True)"},
 {"nome": "M_RS_REVISAO_MAIN", "de": "revision=EMBEDDING_MODEL_REVISAO, local_files_only=True", "para": "revision=\"main\", local_files_only=True"},
 {"nome": "M_RS_FALLBACK_HUB", "de": "raise CacheEmbeddingsAusente(TEXTO_CACHE_EMBEDDINGS_AUSENTE) from None", "para": "return EMBEDDING_MODEL_REPO"}
]
```

- **Detector esperado:**
  - nos mutantes de `MODEL_NAME`, `LOCAL_FILES_ONLY`, `TELEMETRY` e `REVISAO`, o teste AST 3 `[rag_search.py]`. Os de `MODEL_NAME` devem cair também no teste dinâmico `vazio` (`busca` diferente de `"Erro CacheEmbeddingsAusente."`), o que é inferência;
  - no `FALLBACK`, os testes dinâmicos `vazio` (`excecao`).

### 5.6 Leitura do resultado

- Todo mutante precisa sair DETECTADO. Se algum sair PASSOU, trate como achado: não mude o teste para matá-lo sem passar pelo `seguranca`.
- O mutante equivalente da seção 3.2 não está no JSON.

## 6. Decisões do responsável (PENDENTE APROVAÇÃO)

- **Resíduos a aceitar:**
  - R-a: o `rag_search.py` como script ou via `import src.tools`, sem o offline forçado. O modelo continua só local;
  - 3.1: o hook não vê sockets de C, Rust ou Proactor, nem o DNS.
- **Endurecimentos opcionais:** o 3.1 e o 3.4. Se forem aprovados, entram como passo próprio.
- **Revisão fixa `1110a243…`:** a escolha do hash é do plano, já aprovado. Não é hash do `registry/`.
- **O que esta tarefa não toca:** `db/ops_kill.sql`, privilégios e a lista de usuários protegidos.
