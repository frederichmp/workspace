# Processo de tarefa e delegação (PERSONAL_AGENT)

Complementa o `CLAUDE.md`: lá ficam as regras; aqui, como cumpri-las. A sessão principal lê este documento antes de planejar ou delegar. Cada agente traz no corpo o que precisa sempre (o mapa do §2 e as lições do §7 que valem para ele) e lê aqui só o item citado no pedido; o `verificador` roda o §5 pelo script.

Revisado em 2026-11-18 (tarefas `processo-subagentes` e `revisao-subagentes-v2`). Mudança neste arquivo segue o processo normal: plano, commit e linha no `docs/GOVERNANCA_LOG.md`.

## 1. Ciclo da tarefa

| Etapa | Quem | Saída |
|---|---|---|
| 0. Abertura | sessão principal | `git status`; origem de todo diff não commitado; modelo da sessão conferido se a tarefa tocar o §2 |
| 1. Plano | sessão principal, em `/plan` | `docs/plans/<tarefa>.md` no modelo do §4; execução só depois da aprovação |
| 2. Decisão | `seguranca` | `docs/entregas/<tarefa>/decisao*.md`, quando a tarefa toca o §2 |
| 3. Execução | sessão principal (Opus) no §2; `mecanico` no resto, salvo passo pequeno (§3) | só os arquivos do plano; agentes em paralelo só com arquivos disjuntos |
| 4. Revisão | sessão principal | diff inteiro do subagente lido; classificação das mudanças em testes conferida |
| 5. Verificação | `verificador` | sequência do §5; saída em `docs/entregas/<tarefa>/` |
| 6. Commit | sessão principal | um por correção; `git diff` mostrado; caminhos explícitos; coautoria de todo modelo que escreveu |
| 7. Registro | sessão principal | linha no `docs/GOVERNANCA_LOG.md` (§6); lições novas no §7 |
| 8. Aceite | responsável | aceite ou recusa; `git push` só com autorização explícita |

Origem de diff não commitado (etapa 0): reflog, stash e as transcrições em `~/.claude/projects/<projeto>/*.jsonl` (chamadas Edit, Write e Bash, e o campo `model`). Sem origem confirmada, não construa sobre o diff e registre "origem desconhecida".

Tarefa só de leitura (revisão, diagnóstico, levantamento) pula as etapas 1, 6 e 7: saída curta no chat, longa em `docs/entregas/<tarefa>/` (não rastreada). Qualquer outra gravação no repositório volta ao `/plan`.

Revisão do coordenador (etapa 1): plano que altera o MODELO vai ao coordenador **antes** da aprovação; os demais, ele revisa depois da execução. Regra em `docs/PROTOCOLO.md`.

## 2. Mapa de código de segurança

Produção nestas áreas só é escrita por Opus (sessão principal), que confere o próprio modelo antes de começar. O `mecanico` só a edita com a autorização literal do responsável citada no pedido. A exceção é a fiação do guarda (`.claude/**`, `tools/guarda_agentes.py`): nenhum subagente a grava, nem com autorização literal. O guarda bloqueia essa gravação (R5, §3), conforme a decisão do responsável de 2026-11-19 (`docs/plans/guarda-r4-r5.md`). Testes dessas áreas podem ser do `mecanico`, com revisão da sessão principal.

| Área | Onde |
|---|---|
| Kill e auditoria | `src/tools/oracle_dba.py`: validação (`validar_parametros_kill`), consulta DIAG (`consultar_alvo_sessao_diag`), conta KILL (`matar_sessao_oracle`), identidade e hash (`CAMPOS_IDENTIDADE_ALVO`, `calcular_hash_identidade`, `executar_kill_verificado`), TTL (`APROVACAO_TTL_SEGUNDOS`, `_aprovacao_expirada`), log de aprovação (lock, fsync, `registrar_log_aprovacao_kill`, `reconciliar_intencoes_orfas`), decisão (`registrar_decisao_kill`, `preparar_intervencao_kill`, `conduzir_kill_hitl`) e `USUARIOS_PROTEGIDOS` |
| Saída ao LLM e coordenador | `src/tools/oracle_dba.py`: lista de permissão (`CLASSIFICACAO_FERRAMENTAS`, `ferramenta_liberada_nuvem`), catálogo (`ferramentas_do_coordenador`), gate do kill (`kill_habilitado`), cliente local (`criar_cliente_coordenador_local`, `coordenador_e_local`) e trava de histórico (`historico_tem_dado_do_banco`); retorno ao LLM de `src/tools/os_tools.py` e `src/tools/rag_search.py` |
| Pacote no banco | `db/ops_kill.sql` (`PKG_OPS_KILL`, `c_protegidos`, grants): só em tarefa própria, com commit "PENDENTE APROVAÇÃO" |
| Pontos de entrada | topo de `app.py` e de `src/main.py` (carga única do `.env`, descarte de `ORACLE_SANDBOX` e de `OPS_KILL_PKG_VERSAO`, aviso de kill habilitado); painel e decisão HITL nas duas interfaces (`processar_decisao_hitl` na Web) |
| Guard dos testes | `tests/conftest.py`: `ORACLE_SANDBOX_DO_OPERADOR`, `CHAVES_ENV_SANDBOX`, `guard_oracle_sandbox`, `pytest_sessionfinish`, `isolar_log_aprovacao` |
| Execução de scripts | `src/tools/executor.py` (tokenização, tipo real do SQL, hash, conta READ ou MUT), `src/tools/registry.py`, `registry/*.yaml`, `tools/verificar_registro.py` |
| Verificação, controle e guarda | `tools/verificacao_padrao.py` (passos 0 a 3 do §5), `tools/controle_mutacao.py` (controle de mutação) e `tools/guarda_agentes.py` (hook dos subagentes) |
| Contas e chaves | `.env.example` (só nomes, nunca valores) |
| Definição dos agentes e hooks | `.claude/agents/*.md` (modelo, ferramentas, `maxTurns`, hook do guarda) e `.claude/settings*.json`. É a fiação do guarda: nenhum subagente grava aqui (R5) |

Mudou o mapa? Atualize também a lista do `.claude/agents/mecanico.md`, o que só Opus faz, porque o arquivo é da fiação.

## 3. Delegação

| Agente | Modelo e effort | Usar para | Não usar para | Grava em |
|---|---|---|---|---|
| `mecanico` | sonnet, high; medium em passo só de documentação | passo já decidido: testes sem conexão, refatoração, documentação | decidir; produção do §2 sem autorização literal; passo pequeno | só os arquivos do pedido; não commita |
| `seguranca` | opus, xhigh em decisão nova; high em conferência de diff | decidir ou conferir algo do §2; revisar diff dessas áreas | implementar; leitura geral | `docs/entregas/<tarefa>/decisao*.md` e `conferencia*.md` |
| `verificador` | haiku, padrão | antes de commit ou aceite, com `tools/verificacao_padrao.py` | corrigir qualquer coisa | `docs/entregas/<tarefa>/`, não rastreado |

Effort diferente do padrão vai no parâmetro `effort` da chamada, por esta instrução.

As regras fixas (`.env`, `ORACLE_SANDBOX`, sem Oracle, sem commit, formato de retorno) já estão nas definições dos agentes e no `CLAUDE.md`, que eles recebem automaticamente. O pedido traz só o que é da tarefa:

```text
Tarefa: <id>, passo <n> de docs/plans/<tarefa>.md (ler §<x>).
Base: branch <b>, HEAD <hash>. Baseline: <P> passed, <S> skipped.
Arquivos permitidos: <lista>. Todo o resto fica fora.
Objetivo e critério de aceite: <1 a 3 linhas>.
Autorização especial: <texto literal do responsável | nenhuma>.
Saída: <docs/entregas/<tarefa>/<arquivo> | só o retorno>.
```

O pedido tem no máximo 1.000 caracteres: o que não couber vai no plano, citado por seção, e regra que já está no corpo do agente não se repete.

- **Passo pequeno** (até 3 edições em 1 ou 2 arquivos, sem rodar a suíte): a sessão principal faz direto, porque uma chamada de agente custa de 34 a 35 mil tokens só no 1º turno. O §2 continua só com Opus.
- **Tamanho da chamada:** uma por passo do plano e uma por controle ou mutação. O agente tem teto de chamadas de ferramenta (cerca de 30 no `mecanico`, 40 no `seguranca` e 15 no `verificador`) e, ao chegar nele, devolve o parcial; o que falta vira chamada nova.
- **Retorno** (incorporado do antigo `docs/PROTOCOLO.md`): a 1ª linha traz o status, e o detalhe fica em `docs/entregas/<tarefa>/`, nunca no retorno.

  | Agente | Status da 1ª linha | Teto |
  |---|---|---|
  | `mecanico` | `OK`, `PARE`, `ERRO`, `PARCIAL` | 1.200 caracteres |
  | `seguranca` | `CONFORME`, `NÃO CONFORME`, `PENDENTE`, `PARCIAL` | 1.500 caracteres |
  | `verificador` | `OK`, `FALHA`, `PARE`, `NÃO VERIFICADO` | 1.500 caracteres |
- **Travas no frontmatter:** o `maxTurns` (45 no `mecanico`, 60 no `seguranca`, 30 no `verificador`) corta a chamada e devolve a saída parcial; o que faltou vira chamada nova. O hook `tools/guarda_agentes.py` bloqueia, em todo agente:
  - git fora da lista de liberação, que só tem leitura (R1). A lista vale também para as opções (abreviação, `-O`, `-c` fora de `core.quotepath`, `i18n.logOutputEncoding` e `color.ui`) e barra configuração injetada pelo ambiente (`GIT_CONFIG_*`);
  - conteúdo do `.env` (R2);
  - `ORACLE_SANDBOX=1` em comando e, nas formas do grep 3.5, em qualquer arquivo que não seja documentação (`.md` e `.txt`) (R3);
  - gravação fora da pasta do perfil (R4), no `verificador` e no `seguranca`:
    - **onde gravam:** o `verificador` grava em `docs/entregas/`; o `seguranca`, só `decisao*.md` e `conferencia*.md` ali.
    - **pasta temporária:** os dois também gravam na pasta temporária (scratchpad), mas só pelo shell. A pasta temporária deixa de valer se contém a raiz do projeto.
    - **o que o guarda olha:** Write, Edit e, no Bash e no PowerShell (`guarda-r4-r5`), os destinos das formas comuns: redirecionamento; `tee`, `cp`, `mv`, `rm`, `mkdir`, `touch`, `sed -i`, `ln`, `tar -x`, `robocopy`, `xcopy`; e os cmdlets de conteúdo, item, cópia, remoção e arquivo, com aliases.
    - **variável e `cd`:** a variável vale só se foi atribuída com valor literal no começo do comando. O `cd` só conta com alvo literal.
    - **bloqueio por falha fechada:** destino que o guarda não resolve bloqueia. Comando não analisável também bloqueia: shell aninhado sem texto literal, `eval`, `iex`, `cmd /c`, `xargs` com gravação, splat, .NET que grava e aspas abertas.
  - gravação na fiação do guarda (R5), em todo perfil, por qualquer ferramenta:
    - em qualquer `.claude/` (o do projeto e o do usuário);
    - em `tools/guarda_agentes.py`;
    - no interpretador do hook: `sitecustomize.py`, `usercustomize.py`, `*.pth` em `site-packages`, executáveis `python`/`py` e as pastas `sys.prefix`.

    O guarda reconhece a fiação pelo nome, pelo caminho, pelo `realpath` e pelo ancestral em operação recursiva. Quando o destino não se resolve, o R5 também vale se o texto do comando citar a fiação. A leitura da fiação passa.

  Bloqueio volta como PARE. É guarda contra acidente, não sandbox (critério de 2026-11-23, `docs/plans/guarda-r4-r5.md` §5).

  **Residuais aceitos:**
  - gravação por interpretador (`python -c`, script);
  - programa que grava por opção própria fora da lista (N1);
  - no `mecanico`, destino não resolvido que não cita a fiação (N6);
  - as formas de evasão deliberada listadas nas conferências (`docs/entregas/guarda-r4-r5/conferencia_5b.md` a `conferencia_5e.md`).

  A detecção desses residuais é o `git status` e o hash da fiação (abaixo).

  **Formas que o guarda barra por falso positivo, com a alternativa:**
  - `$TEMP` no Bash: caminho literal;
  - `[IO.File]::Write*`: `Set-Content` ou `Out-File`;
  - destino com a variável do laço: gravar fora do laço;
  - no Git Bash, `robocopy /E`: `robocopy //E`, porque o Git Bash converte `/E` em `E:/`;
  - comando com `-Command -` ou `| bash`: texto literal em `-c`.

  **Sonda do `seguranca` que cita a fiação ou forma opaca:** é barrada, também no scratchpad, e o Write dele não grava fora de `decisao*`/`conferencia*`. Ele a descreve no arquivo da conferência, e a sessão principal a roda (L33).

  **Hash da fiação (N7):** antes e depois de cada delegação, a sessão principal grava o hash da fiação em `docs/entregas/<tarefa>/hash_fiacao_<antes|depois>.txt` e compara os dois. A fiação são os arquivos de `.claude/` do projeto, o `.claude/settings.local.json` (ignorado pelo git) e, no usuário, `~/.claude/agents/` e `~/.claude/settings*.json`. Diferença sem explicação é PARE, porque o `git status` não vê esses arquivos.

  ```bash
  find .claude ~/.claude/agents -type f 2>/dev/null | sort | xargs -r sha256sum; sha256sum ~/.claude/settings*.json 2>/dev/null
  ```

  Testado ao vivo em 2026-11-19 (`docs/entregas/ajuste-fino-subagentes/sondas.md`):
  - R1, R2 e R4 bloquearam, e o `git status` rodou;
  - hook que falha com código 1 bloqueia tanto com `onFailure: block` quanto com `|| exit 2`, cada um sozinho; os dois ficam no comando.

  Experimento com git que grava, ou que cite o `.env` ou o `dotenv`, também é bloqueado, mesmo num repositório de rascunho: o agente o descreve, e a sessão principal o roda.
- **SendMessage:** só para complemento curto do mesmo passo, com o agente abaixo do teto. Outra tarefa, outro passo ou agente perto do teto: agente novo.
- **`cd` na sessão principal:** no Bash da sessão principal, o `cd` persiste e muda o diretório de trabalho da sessão. Use caminho relativo à raiz ou `git -C`.
- **Paralelismo:** só com conjuntos de arquivos disjuntos; nunca dois agentes em `oracle_dba.py`, `main.py` ou `app.py`.
- **Conferência do retorno:** o ID do modelo veio; as contagens batem com o baseline; o diff inteiro foi lido; a classificação das mudanças em testes confere com o diff. O que o subagente afirma é afirmação a conferir; o modelo que ele informa se confirma na transcrição.
- **Retorno com PARE:** resolver com o responsável. Não redelegar a mesma coisa sem mudar o pedido.
- **Definições novas:** valem para o agente lançado depois da gravação. Em 2026-11-18, o 1º `verificador` depois da lista fechada de ferramentas teve 1º turno de 14,1 mil tokens, contra 34 a 35 mil antes. O `/agents` foi removido do Claude Code (2.1.327, 2026-11-19), e a confirmação passa a ser por evidência:
  1. YAML validado;
  2. modelo e 1º turno na transcrição, com `docs/entregas/revisao-subagentes-v2/medir_subagentes.py --desde <hora UTC>`;
  3. sonda do guarda, com um comando liberado e um bloqueado em chamadas separadas (L37).

  Para o `maxTurns`, use um agente temporário com limite baixo, como em `docs/entregas/aceite-subagentes/`.

## 4. Modelo de plano (`docs/plans/<tarefa>.md`)

1. **Contexto:** pedido do responsável, problema e achados da investigação (só leitura).
2. **Base:** branch, HEAD e baseline (passed e skipped).
3. **Arquivos:** por passo, com agente e modelo; disjuntos quando em paralelo.
4. **Passos:** o que muda, o teste que prova e o controle negativo (o teste novo deve falhar no código atual).
5. **Decisões do responsável:** pendentes e aprovadas, com data.
6. **Verificação:** comandos exatos, greps e contagem esperada. O `verificador` usa esta seção. Critério de campo opcional diz "quando presente", e o pedido ao `verificador` traz o valor esperado exato.
7. **GOVERNANCA_LOG:** linha prevista.
8. **Fora de escopo:** o que fica para item próprio.

## 5. Verificação padrão

Ordem: perfil, estado do git, pytest, greps. FALHA no passo 0 ou no 2: parar e informar, sem rodar de novo.

**Script.** Os passos 0 a 3 rodam com um comando, em primeiro plano e com timeout 600000:

```bash
python -I tools/verificacao_padrao.py --tarefa <t> --base <commit> --esperado <P>/<S> \
  [--previsto '<padrão>' ...] [--rotulo <r>] [--registry-pendente]
```

- **Saídas:** `docs/entregas/<t>/<rotulo>_*.txt` e `<rotulo>.md`. O script não sobrescreve: para rodar de novo, mude o `--rotulo`.
- **Código de saída:** 0 OK, 1 FALHA, 2 PARE ou NÃO VERIFICADO.
- **`--previsto`:** padrão fnmatch relativo ao projeto (`*` cruza `/`). A pasta da tarefa já entra como prevista.
- **`--registry-pendente`:** aceita mudança em `registry/` ou `db/` só se ela estiver commitada e todo commit trouxer "PENDENTE APROVAÇÃO".

Os comandos abaixo são a referência do script: mudou um, mude também o script e o `tests/test_verificacao_padrao.py`.

**Controle de mutação.** Um comando roda todas as mutações:

```bash
python -I tools/controle_mutacao.py --tarefa <t> --rotulo <r> --alvo <arquivo> --teste <arquivo de teste> \
  [--incluir <arquivo novo ou alterado> ...] --mutacoes-json docs/entregas/<t>/<r>.json
```

- **Como roda:** numa cópia `git archive HEAD` sem `.env`, mais os `--incluir`. O m0 (sem mutação) roda antes e precisa passar.
- **Cada mutação:** exatamente 1 substituição, com o fim de linha registrado; a saída vai para um arquivo próprio.
- **Código de saída:** 0 todas DETECTADAS, 1 alguma PASSOU (teste cego ou controle mal desenhado), 2 INVÁLIDA ou erro.
- **JSON de mutações:** grave com Write, porque o heredoc do Bash come a barra invertida.

**0. Perfil do Windows, só nomes** (PowerShell). Esperado: nenhuma linha. Com `override=False`, variável do perfil vence o `.env`.

```powershell
@((Get-Item 'HKCU:\Environment').Property) + @((Get-Item 'HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\Environment').Property) | Where-Object { $_ -match '^(ORACLE_|EMAIL_|GEMINI_|AGENTDBA_|SCRIPTS_)' }
```

**1. Estado do git.** Esperado: só os arquivos previstos no plano. Caminho fora do previsto, rastreado ou não, é FALHA; em `tests/`, `src/` ou na raiz do projeto, parar antes do pytest. A raiz do git é `Workspace/`; o `-- .` limita ao projeto.

```bash
git status --short -- .
```

**2. pytest sem conexão** (Git Bash). Esperado: 0 failed; skipped igual ao baseline; todo skip com o motivo "requer ambiente de sandbox autorizado (ORACLE_SANDBOX=1)". Skipped menor indica possível execução em sandbox. Erro ao importar o `oracledb` (DLL bloqueada pelo Controle de Aplicativo) significa "não verificado".

```bash
env -u ORACLE_SANDBOX PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -rs -p no:cacheprovider
```

Em PowerShell: `Remove-Item Env:ORACLE_SANDBOX -ErrorAction SilentlyContinue; $env:PYTHONDONTWRITEBYTECODE = '1'; python -m pytest -q -rs -p no:cacheprovider`.

**3. Greps de regressão.** O `git grep` só varre arquivos versionados, então o `.env` fica de fora. Conferidos em `11767be`.

```bash
# Esperado: nenhuma linha, salvo indicação no comentário.
git grep -n -E 'ORACLE_USER\b' -- 'src/*.py' app.py 'tools/*.py'                 # ORACLE_USER legado
git grep -n -i -E 'alter[[:space:]]+(system|session)' -- '*.py'                  # SQL de sessão no Python
git grep -n 'override=True' -- 'src/*.py' app.py 'tools/*.py'                    # recarga do .env
git grep -n -E 'load_dotenv\(' -- 'src/*.py' app.py                              # 2 linhas: app.py e src/main.py, override=False
git grep -n -E "setenv\(['\"]ORACLE_SANDBOX['\"], *['\"]1|environ\[['\"]ORACLE_SANDBOX['\"]\] *= *['\"]1" -- '*.py'         # código que liga o sandbox
git grep -n -i -E '(print|logger\.\w+)\(.*(passw|senha|pwd|secret|token|api_key)' -- '*.py'                                  # credencial em print ou log
git diff --stat <base> -- registry/ db/                                          # vazio, salvo plano com "PENDENTE APROVAÇÃO"
git ls-files | grep -E '(^|/)\.env$'                                             # .env versionado
```

**4. Isolamento do `.env`** (tarefas que mexem em carga de ambiente). Rodar em cópia sem o `.env` real, com `.env` fictício só de nomes-sentinela, nunca com `ORACLE_SANDBOX`. O controle negativo é a mesma cópia no commit anterior, que deve falhar.

```bash
R="$(git rev-parse --show-toplevel)"     # raiz do git (Workspace/)
git -C "$R" archive --format=tar -o "<tmp>/copia.tar" <commit> IA/PERSONAL_AGENT
mkdir -p "<tmp>/copia" && tar --force-local -xf "<tmp>/copia.tar" -C "<tmp>/copia"
```

Sem `--force-local`, o `tar` do Git Bash lê `C:` como host remoto. A forma `<commit>:IA/PERSONAL_AGENT` gerou arquivo vazio no Git Bash (2026-11-18); use o caminho como pathspec, como acima.

## 6. Registro no GOVERNANCA_LOG

Colunas: `Data | Commit | Autor | Arquivo / Item | Tipo de Alteração | Detalhe / Hash Anterior -> Hash Novo | Status`. Commit ainda sem hash: `ver commit "<mensagem>"`.

O "Detalhe" responde, nesta ordem:
1. O que mudou, com `arquivo:linha` reconferido.
2. Origem de diff que já estava no working tree, se houve.
3. Mudanças em testes: expectativas alteradas (com justificativa), só chamada, asserções acrescentadas e "nenhuma asserção removida ou enfraquecida" (ou a lista, com justificativa).
4. Controle negativo ou de mutação e o resultado.
5. `pytest -q`: passed e skipped, com o baseline.
6. Autoria por arquivo com o ID do modelo; quem revisou e quem commitou.
7. O que não foi feito ou verificado (sandbox, Oracle, pytest bloqueado).

Status usuais: aplicado; aguardando revisão; PENDENTE APROVAÇÃO; NÃO ACEITO; aceito.

## 7. Lições aprendidas

Curadas pela sessão principal ao fechar cada tarefa; entram no commit e não são escritas pelos agentes. Formato: o que houve → como evitar → como detectar.

- **L1. Sandbox indevido (2026-11-18 01:27; `264000f`, revertido em `20bdc82`).** Um teste de carga de `.env` fez `monkeypatch.delenv(raising=False)` sobre `ORACLE_SANDBOX` ausente, o que não registra restauração; um `delenv` posterior, com a variável já presente, registrou "1", e o teardown deixou `ORACLE_SANDBOX=1` no processo. 8 testes `sandbox_only` rodaram contra o MODELO, com 1 kill real de sessão descartável. → Teste nunca define `ORACLE_SANDBOX=1` no processo; variável de teste com outro nome. → Skipped abaixo do baseline (16 → 8).
- **L2. Diff sem origem (2026-11-17; `aa9a0a5`).** Um diff de segurança deixado sem commit por uma sessão principal em Sonnet (`patch_v2.py`) foi commitado por outra sessão como "sem registro de autoria"; ficou NÃO ACEITO e foi revertido. → Origem de todo diff pré-existente antes de construir sobre ele; modelo por arquivo no commit e no log; a sessão principal confere o próprio modelo antes do §2. → `git status` na abertura; campo `model` nas transcrições.
- **L3. Mutação sem efeito (2026-11-18; `350aee4`).** A primeira mutação de controle não aplicou a troca por causa de CRLF; foi descartada e refeita. → Conferir a contagem de substituições e o fim de linha da cópia. → Diff vazio entre original e mutante.
- **L4. pytest bloqueado (2026-11-18; B refeito).** A DLL do `oracledb` foi bloqueada pelo Controle de Aplicativo do Windows e o pytest não rodou. → Registrar "não verificado por pytest"; nunca declarar sucesso. → Erro de import do `oracledb` na coleta.
- **L5. `.env` pelo VS Code (2026-11-18; residual R-F2-2).** A extensão Python do VS Code carrega `python.envFile` (padrão `${workspaceFolder}/.env`) em testes e debug; `ORACLE_SANDBOX` do arquivo chegaria ao pytest como se viesse do shell. → pytest só pelo terminal, com `env -u ORACLE_SANDBOX`. → Skipped abaixo do baseline.
- **L6. Perfil do Windows vence o `.env` (2026-11-18).** Com `override=False`, variável do perfil prevalece sobre o arquivo. → §5, passo 0, depois de mudar o perfil e antes de testes, CLI e Web. → Nome com prefixo proibido no perfil.
- **L7. Fato de banco (2026-11-17; item 6, leituras 0.2b, 0.4 e 7.3).** Conclusões foram corrigidas várias vezes: concessão direta × herdada por papel; origem de cursores atribuída sem confirmação. → Fato de banco só com leitura fornecida pelo responsável e com a consulta exata registrada; separar "verificado" de "esperado pela documentação". → Conclusão sem a consulta que a sustenta.
- **L8. Rerun do Streamlit (2026-11-18; errata R1).** O registro afirmou "sem DIAG/KILL" no clique de aprovar, mas o rerun refaz 3 sondas e 2 conexões DIAG antes da decisão. → Antes de afirmar "não conecta", rastrear o rerun inteiro do `app.py` (uma thread por aba, `os.environ` compartilhado). → Contar conexões no teste Web sem trocar as coletas por no-op.
- **L9. Linhas envelhecem (recorrente).** `arquivo:linha` citado em plano e log muda a cada commit. → Reconferir antes de citar ou decidir. → Trecho citado que não bate com a linha.
- **L10. Raiz do git (estrutura).** A raiz é `Workspace/`: os diffs mostram `IA/PERSONAL_AGENT/...` e outros projetos aparecem como não rastreados. → `git add` com caminhos explícitos, nunca `-A` ou `.`. → `git diff --cached --stat` antes do commit.
- **L11. Frontmatter frágil (2026-11-18; `124e12c`).** As descrições de `mecanico` e `seguranca` tinham ": " sem aspas, YAML inválido num parser estrito; o Claude Code tolerava, mas YAML que não faz parse descarta o agente sem aviso. → Descrições entre aspas; validar com PyYAML. → Agente ausente em `/agents`.
- **L12. Não rastreado fora da lista (2026-11-18; verificação da tarefa `processo-subagentes`).** O `verificador`, ainda com a definição antiga, marcou o `git status` como OK listando um não rastreado fora da lista prevista (`docs/entregas/revisao_fases_1_2/revisao_adversarial_gemini.md`, criado às 12:28 fora da sessão). → Caminho fora do previsto, rastreado ou não, é FALHA no retorno; em `tests/`, `src/` ou na raiz, parar antes do pytest; a sessão principal confere a lista do retorno. → Comparar o `git status` da abertura com o do retorno.

- **L13. Produção que passa a ler o `.env` (2026-11-18; fase 3, `427adfc`).** Quando a entrada passou a chamar `dotenv_values`, as fixtures de fluxo, que só neutralizavam `load_dotenv`, teriam lido o `.env` real na primeira execução em processo. → Primeiro proteger as fixtures (stub da função + guarda em `dotenv.main.DotEnv.__init__`, que pega todo leitor, inclusive nomes ligados no import), depois editar a produção; o guarda fica no leitor, não na função, porque a produção sempre passa o caminho real. → `leituras_env_reais != []` no teardown.
- **L14. Variante de teste cega à mutação (2026-11-18; fase 3, D6.4b).** Na mutação "`ORACLE_SANDBOX_DO_OPERADOR = None` fixo", a variante parametrizada "ausente" passou, porque `None` coincide com ausente; só a variante "0" detectou. → Em todo controle de mutação, confirmar que **ao menos uma** variante falha e registrar as que passam por construção. → Linha "com mutação" com passed na tabela de controle.
- **L15. Regra de um item aplicada ao arquivo inteiro (2026-11-18; fase 3, X5 do `verificador`).** A regra "fictício sem `ORACLE_SANDBOX`" do D6.1 foi lida como regra para todo `test_carga_env_entrada.py`, que tem `ORACLE_SANDBOX=1` em fictício de subprocesso, como o CLAUDE.md permite. → No pedido ao `verificador`, citar o escopo de cada regra (item, arquivo) e a regra do CLAUDE.md que vale. → DIVERGE sem arquivo:linha da regra violada.

- **L16. grep do Git Bash não enxerga CR (2026-11-18; fase 4, passo 1).** A contagem de linhas terminadas em CR com `grep -c` deu 0 linhas só-LF num arquivo LF; a mutação foi escrita com CRLF, não se aplicou (0 substituições) e a cópia passou. → Medir fim de linha em bytes com Python e `assert` na contagem de substituições. → Contagem 0 ou diff vazio entre original e mutante (L3).
- **L17. Correção sugerida sem efeito (2026-11-18; fase 4, Achado 4).** A revisão sugeriu `Settings(env_file=None)`; o pydantic-settings ignora o kwarg em silêncio (`extra="ignore"`) e o Chroma continuava lendo `.env`. O argumento certo é `_env_file`. → Medir o efeito da correção sugerida antes de adotá-la e usar a forma sugerida como mutação de controle. → Kwarg aceito sem erro e contagem igual à de antes.
- **L18. Controle que passa (2026-11-18; fase 4, passos 1 e 4).** Remover só o `pop` de antes da carga passou, porque os teardowns já restauravam o estado; `fixturenames` passou sem `autouse`, porque uma fixture autouse dependia da guarda. → Controle que passa exige decidir se o controle está mal desenhado (reproduzir o estado do commit-base, removendo todo o mecanismo) ou se o teste é cego (L14); conferir dependências implícitas. → Linha "com mutação" com passed.
- **L19. Modo de plano pausa agentes (2026-11-18; fase 4, passo 0).** O `verificador` lançado em segundo plano parou quando a sessão entrou em `/plan` e voltou PARCIAL. → Lançar agentes depois da aprovação do plano, ou entrar em `/plan` sem agente rodando. → Retorno "pausado pelo modo de plano".
- **L20. Controle sem saída gravada (2026-11-18; fase 4, passo 4).** O `mecanico` não guardou as saídas do pytest das mutações; a reexecução deu 14 errors onde o retorno dizia 12. → Pedir arquivo de saída por controle e conferir antes do commit. → Contagem do retorno sem arquivo que a sustente.
- **L21. Merge antes das verificações do aceite condicional (2026-11-18; pós-fase 4).** O fast-forward `19f19f2 → 8810b6e` (20:10) foi feito antes das 3 verificações do aceite condicional e antes do registro do aceite. A árvore integrada era a testada (269/16 em `8810b6e` às 19:22, registrado só na transcrição), e o primeiro pytest pós-merge só rodou em `66a15d7`. → Sequência: verificações do aceite → registro do aceite → merge → pytest pós-merge; saída da suíte do commit a integrar gravada em `docs/entregas/`. → `main` à frente sem linha de aceite no GOVERNANCA_LOG; suíte citada sem arquivo que a sustente.
- **L22. Caminho de falha sem a variável do operador (2026-11-18; `registro_pos_merge`, T2).** O teste do `.env` ausente (`test_f4c2`) rodava sem `ORACLE_SANDBOX` no filho e só na CLI; "valor do shell preservado" nesse caminho ficou sem teste até o T2. → Em teste de caminho da carga do `.env` (ok, ausente, falha), cobrir também a variável já presente no ambiente (sentinela `"0"`) e as duas entradas. → Teste da carga sem `sandbox_shell` ou sem `[cli]` e `[web]`.
- **L23. Invariante só em comentário (2026-11-18; `registro_pos_merge`, T1).** "texto idêntico em app.py e src/main.py" (`app.py:37`) não tinha teste; a igualdade dependia da revisão do diff. → Invariante escrita em comentário vira teste ou entra no §5. → Comentário com "idêntico", "sempre" ou "nunca" sem teste que o cite.
- **L24. Custo concentrado em chamadas longas (2026-11-18; `revisao-subagentes-v2`).** 7 de 66 chamadas de subagente, todas com mais de 60 turnos, somaram 63% dos 146 M tokens de entrada: cada turno relê o contexto inteiro, e a suíte de cerca de 4,5 min levou a pytest em segundo plano com Monitor e `sleep`. → Uma chamada por passo e por controle, teto de chamadas no agente, pytest em primeiro plano com timeout 600000 e verificação pelo `tools/verificacao_padrao.py`. → `medir_subagentes.py`: chamada com mais de 40 turnos.
- **L25. Medição de transcrição (2026-11-18; `revisao-subagentes-v2`, errata A2, A3 e A7).** A revisão comparou horas UTC da transcrição (`Z`) com o git em −03:00, concluiu "o PROCESSO.md não é lido" olhando só as chamadas Read (as 10 chamadas o citavam por Bash) e estimou o custo fixo pela média de chamadas curtas. → Mesmo fuso antes de comparar; ausência só depois de conferir Read, Grep e Bash; custo fixo pelo 1º turno. → Horário sem fuso numa comparação; ausência afirmada com uma só ferramenta conferida.
- **L26. `cd` na sessão principal (2026-11-18; `revisao-subagentes-v2`, passo 2).** Um `cd docs/entregas/...` no Bash da sessão principal mudou o diretório de trabalho da sessão; o `seguranca`, lançado em seguida, recebeu a correção de caminho por SendMessage. → Na sessão principal, sem `cd`: caminho relativo à raiz ou `git -C`. → Aviso de diretório de trabalho mudado.
- **L27. Verificação que falha aberta (2026-11-18; `revisao-subagentes-v2`, conferência do `seguranca`).** A 1ª versão do script dava OK com o PowerShell saindo com código 0 e erro só no stderr, com a origem de uma renomeação descartada e com `--base` que virava opção do git (`--output=` gravava fora de `docs/entregas`). → Todo dado externo (código, stderr, argumento) passa por função pura testada que falha fechado; argumento repassado ao git é validado e resolvido (`rev-parse --verify --end-of-options`); uma mutação por guarda. → Conferência do `seguranca` antes do commit do script.
- **L28. Definição nova vale já (2026-11-18; `revisao-subagentes-v2`, verificação final).** O §3 mandava confirmar definição nova só no próximo chat, mas o `verificador` lançado depois da reescrita já usou a nova: 1º turno de 14,1 mil tokens, contra 34 a 35 mil, e retorno no formato novo. O "ainda com a definição antiga" da L12 não foi medido. → Medir o 1º turno da 1ª chamada depois da mudança, em vez de supor a definição antiga. → 1º turno diferente do histórico logo depois da mudança.
- **L29. Marcador procurado em texto livre (2026-11-19; `ajuste-fino-subagentes`, controle do `controle_mutacao`).** "FALHA DE GOVERNANCA" era procurado em qualquer lugar da saída e casava com a fonte do teste que o pytest imprime ao falhar; o `verificacao_padrao` (`d2ebec8`) tinha o mesmo defeito. → Marcador de saída só na forma exata do produtor, medida antes (linha inteira; prefixo do `pytest.exit`), e teste com o texto citado num teste que falha. → Mutação INVÁLIDA por "FALHA DE GOVERNANCA" com testes caídos.
- **L30. Timeout do subprocess no Windows (2026-11-19; `ajuste-fino-subagentes`, smoke).** O `subprocess.run(timeout=560)` matou só o processo de cima e esperou os filhos: a suíte rodou 43 min, e o resultado só saiu no fim. → `Popen` e `taskkill /F /T` no estouro (`_executar`). → Duração do pytest acima do timeout com "tempo excedido".
- **L31. Gravação por Bash e por Python no Windows (2026-11-19; `ajuste-fino-subagentes`).** O heredoc do Bash da ferramenta passou `\\` como `\` (JSON inválido), e o `Path.write_text` gravou CRLF (mutação de várias linhas com 0 ocorrências, L16). → Arquivo com barra invertida ou cujo fim de linha importa: Write, ou `write_bytes`; medir o CRLF depois. → "Invalid \escape", `SyntaxWarning` de escape, ou "aparece 0 vez(es)" com CRLF > 0.
- **L32. Corte de comentário que esconde código (2026-11-19; `ajuste-fino-subagentes`, conferência v2 do guarda).** O guarda tirava o `# ...` zerando as aspas a cada linha e sem tratar `\"`; um `git commit` depois de um `#` dentro de string passaria. → Na dúvida, não cortar: comentário com aspas ou crase fica, o estado das aspas segue entre linhas e a continuação de linha é juntada antes. → Mutação que restaura o corte ingênuo deve dar DETECTADA.
- **L33. Guarda limita o experimento do `seguranca` (2026-11-19; `ajuste-fino-subagentes`).** O guarda bloqueou o script de ataque do `seguranca` (R2, `load_dotenv()` no texto), e a conferência ficou "por leitura". → Experimento bloqueado vai descrito no arquivo de conferência, e a sessão principal o roda. → "não medido (bloqueado pelo guarda)" na conferência.
- **L34. Tipo de agente novo aparece com atraso (2026-11-19; `ajuste-fino-subagentes`, sondas).** Arquivo novo em `.claude/agents/` deu "Agent type not found" na hora; o tipo só apareceu depois de alguns segundos. A edição de agente existente vale na próxima chamada (L28). → Para sonda, esperar o aviso de tipo novo antes de chamar. → "Agent type ... not found".
- **L35. Carga da máquina e suíte (2026-11-19; `ajuste-fino-subagentes`, smoke).** A suíte, de 271 s, levou 2.619 s com um `seguranca` de 49 min em paralelo, e 1 teste de subprocesso estourou o limite dele. → Suíte inteira sozinha, sem agente pesado em paralelo. → Duração muito acima da habitual; TimeoutExpired em teste de subprocesso.
- **L36. Lista de liberação também nas opções (2026-11-19; `guarda-r1-r3`).** A 1ª lista do R1 olhava só o subcomando. Com abreviação (`--no-exclude`), `-c grep.fallbackToNoIndex`, `--attr-source`, `xargs git`, flags combinadas (`-qd`, `-wt`) e `GIT_CONFIG_*` no ambiente, o git ainda lia o `.env` ou gravava. → Liberar por subcomando e por opção (prefixo de 6+ caracteres, `-c` por chave, configuração pelo ambiente barrada); a sessão principal roda a sonda no repositório de rascunho. → Conferência com "passa no guarda e o git aceita".
- **L37. Guarda barra o comando inteiro (2026-11-19; `guarda-r1-r3`, sonda ao vivo).** Um comando liberado e um barrado juntos numa chamada fazem o guarda barrar tudo. → Sonda e verificação em chamadas separadas quando uma delas pode ser barrada. → Bloqueio de comando que tem parte liberada.
- **L38. `/agents` removido (2026-11-19; `aceite-subagentes`).** O aceite dependia de conferir os agentes com `/agents`, que a versão 2.1.327 não tem mais. → Conferir por evidência: YAML, modelo e 1º turno na transcrição, sonda do guarda e `maxTurns` por agente temporário (§3). → "The /agents wizard has been removed".
- **L39. Heredoc que cita comando barrado (2026-11-19; `aceite-subagentes`, sonda do `mecanico`).** O guarda leu o texto de um heredoc que citava `git add` e barrou o comando que só gravava um arquivo. → Arquivo cujo texto cita comando barrado: gravar com Write. → Bloqueio R1 ou R2 em comando que só grava arquivo.

- **L40. Conferência que não converge (2026-11-23; `guarda-r4-r5`, 5 rodadas).** Contra um analisador do que grava, cada conferência do `seguranca` achou uma família nova (D1 a D16, E1 a E15, F1 a F3, G1 e G2), cada vez mais deliberada (`builtin cd`, `C"D"PATH`, `$a,$b =`). → Antes de abrir a conferência de código de guarda, fixar no pedido o modelo de ameaça (acidente ou evasão) e o critério de CONFORME; a última rodada é estreita, só sobre o diff. → Achado que só aparece em quem procura contornar.
- **L41. Comparação de versões com módulo carregado de cópia (2026-11-23; `guarda-r4-r5`, não regressão).** O guarda antigo, carregado do scratchpad, calculou a `RAIZ` pelo próprio `__file__` e barrava toda gravação em `docs/entregas/`: os bloqueios novos ficaram mascarados (o commit `819311b` disse 1; eram 10). → Passar a raiz explícita aos dois lados (`decidir(..., raiz=<projeto>)`) e contar nos dois sentidos (novos e sumidos). → "Deixaram de existir" grande e sem explicação.
- **L42. Git Bash converte `/X` em caminho (2026-11-23; `guarda-r4-r5`, N29f, medido).** `robocopy /E a b` virou origem `E:\` e destino `a`; `/NJH` virou `C:/Program Files/Git/NJH`. → No Git Bash, opção de programa Windows com `//X`; o guarda bloqueia `/X` de uma barra no Bash. → "Parâmetro Inválido" com caminho `C:/Program Files/Git/...`.
- **L43. Regra de bloqueio medida contra as chamadas reais (2026-11-19/23; `guarda-r4-r5`).** O 1º desenho do R4 no shell barrava 7 chamadas reais do `seguranca` e 29 do `verificador` (prefixo estrito, `cd` antes da atribuição, varredura larga de variáveis). → Antes do commit de regra nova do guarda, reprocessar as chamadas dos subagentes nas transcrições e explicar cada bloqueio novo. → Bloqueio de comando que o agente já usou em trabalho normal.
- **L44. Correção de falso positivo que abre falha (2026-11-23; `guarda-r4-r5`, G1).** Para liberar `BashOutput` (O2), o verbo passou a contar só como palavra inteira, e `overwrite_file`, `remove_file` e `text_editor` ficaram liberados. → Ao estreitar um casamento, rodar velho contra novo e exigir zero BLOQ→LIB fora dos casos pretendidos. → BLOQ→LIB na comparação.
- **L45. Sonda do `seguranca` no scratchpad (2026-11-23; `guarda-r4-r5`, conferências 5b e 5d).** O Write do `seguranca` só grava `decisao*`/`conferencia*` em `docs/entregas/`, e o shell barra a sonda que cita a fiação ou forma opaca; a recomendação "grave com Write" (L39) não vale para ele. → Sonda que cita a fiação fica descrita na conferência e a sessão principal a roda; sonda pura de `gs.decidir` vai em `python -I -c`, sem gravar. → PARE do `seguranca` por R4 ou R5 ao gravar sonda.
- **L46. Gerador de mutação em arquivo CRLF (2026-11-23; `1.11-V2-item6`, passo 6).** O gerador leu o `oracle_dba.py` com `read_text`, que converte para LF, e as 5 mutações de várias linhas não casaram no alvo em CRLF: o controle deu ERRO ("'de' aparece 0 vez(es)"). O blob no git está em LF e a árvore de trabalho em CRLF, e a cópia da mutação usa a árvore (`--incluir`). → Ler o alvo com `newline=""`, converter os trechos escritos à mão para o fim de linha do alvo e conferir que cada `de` casa 1 vez antes de delegar; medir o diff do mutante sobre a árvore de trabalho (L16, L31). → "aparece 0 vez(es)" com CRLF > 0.
- **L47. `verificador` em segundo plano (2026-11-23; `1.11-V2-item6`, passos 6 e 8).** O `verificador` mandou os comandos longos para segundo plano, contra a regra do agente, e no passo 8 devolveu PARE sem ver o resultado. Os resultados usados foram os arquivos gravados pelo script ao terminar, conferidos pela sessão principal. → Conferir o resultado sempre no arquivo de saída (tabela completa, linha final do pytest com a duração, "Resultado:" do controle de mutação), nunca só pelo retorno. → Notificação "waiting on its own background work"; retorno sem a tabela.
- **L48. Versionar um `.py` muda o alcance dos greps (2026-11-23; `c03a966`).** O `medir_subagentes.py` entrou no git e o grep 3.6 do §5 passou a dar FALHA, um falso positivo em "tokens". A verificação padrão não foi rodada depois daquele commit, e a FALHA só apareceu na verificação do item 6. → Rodar a verificação padrão depois de qualquer commit que versione código, mesmo que seja só docs ou chore. → FALHA nova num grep sem mudança de código no diff.
- **L49. Sonda `test_*.py` em `docs/entregas/` entra na suíte (2026-11-24; `1.11-V2-item6`, correção, K1).** O `pytest.ini` não tem `testpaths`, e a suíte coletou as 9 sondas do PASSO 0 copiadas como `passo0/test_sonda_p0.py`: deu 1299 passed onde `tests/` tinha 1290. → Evidência de sonda em `docs/entregas/` não usa o padrão `test_*.py` (gravar como `.py.txt`). → passed acima do esperado sem teste novo; `pytest --collect-only -q | grep ^docs/`.
- **L50. Texto proibido copiado de uma decisão (2026-11-24; `1.11-V2-item6`, correção, C8).** O comentário de `RECUSAS_PKG_SEM_KILL` veio literal da `decisao_c1.md` e citava pelo nome o comando de encerramento do Oracle. O grep 3.2 deu FALHA só na verificação final, e nem a sessão principal nem a conferência do `seguranca` (C7) o pegaram (`946846d` corrigiu). → Rodar os greps 3.x do §5 sobre o diff antes de cada commit de código do §2, não só no C8; no pedido ao `seguranca`, lembrar que texto de decisão que vira código passa pelos greps. → FALHA 3.x só na verificação final.
- **L51. Subagente grava sobre arquivo da sessão principal (2026-11-24; `1.11-V2-item6`, correção, K4).** O `mecanico` sobrescreveu os JSONs de mutação da sessão principal (mesmo nome, `mut_k4_*.json`), perdendo o m22, e gravou 31 relatórios em `docs/entregas/1.11/` por causa de um `--tarefa` errado (o `1d2c752` dizia 36: errata no log de 2026-11-24). O guarda não detecta, porque o R4 não vale para o `mecanico` (N6); a detecção foi a conferência da sessão principal depois do retorno. → Nos arquivos da sessão principal, usar prefixo próprio; no pedido, a frase "não grave JSON nem relatório fora de `<pasta>`". → `git status` e listagem da pasta da tarefa depois de cada retorno, comparados com a lista anterior.
- **L52. Rodada anômala sem o nome da falha (2026-11-24; `1.11-V2-item6`, correção, K2).** Um pytest de um só arquivo levou 815 s com 1 falha. A reexecução deu 57 passed em 14 s, mas a causa ficou sem registro porque a 1ª rodada não tinha `-rf` nem saída em arquivo. → Todo pytest, mesmo exploratório, com `-rf` e saída gravada. → Duração fora do habitual sem FAILED registrado.
- **L53. `git status` filtrado esconde a escrita de subagente (2026-11-24; `1.11-V2-item6`, correção, K3).** Na conferência depois do retorno do K3 (11:11:48), o `git status` da sessão principal tinha um filtro que ocultava `docs/entregas/`, e os 13 controles próprios do `mecanico` em `correcao/` só apareceram pelo retorno dele. No K4, a listagem sem esse filtro pegou os 31 relatórios fora da pasta (L51). → O `git status` de detecção, depois de cada retorno de subagente, é sem filtro (`git status --short --untracked-files=all -- .`); filtro só em consulta de leitura, nunca na conferência de retorno. Backlog do guarda: allowlist de escrita também para o `mecanico` (hoje o R4 vale só para `verificador` e `seguranca`; residual N6). → Arquivo citado no retorno do subagente que o `git status` da conferência não mostrou.
- **L54. Contagem de relatório de mutação quebrada por `\r` na célula (2026-11-24; `1.11-V2-item6`, K6.4).** A primeira contagem dos 85 mutantes da regressão deu 40 detectados: o `.md` do `controle_mutacao` guarda o `de` com `\r` no meio da célula, e o `open()` em modo texto quebra a linha ali. Os 16 resumos diziam "todas DETECTADAS" com rc=0; relida com `newline=''`, a conta deu 85/85. → Contagem sobre relatório de mutação lê com `newline=''` e se confere contra a linha "Resultado" e o rc de cada rodada. → Contagem que diverge do "Resultado" do próprio relatório.
- **L55. Nome de mutação acima do limite derruba a rodada inteira (2026-11-24; `1.11-V2-item6`, K6.2).** O `controle_mutacao` aceita nome de 1 a 40 caracteres (`NOME_MUTACAO`); um nome de 42 deu rc=2 antes do m0, e os 16 mutantes do R-a não rodaram. → Conferir nomes contra `^[A-Za-z0-9_-]{1,40}$` ao gerar o JSON, junto com a unicidade do `de`. → rc=2 com "nome de mutação inválido" e nenhum relatório.
- **L56. Limpeza aplicada a uma linha além do previsto afrouxa a asserção (2026-11-24; `1.11-V2-item6`, K6.5).** No N7, o plano previa limpar comentários só nos pares formal-placeholder; no T3 a linha dos formais também passou ao SQL limpo, e um formal só em comentário passou a ser aceito. A pausa do commit citou a mudança, mas a conferência do `seguranca` a apontou como fora do plano (NÃO CONFORME; `e2c0742` corrigiu). → Ao mudar o texto que uma asserção confere, mudar só as linhas previstas e, para cada uma, dizer os dois sentidos (o que passa a reprovar e o que passa a aprovar). → Linha de asserção tocada que o plano não lista.
- **L57. Evidência de pytest carrega o usuário do Windows (2026-11-24; `1.11-V2-item6`, commit de docs do K6).** Tracebacks e caminhos de `tmp_path` (`C:/Users/<usuário>/AppData/Local/Temp/pytest-of-<usuário>`) e o hash da fiação (`~/.claude/settings.json` absoluto) puseram o nome do usuário em 168 dos 191 `.txt` da rodada; 25 já tinham sido versionados em commits anteriores. → Antes do `git add` de evidência, varrer o nome do usuário e da máquina e versionar só o que estiver limpo (md, json e txt sem caminho local); o resto fica no disco, registrado no log. → `grep -l -i <usuário>` com resultado na pasta da tarefa.
- **L58. `write_text` no Windows grava `\r\n` e quebra uma lista de nodeids (2026-11-24; `1.11-R1-ampliada`, C6).** A lista de nodeids do R1 foi gravada com `Path.write_text`, que no Windows troca `\n` por `\r\n`; lida pelo bash, cada nodeid levou um `\r`, e o pytest deu "not found" no m0 de 21 dos 23 conjuntos (duas rodadas perdidas). → Arquivo lido pelo bash é gravado com `write_bytes` ou `newline=''`, e os bytes são conferidos antes de uma rodada longa. → m0 INVÁLIDO em segundos com "not found".
- **L59. O atalho `python` do WindowsApps executa um `.sh` passado como argumento (2026-11-25; `1.11-R1-ampliada`, C6).** `python -I - roteiro.sh` com um heredoc: o atalho leu o `#!` de `roteiro.sh` e o entregou ao bash, que falhou ao iniciar (sem dano: nenhum processo subiu, o resumo ficou intacto). → Nunca passar um arquivo com `#!` como argumento ao `python`; o script Python vai num `.py` gravado com Write, com os caminhos dentro dele. → Aviso "A shebang ... was found" na saída do `python`.
- **L60. Fixture que substitui a função desfaz o monkeypatch feito antes dele (2026-11-24; `1.11-R1-ampliada`, C4).** O `montar_web` substitui `coletar_sessoes_ativas` e `coletar_top_sql`; o espião posto antes dele fazia "não foi chamada" passar no vazio (W2), e a barra lateral da Web chama essas duas direto, fora do LLM. → Patch depois do fixture, numa função que só o caminho testado chama, e uma asserção positiva da chamada no controle. → Asserção de ausência que passa sem que o código testado tenha rodado.
- **L61. A cópia `git archive` não é o working tree (2026-11-24; `1.11-R1-ampliada`, C3 e C4).** Na cópia não há os logs reais (o primeiro teste da Web que importa a interface os cria e o snapshot acusa, então a CLI tem de vir antes da Web) e o fim de linha dos `.sql` muda (o hash do script diverge do registry). → Ordem CLI antes de Web nos controles; testes que leem scripts registrados rodam no working tree (o estado do commit isolado com `git stash` de caminhos explícitos, com cópia de segurança conferida por sha256). → m0 INVÁLIDO só na cópia.
- **L62. Rodada longa em notebook e processos órfãos (2026-11-25; `1.11-R1-ampliada`, C6).** A regressão parou às 00:33 com a bateria acabando e voltou às 08:40; o `TaskStop` encerrou a tarefa, mas o roteiro bash seguiu abrindo conjuntos novos até a árvore ser encerrada por PID, do roteiro para baixo. → Rodada de mais de 1 hora só na tomada; para parar, encerrar a árvore a partir do processo do roteiro e conferir que não sobrou `controle_mutacao`; retomar só os conjuntos que faltam, com o mesmo HEAD. → Conjunto sem saída nova por muito mais que o limite de 560 s.
- **L63. A cópia `git archive` normaliza o fim de linha pelo `.gitattributes` (2026-11-26; `1.11-R1-ampliada` fase 2, C6).** Arquivos em LF no working tree (`tools/controle_mutacao.py`, `src/tools/os_tools.py`, `src/tools/__init__.py`, `src/prompts/system_prompt.txt`) chegam em CRLF na cópia sem `--incluir`. Os 7 mutantes com `\n` no `de` deram ERRO ("aparece 0 vezes"), com o m0 OK. Na regressão sem `--incluir`, a âncora segue o fim de linha da cópia; o relatório diz quantos CRLF e LF o alvo tem (é a pista).
- **L64. Mutante equivalente aponta código morto, não teste cego (2026-11-25; fase 2, K5).** O `M_K5_SEM_SENHA` sobreviveu porque, no `urlsplit`, `username is None` já implica `password is None`. A correção foi simplificar a regra (`"@" not in netloc`), com o mutante novo detectado e o relatório antigo guardado; não se escreve teste para matar um mutante que não muda o comportamento.
- **L65. Endurecer uma checagem exige revisar os falsos (2026-11-25; fase 2, K7).** A trava de histórico passou a falhar fechado para `role` desconhecido, e o falso da CLI (`SimpleNamespace` sem `role`) começou a bloquear o 2º passo dos testes com a nuvem. O falso foi alinhado ao objeto real (`ChatCompletionMessage` tem `role`), declarado. Antes de endurecer, conferir que os falsos têm os atributos que o objeto real tem.
- **L66. Texto de `yield` no `st.status` some no rerun da Web (2026-11-25; fase 2, K1).** O aviso do despacho, emitido por `yield` dentro de `st.status`, não fica em `at.markdown` depois do `st.rerun()`. A asserção de tela vai para o que persiste (`session_state.messages`) ou para o log local (`caplog`).
- **L67. O cliente padrão do `openai` 3.x usa proxy do ambiente e segue redirect (2026-11-25; fase 2, K5).** O transporte é o `httpx2` com `trust_env=True` e `follow_redirects=True`. Prova sem rede: `socket.create_connection` espiado e levantando, `max_retries=0`; o cliente padrão tentou o proxy sentinela e o da fábrica só `127.0.0.1:11434`. A garantia vem de construir o cliente (`DefaultHttpxClient(trust_env=False, follow_redirects=False)`), não de inspecionar atributo privado.
- **L68. Com a coleta comparada, a cópia tem de ter os testes do working tree (2026-11-26; `1.11-R1-ampliada`, KM2).** O controle de mutação agora compara a coleta do projeto e a da cópia antes do m0. Teste novo ou alterado que ainda não está no HEAD precisa ir por `--incluir`, senão a rodada sai INVÁLIDA por divergência, e é o comportamento certo. Um `PYTEST_ADDOPTS` herdado, que antes esvaziava a rodada em silêncio, agora sai do filho e, se escapar, invalida pela contagem.
- **L69. O grep 3.2 também pega texto de docstring (2026-11-26; SQL v2, parte A).** A docstring de um teste novo dizia "ALTER SYSTEM" e o grep de SQL de sessão no Python a acusou. A correção foi reescrever o texto ("comando de encerramento"), sem mudar o padrão do grep nem abrir exceção.
- **L70. Ausência afirmada na P0 precisa da busca registrada (2026-11-26; SQL v2, parte A).** A P0 disse que não havia teste de vínculo entre o SQL e o Python, e o C1 achou o teste (`test_oracle_kill.py:1524`). A P0 foi anotada. Afirmar "não existe" só com o grep e o escopo da busca escritos.
- **L71. Teste estrutural por regex deixa passar a forma não literal (2026-11-27; SQL v2, C7).** O teste contava `v_pode_encerrar := TRUE`, e `:= NOT FALSE` ou `SELECT NULL INTO v_status` no handler passavam. O `seguranca` mostrou isso com uma sonda em memória; entraram 2 asserts (toda atribuição da flag é literal; nenhum `INTO ... v_status`), com os mutantes M15-M17 e o controle negativo sem os asserts.
- **L72. O roteiro de banco parte do estado registrado da base, não do script (2026-11-26; SQL v2, roteiros).** O MODELO é a base de teste do responsável (via VPN) e a parte 1 já tinha sido aplicada nele em 2026-11-17 (`implantacao.md` §7.6). Rodar o script inteiro de novo daria ORA-01430. Antes de escrever o roteiro, ler o registro do que já foi executado na base.
- **L73. Heredoc do Bash não é lugar para escape de quebra de linha (2026-11-27 a 30; SQL v2 e 1.11-sandbox-transicao).** Em três scripts Python escritos por heredoc, as sequências de escape de CR e LF viraram quebras reais e partiram literais. → Script que grava em arquivo CRLF vai para o scratchpad pelo Write, ou usa `CRLF = chr(13) + chr(10)`. O texto é emendado por bytes, conferindo a contagem da âncora antes.
- **L74. A premissa de charset do teste se lê no banco antes de desenhar o teste (2026-11-27; 1.11-sandbox-transicao, P4).** O fake e o K3 supunham AL32UTF8, mas o MODELO é WE8MSWIN1252, de 1 byte por caractere. Com o limite local de 128 caracteres, o `LENGTHB > 128` do PKG fica inalcançável pelo caminho de produção, e o T6 teve de usar bloco direto (C1b). → Teste de banco que depende de charset, NLS ou versão nomeia a premissa, pede a leitura ao responsável e mede a premissa no próprio teste (`_exigir_lengthb`).
- **L75. Sandbox de recusa tem de manter o alvo vivo durante a chamada (2026-11-27; 1.11-sandbox-transicao, C1 F8).** O teste do usuário protegido fechava a conexão alvo antes do kill. Com o PKG v2, o resultado seria ALVO_NAO_ENCONTRADO, e o assert aceitava os dois. → A chamada fica no corpo do `try` que segue o `connect` do alvo (S5), e o assert exige o código exato da recusa que o teste nomeia.
- **L76. `assert f(conn, ...)` imprime a conexão na falha (2026-11-30; 1.11-sandbox-transicao, C7 N2).** Na falha, a reescrita de asserts do pytest mostra o repr dos argumentos. O de `oracledb.Connection` traz usuário e DSN (L57). → Resultado em variável antes do `assert`. O S10 trava isso nas funções `sandbox_only` e nos helpers.
- **L77. Docstring de teste estático também cai nos greps do §5 (2026-11-30; 1.11-sandbox-transicao, C7 N1).** O S6 descrevia na docstring o padrão de SQL de sessão que proíbe, e o grep 3.2 o achou. → Teste que proíbe um padrão o descreve sem escrevê-lo literalmente e roda o grep do §5 antes da conferência.
- **L78. Valor decisivo digitado sem conferência (2026-12-01; ensaio 4.1, T4, rodada 1).** O roteiro pedia o `program` com as maiúsculas trocadas por pergunta `&` do SQL*Plus, e a instrução da sessão principal supôs o valor (`SQLPLUS.EXE`) em vez de mandar inverter o observado. Foi digitado `sqlplus.exe`, igual ao observado, e o PKG encerrou corretamente o alvo descartável; a prova do T4 só veio na rodada 2. → Em roteiro de banco, o valor que decide entre recusa e encerramento entra por `DEFINE` e é mostrado antes do bloco, com um ponto de parada; a instrução ao operador deriva o valor do observado. → ENCERRADA com `campos_divergentes` nulo num teste de recusa.
- **L79. Saída de spool e de terminal que não é a do passo (2026-12-01; ensaio 4.1, T4 e 5b).** No Windows, o spool do SQL*Plus só grava no `SPOOL OFF`; um spool com o mesmo nome sobrescreveu a rodada anterior; o resumo de pytest colado no chat era o do passo 4. → Nome de arquivo por rodada (`_r2_`), `SPOOL OFF` em cada janela antes de conferir, e conferência pelo arquivo e pela hora de gravação (L47). → Arquivo vazio, hora de gravação anterior ao passo ou duração idêntica à de outra rodada.
- **L80. Ferramenta de prova que normaliza também precisa de conferência adversarial (2026-12-01; 1.11-sqlv2-revisao-parte-c, C7).** A comparação por lexemas tinha 13/13 mutantes detectados, e mesmo assim o `seguranca` achou entradas em que mudança de código saía IGUAIS: `nq'`, linha `rem := 1;` descartada como REM e dono qualquer apagado pelo `--metadata`. Os testes do S1 também passavam com o bloco dentro de `/* */` e com `WHENEVER ... EXIT SUCCESS`. → Para cada coisa que a ferramenta descarta ou normaliza, um teste em que o descarte esconderia código; para cada diretiva conferida, as variantes que mudam o efeito (recuo, `EXIT 0`, `CONTINUE`). → Mutantes todos detectados, mas nenhum teste com entrada adversarial do lado que a ferramenta apaga.
- **L81. Âncora de mutante que cai em comentário (2026-12-01; 1.11-sqlv2-revisao-parte-c, K3b).** O mutante "spec sem um formal" procurou a primeira ocorrência de `p_ref_aprovacao` depois do `CREATE`, que estava num comentário da spec. Ele apagou um comentário, e o teste certo passou. → Âncora de mutante em código por regex da forma de código (`^\s+p_x\s+IN`), e a linha removida conferida antes de rodar. → Mutante que PASSOU com `de` dentro de comentário.
- **L82. SQL*Plus pelo Git Bash (2026-12-01; 1.11-sqlv2-revisao-parte-c, K3b).** `sqlplus -S -L /nolog @x.sql` no Bash: o `/nolog` virou caminho (L42), o `-L` não combina com `/nolog`, e o SQL*Plus só mostrou a ajuda (exit 1), sem contato com o banco. → SQL*Plus sempre pelo PowerShell, com `$null |` na entrada, `-S /nolog` e a conexão por script fora do repositório (`@C:\app\oracle\conn_modelo.sql`, que a sessão não lê); depois, varrer spool e stdout atrás de credencial. → Saída com "Usage 1: sqlplus -H | -V".
- **L83. Execução no banco pela sessão principal (2026-12-01; autorização do responsável).** Até o ensaio 4.1, só o operador rodava SQL. Com a autorização de 2026-12-01, a sessão principal passou a rodar no MODELO o que é só leitura (P6 do S1, backup do PASSO 1), e o que altera o banco ainda espera um "pode". A credencial colada no chat não foi usada. → Porta testada antes de cada execução; script gerado por cópia literal do SQL versionado; spool na pasta da tarefa; nenhuma credencial em linha de comando, arquivo versionado ou saída. → Comando com `usuario/senha@`; spool com `CONNECT`.
- **L84. Resumo de evidência que generaliza contra uma decisão registrada (2026-12-01; 1.11-v2-db-e-janela, C7 A1).** A pré-checagem listou o STARTUPADMIN entre as contas com EXECUTE ANY PROCEDURE efetivo, e o resumo disse "nenhuma conta de aplicação", copiando o esperado do comentário 0.2c. Mas o STARTUPADMIN também é a conta MUT do executor, risco aceito na decisão 4 (`implantacao.md` §7.6). O erro foi para o roteiro, o plano e o log, e o `seguranca` o pegou. → Resumo de leitura de banco nomeia as contas que apareceram e confere cada uma contra as decisões registradas (§6 e §7 da `implantacao.md`), em vez de repetir o "esperado" do script. → Palavras como "nenhuma" ou "só" num resumo cuja saída lista nomes.
- **L85. O `verificador` afirma ter gravado o que não está no arquivo (2026-12-01; 1.11-sqlv2-revisao-parte-c e 1.11-v2-db-e-janela, C8).** Nas duas rodadas do C8, o retorno disse que "EXIT=1" estava gravado num arquivo de saída (na 2ª, no `c8_final.md`, linha 21). Não estava: o arquivo tinha 19 linhas, e só as 5 saídas do script foram gravadas. → Na conferência do retorno, `grep` do texto afirmado e listagem dos arquivos gravados depois do hash de antes (`find -newer`); afirmação sem arquivo é registrada como não sustentada (L47). → Retorno que cita linha ou texto de arquivo que a releitura não acha.
- **L86. Critério de roteiro que aponta para uma ferramenta sem entrada naquele contexto (2026-12-02; 1.11-janela-lacunas, C7 F3).** O critério do passo 7 mandava o "resultado desconhecido" para a conferência R-S3, que lê a `ref` do `kill_approval.log`. Na janela, a chamada (pytest ou fechamento manual) não passa pelo fluxo de aprovação e não grava esse log. A ferramenta falharia ou pegaria uma intervenção antiga, talvez ENCERRADA. → Para cada passo que manda usar uma ferramenta, conferir de onde vem cada entrada dela **naquele contexto** e, se possível, fazer a ferramenta não depender de digitação nem de estado externo, como a `conferencia_janela.sql` por `LAST_DDL_TIME`. → Critério que cita uma ferramenta cuja fonte de dados não é produzida pelo passo.
- **L87. Teste de presença não pega duplicata, ordem nem neutralização (2026-12-02; 1.11-janela-lacunas, C7 T1 a T6 e L2).** Testes que só exigiam "a linha certa existe em algum lugar" passaram com o rótulo ENCERRADA duplicado antes da checagem de unicidade, com a prova da versão trocada por um `SELECT 9, 9 FROM dual`, com `DEFINE` depois do `@defs.sql` e com o trio sem `serial#` numa das duas consultas. → Em teste estático de roteiro, exigir também a contagem (`count == 1` ou `== 2`), a ordem (`index` de A antes de B) e o conteúdo inteiro da consulta que dá a garantia, e rodar mutantes de neutralização, não só de remoção. → Mutante de duplicação, reordenação ou neutralização que PASSA.
- **L88. Teste que só confere texto já certo não trava o texto (2026-12-02; 1.11-janela-ajustes, C7 M1 a M7).** O C7 achou 7 mutantes que passavam: `DEFINE confirma = SIM` depois do `ACCEPT`, `DEF sid = 123` depois do `@defs.sql` (abreviação válida no SQL*Plus que o teste não casava), o `SELECT` da `ref` fora do spool, `AND 1 = 0` no JOIN, `ORDER BY … DESC`, âncora `- 1` e `AND s.sid IS NULL`. O texto entregue estava certo; os testes só exigiam trechos. → Para cada consulta ou bloco que dá uma garantia, exigir a cláusula inteira normalizada (`re.sub(r"\s+", " ", …)`) com `count == 1`, e cobrir nas regex as abreviações do SQL*Plus (`ACC`, `DEF`/`DEFI`/`DEFIN`, `COL … NEW_V`). O controle negativo desses testes passa no HEAD, porque o texto já estava certo; a prova é o mutante. → Mutante de sufixo, abreviação ou deslocamento que PASSA.
- **L89. Passo novo em roteiro conferido contra o documento de referência (2026-12-02; 1.11-janela-ajustes, C7 A1).** O J2 pôs a conferência salva como "passo 0, antes de tudo" do rollback, antes de desligar o gate, fora da ordem do `implantacao.md` §4, e com o gate ligado o kill do agente podia sujar a conferência. → Ao inserir ou mover passo num roteiro derivado, reler a ordem do documento de origem e escrever no roteiro por que cada par de passos vem naquela ordem; o teste trava a ordem completa (A < B < C), não só a posição do passo novo. → Passo "antes de tudo" num procedimento que já tem ordem definida em outro documento.
- **L90. Hora de mtime não é evidência depois de regravar o arquivo (2026-12-02; 1.11-janela-ajustes, J1).** O J1 citou "12:47:09" de `p6_v1_restaurada.txt`; era o mtime visto antes da redação L57, que regravou o arquivo por volta das 13:30, e a hora não está no conteúdo. → Citar hora só do conteúdo do arquivo, da auditoria ou do histórico do terminal; se for mtime, registrar que é mtime e anotá-lo antes de qualquer redação. → Hora citada que não aparece no conteúdo do arquivo citado.
- **L91. Teste estático que depende do fim de linha do working tree (2026-12-02; 1.11-janela-gemini, G4).** Os testes novos do roteiro casavam trechos com `\n` e passavam no working tree (LF), mas caíram no controle negativo, que lê a cópia `git archive` em CRLF (`core.autocrlf=true`). → Teste estático lê o arquivo por um leitor único que normaliza `\r\n` para `\n` (`_ler_roteiro()`), e o controle negativo é refeito depois da normalização. → Teste que passa no projeto e cai na cópia só nas linhas com quebra.
- **L92. Redação com destino fixo sobrescreve evidência já commitada (2026-12-02; 1.11-janela-gemini, G3).** O script de redação do ensaio do G3 tinha o destino escrito no código e regravou o `g1_ensaio.txt` versionado; foi restaurado do git e documentado. → Script de redação recebe origem e destino por argumento e recusa destino existente (`assert not destino.exists()`), como o `controle_mutacao.py`. → `git status` com `M` num arquivo de evidência de outro grupo.
- **L93. Redação de caminho com espaço deixa o nome da organização (2026-12-03; 1.11-janela-gemini, G9).** A troca de `[A-Za-z]:\\Users\\[^\s|]+` por `<perfil>` parou no primeiro espaço do caminho do OneDrive e deixou o nome da organização na sonda. → Trocar primeiro o caminho inteiro da raiz do repositório (`[regex]::Escape`) por `<repo>` e o do scratchpad por `<scratch>`, e só depois o padrão genérico; conferir por contagem de organização, usuário e `Users\` = 0. → Nome da organização num `.txt` de evidência.
- **L94. Teste que fatia pelo primeiro marcador quebra quando o código ganha o mesmo marcador antes (2026-12-03; 1.11-janela-gemini, G9).** O `test_c7_t6` fatiava de `} else {` até o primeiro `if (-not $alvo)`; o ramo novo do `-IdIntervencao` trouxe um `if (-not $alvo)` antes do `else`, e a fatia ficou vazia. Para não mudar a expectativa antiga, o ramo novo usou `if ($null -eq $alvo)`. → Teste novo trava a linha exata pela posição (`linhas.index(...)` e vizinhas), não por fatia entre marcadores repetíveis. → Fatia vazia ou com fim antes do início num teste antigo.
- **L95. Write e Bash dependente na mesma rodada paralela (2026-12-03; 1.11-janela-gemini, correção do C7).** O Write do gerador de mutantes falhou porque o nome já existia no scratchpad, e o Bash, mandado em paralelo, rodou o script antigo de mesmo nome, que regravou 4 JSONs não versionados de outra tarefa. → Gravar e rodar em chamadas sequenciais; nome de script de scratchpad com o id da tarefa e do grupo; gerador recusa destino existente. → Saída de gerador com rótulos de outra tarefa.
- **L96. Trecho exigido que também aparece em outra coluna da mesma linha (2026-12-03; 1.11-janela-gemini, C7 restrita, A1).** O teste da linha 6 dos critérios exigia "processo que não é do passo 3"; o mutante que tirou a cláusula da Situação passou, porque a Ação diz "parar o processo que não é do passo 3". → Em linha de tabela, exigir a cláusula com o conector que só existe na coluna certa (aqui, "ou a conferência de processos mostra ..."), ou testar a célula separada. → Mutante de remoção numa célula que PASSA.
- **L97. Pré-requisito do ambiente fora do roteiro pára a janela (2026-12-03; 1.11-ensaio-geral, D2 e D4).** O ensaio geral parou 45 min na parada humana porque o Ollama não estava instalado, e o passo 9 ficou 11 min na fila do LLM em CPU, atrás da CLI. → A pré-checagem confere tudo o que o roteiro usa além do banco (Ollama e modelo, porta 11434 em loopback, scripts de conexão por conta, processos locais órfãos), e o roteiro manda a CLI terminar antes da Web. → Passo que espera instalação ou fila de LLM dentro da janela.
- **L98. Redação por valor com borda que exclui o ponto final (2026-12-03; 1.11-ensaio-geral, E6).** A troca de sid e serial por `<sid>` e `<serial>` usou a borda `(?![\w.:-])` para não pegar parte de hora ou IP e deixou `serial=<valor>.` numa frase do log. → A borda de fim aceita ponto seguido de não dígito (`(?![\w:-]|\.\d)`), e a varredura depois da redação procura os valores conhecidos (da auditoria e dos `defs.sql`), não só padrões genéricos. → Valor real de sid ou serial seguido de pontuação na evidência.
- **L99. Dois processos no mesmo log e aviso sem origem (2026-12-03; 1.11-ensaio-geral, D11).** A CLI e a Web gravam o aviso HABILITADO no mesmo `auditoria_oracle.log`, com o mesmo texto; só a hora (15:05:04 e 15:05:27) e a hora de criação dos processos separaram as duas subidas. → Conferir o aviso de cada canal com a hora de subida do processo ao lado, até o aviso trazer o canal (AJ9). → Contagem de avisos que não bate com o número de subidas.
- **L100. Achado antes do push corrigido por cima vai ao remoto pelo commit intermediário (2026-12-03; 1.11-ensaio-geral, incidente de `1b9f434`).** O serial de uma sessão descartável e o `logon_time` de um teste foram achados antes do push, mas corrigidos num commit novo (`aa2af80`). A varredura final, sobre o diff da árvore do range, saiu limpa, e o push levou os dois valores no `1b9f434`; o responsável aceitou sem reescrita. → (1) A varredura antes do push percorre o diff de cada commit do range (`git log -p <range>`), não só a árvore final. (2) O que for achado antes do push se corrige com amend ou rebase local dos commits ainda não enviados, nunca com um commit corretivo por cima. → `git log -S"<valor>" <range>` acha o valor num commit que a varredura da árvore final não mostra.
- **L101. PATH do processo da sessão mais velho que a máquina (2026-12-04; 1.11-ensaio-geral-ajustes, R1).** O `pre_ambiente.ps1` deu FALHA em "ollama" porque o PATH herdado pela sessão era anterior à instalação; com o PATH atual de User e Machine, deu 13 OK. O `sqlplus.exe` nem está no PATH (`instantclient_23_26`). → Checagem de ambiente feita pela sessão roda com o PATH de User e Machine recarregado no processo filho, e o desvio é registrado; ferramenta fora do PATH entra por caminho completo, anotado. → FALHA de "não instalado" com o serviço respondendo na porta.
- **L102. Prova que ficou só no chat (2026-12-04; 1.11-ensaio-geral-ajustes, C7 C1/C2).** O "um listener, em 127.0.0.1" do R4 foi visto na saída do comando e escrito no log, mas a saída do `Get-NetTCPConnection` não foi gravada; o stdout redirecionado do Streamlit perdeu o banner na parada forçada. O `seguranca` marcou o AJ8 como não sustentado por arquivo. → Toda saída de que depende um veredito vai para um arquivo da pasta da rodada no mesmo comando (`Tee-Object`/`Set-Content`); processo Python com saída redirecionada sobe com `PYTHONUNBUFFERED=1`. → Veredito no log sem `arquivo:linha` que o sustente.
- **L103. Redação que apaga a prova (2026-12-04; 1.11-ensaio-geral-ajustes, passo 8).** A regra de IPv4 do redator de ontem trocou também 127.0.0.1 por `<ip>`, o que apagava a prova do loopback nos scripts do R4. → A regra de IP exclui 127.0.0.1 e 0.0.0.0, e a varredura depois da redação lista os IPv4 restantes para conferir que são só esses. → `<ip>` onde o texto deveria mostrar o loopback.
- **L104. Autorização ampla com o responsável ausente (2026-12-04; 1.11-ensaio-geral-ajustes, R5).** "Tudo está aprovado, pode executar o que for possível" cobriu o rollback, o pytest e os commits, mas não o 9b: a aprovação HITL é sempre humana, e faltavam o aviso do SMTP e a revisão do Gemini, exigidos à parte pelo plano. → A leitura da sessão vai ao log junto do texto literal, e passo que depende de ação humana fica como desvio, nunca simulado. Decisão nova de segurança levantada depois da autorização (C3) também volta ao responsável. → Passo com HITL marcado para o período de ausência.

## 8. Abertura de chat (para o responsável)

Quatro linhas bastam para a sessão principal decidir se vai ao `/plan`, montar os pedidos do §3 sem perguntar o óbvio e parar no limite:

```text
Tarefa <id>: <objetivo em uma linha>. Tipo: leitura | alteração.
Base: branch <b> (HEAD <hash>, se importar).
Restrições e autorização: <texto literal | nenhuma>.
Limite de tempo: <minutos>. Entregável: <chat | docs/entregas/... | commit>.
```
