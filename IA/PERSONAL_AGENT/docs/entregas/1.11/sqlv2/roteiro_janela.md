# Roteiro da janela (parte D do plano `1.11-sqlv2-parte2`, MODELO)

- **Quem executa:** o responsável, na janela marcada, com a conta de cada passo (seção "Contas e scripts de conexão" abaixo); o STARTUPADMIN roda o ▶, o rollback e as conferências.
  - **Sessão principal:** pela autorização do responsável de 2026-12-01 ("eu quero que voce execute automaticamente as operacoes no banco quando for necessario ok."; plano `1.11-sqlv2-revisao-parte-c` §7), ela pode rodar no MODELO as consultas só de leitura (passos 0-2 e conferências).
  - **O que altera o banco** (parte 2, rollback, kill): só com um "pode" do responsável a cada passo.
  - **Credencial:** vem de um script de conexão fora do repositório, mantido pelo responsável. Nunca vai na linha de comando nem em saída.
- **Banco:** o MODELO, a base de teste do ambiente controlado do responsável, acessível só com a VPN ligada. É a mesma base do ensaio 4.1. **Antes de começar:** confirmar que a VPN está ligada.
- **Base:** `docs/entregas/1.11/item6/implantacao.md` §3.2 (com o gate, decisão S3) e §4.
- **Pré-requisitos, sem eles não marcar a janela.** Situação dos itens 1 a 4 em 2026-12-01 (plano `1.11-v2-db-e-janela`, J3): **atendidos.** O item 5 é refeito a cada janela.
  1. Ensaio 4.1 limpo (`roteiro_ensaio_4_1.md`, passos 3 e 5): **feito**, veredito "Ensaio limpo" em `ensaio/p7_veredito.md`.
  2. Texto do SQL v2 aprovado (parte C): **feito** em 2026-12-01, pelos sha256 (registro `3b1f8b3`).
  3. v2 commitado em `db/ops_kill.sql`: **feito** em `a9e9667`, como cópia byte a byte do texto aprovado.
  4. A2 em vigor: toda chamada **manual** ao PKG na janela segue a seção "Chamada manual ao PKG" abaixo (plano `1.11-sqlv2-revisao-parte-c`, K5): **feito** em `2eecda2`.
  5. **Pré-checagem do ambiente** (plano `1.11-ensaio-geral-ajustes`, passo 4): rodar `docs\entregas\1.11\sqlv2\janela\pre\pre_ambiente.ps1` no PowerShell, só leitura, e **nenhuma linha pode ser `FALHA` ou `AUSENTE`**. O script confere o Ollama com o `qwen2.5:7b`, a porta 11434 só em loopback, os três scripts de conexão (só por `Test-Path`: imprime o nome e `OK` ou `AUSENTE`, nunca o conteúdo), nenhum `sqlplus.exe` aberto, o snapshot do HF na revisão fixa e o Streamlit só em loopback (`.streamlit/config.toml` e `STREAMLIT_SERVER_ADDRESS` ausente no shell, em User e em Machine). Com `FALHA`, corrigir e rodar de novo antes de marcar a janela.
- **Pré-checagem (2026-12-01 18:02, só leitura, sessão principal):** `janela/pre/`.
  - Passo 0 conforme o esperado: dependência só do body; EXECUTE explícito só para STARTUP_KILL; nenhum job nem chamada de outro usuário; `UTL_RAW` para PUBLIC.
  - EXECUTE ANY PROCEDURE efetivo em OUTLN, STARTUPADMIN, SYS, SYSTEM e WMSYS, igual ao ensaio 4.1.
    - **O STARTUPADMIN também é a conta MUT do executor** (`implantacao.md` §7.6). Por ela, a aplicação tem EXECUTE efetivo no pacote fora do fluxo HITL.
    - É o risco aceito na **decisão 4** (2026-11-17, só no MODELO) e está ligado à pendência 7.1 (PENDENTE APROVAÇÃO 2).
    - Correção depois do C7 do plano `1.11-v2-db-e-janela`: a versão anterior desta linha dizia, errado, "nenhuma conta de aplicação".
  - As 3 colunas v2 estão presentes e anuláveis.
  - O S1 do rollback passou: o v1 está VALID com 4 argumentos.
  - O backup de hoje é IGUAL ao rollback pela ferramenta e DIFERENTE do v2 (`pre_comparacao.txt`).

  Ela não substitui os passos 0-2 da janela, que são refeitos no dia.
- **Data proposta:** _a definir pelo responsável_.
- **Aviso de texto:** as partes 1 e 2 ainda começam com "PROPOSTA ... PENDENTE APROVACAO. NAO EXECUTAR".
  - Esse cabeçalho é anterior à aprovação de 2026-12-01; os textos aprovados são esses mesmos, pelos sha256.
  - Na janela, conferir o sha256 do arquivo antes do `@` e seguir este roteiro. Valores aprovados (parte C, 2026-12-01):
    - `ops_kill_v2_migracao_parte1.sql`: `9ee0c1713179cd46fddb7fe06e1fd60a11709bdcef9eae1de140bcf1938e65aa`
    - `ops_kill_v2_migracao_parte2.sql`: `1f6a16790de7e8905456afaa0d2949d1c5dd31292a21e0e960d30b84ee136010`
    - `rollback_ops_kill_v1.sql`: `0cc6b9ff9d4c1d9f86cf91f00c8b5ead76534567d5cdf4445cf56c7b1b37beee`
    - `db/ops_kill.sql`, igual a `item6/ops_kill.sql` (instalação completa; não é usado na janela): `886e02537442b1a73fe25aa569e1e0a0e24447f05f66bd38c90556cdec9b5f6f`

    No PowerShell: `Get-FileHash <arquivo> -Algorithm SHA256`. Se algum valor diferir: PARAR.
  - A correção do cabeçalho está no backlog I1 (`implantacao.md` §6), porque muda o texto aprovado.
- **Saídas brutas:** em `docs/entregas/1.11/sqlv2/janela/`, com credenciais, usuário do Windows, organização e e-mail retirados (L57).

## Contas e scripts de conexão (plano `1.11-ensaio-geral-ajustes`, AJ1 e AJ7)

Os três scripts ficam fora do repositório, em `C:\app\oracle\`, mantidos pelo responsável. O conteúdo deles não é lido nem copiado para evidência. Cada passo usa a conta de menor privilégio que o cumpre:

| Script de conexão | Conta | O que roda com ela |
|---|---|---|
| `conn_startup_diag.sql` | STARTUP_DIAG | a pré-checagem (`janela/pre/pre_checagem.sql`) e a janela A do fechamento manual |
| `conn_startupadmin.sql` | STARTUPADMIN | o ▶, o rollback e as conferências (`conferencia_janela.sql`, `C_audita.sql`, `conferencia_r_s3.sql`) |
| `conn_startup_kill.sql` | STARTUP_KILL | a janela B do fechamento manual |

**Como chamar os scripts da janela a partir da pasta da rodada** (AJ7): os arquivos estão em `docs\entregas\1.11\sqlv2\`, e a sessão SQL\*Plus abre na pasta da rodada. Há duas formas:
- **copiar** o script para a pasta da rodada e conferir o `sha256` **da cópia** contra o valor aprovado (`Get-FileHash <cópia> -Algorithm SHA256`); ou
- **chamar com aspas**, `@"caminho completo do script"`, porque o caminho do repositório tem espaços.

Em qualquer das duas, os arquivos que os scripts gravam e leem (`t0.sql`, `defs.sql`, `ref.sql`) ficam na pasta da rodada.

## Chamada manual ao PKG (A2)

Vale para qualquer chamada ao `KILL_SESSION` feita à mão no SQL*Plus durante a janela, inclusive um kill de fechamento manual, se o pytest do passo 7 não puder rodar. A origem é o achado A2 do ensaio 4.1 (`ensaio/conferencia.md`): na rodada 1 do T4, o `program` foi digitado igual ao observado, e o PKG encerrou, corretamente, a sessão alvo.

1. Os 7 valores de identidade entram por `DEFINE`, nunca por pergunta `&` do SQL*Plus. É a forma do `roteiro_t4_nls.sql`, passos B3 a B5.
2. **Ponto de parada:** rodar `DEFINE` sem argumentos e conferir os valores contra a consulta da sessão alvo, **antes** do bloco. Qualquer diferença não intencional: PARAR.
3. Um spool por janela e por rodada (`_r1_`, `_r2_`), com `SPOOL OFF` antes de conferir, porque no Windows o spool só grava no `SPOOL OFF` (L79).

O passo 7 é um pytest: a identidade vem da própria sessão alvo, aberta pelo teste, e nada é digitado. Por isso a regra acima não se aplica a ele.

**Fechamento manual pronto, só se o pytest do passo 7 não puder rodar** (plano `1.11-janela-lacunas`, L1). Os arquivos estão em `docs/entregas/1.11/sqlv2/kill_fechamento/`. As três janelas do SQL*Plus abrem na mesma pasta de trabalho:

1. **Janela A**, conectada como STARTUP_DIAG (a sessão alvo descartável): `@A_gera_defs.sql`. O script grava `defs.sql` com os 7 valores lidos da própria sessão, sem digitação. Deixar a janela aberta.
2. **Janela B**, conectada como STARTUP_KILL: `@B_chama.sql`. Nesta ordem:
   - sentinelas e `@defs.sql`;
   - **conta-alvo:** se o `defs.sql` não for de uma sessão STARTUP_DIAG, ou estiver vazio, `ORA-20005`, e o script sai sem chamar o pacote;
   - **prova da versão** (9 argumentos; se não forem, `ORA-20002`, e o script sai sem chamar o pacote);
   - **ponto de parada:** listar os 7 valores e digitar `SIM` (qualquer outra resposta: `ORA-20003`, sai sem chamar);
   - grava a `ref` em `ref.sql` e relê o arquivo (se não conferir, `ORA-20004`, sai sem chamar);
   - chamada, com esperado `p_status=ENCERRADA`. As linhas `old`/`new` da tela mostram os valores usados na chamada.
3. **Janela A:** `SELECT 1 FROM dual;` tem de dar ORA-03113.
4. **Janela C**, conectada como STARTUPADMIN: `@C_audita.sql`. Esperado: auditoria ENCERRADA, com `campos_divergentes` nulo, e a sessão ausente da `GV$SESSION`. **Conferir que a `ref` exibida pela C é a mesma da linha `DEFINE ref = …` mostrada na tela da janela B.** Se for diferente, o `ref.sql` é de outra rodada (R1 do C7 de `1.11-janela-ajustes`): usar a `conferencia_janela.sql`.
5. **Se a chamada der erro** ou o resultado não for claro, rodar a janela C mesmo assim: o `ref.sql` é gravado **antes** da chamada (correção do C7, F1). Se a C encerrar com erro de arquivo (sem `ref.sql` ou `defs.sql`, pelo cabeçalho comum) ou mostrar `NAO_DEFINIDO`, rodar `conferencia_r_s3/conferencia_janela.sql`, que só lê e não pede nada digitado.

**`ref.sql` antigo e só leitura** (plano `1.11-ensaio-geral-ajustes`, AJ5): se o `ref.sql` de uma rodada anterior estiver marcado como só leitura, o `SPOOL ref.sql` do B não consegue gravar e o SQL\*Plus dá `SP2-0606` com "No such file or directory". O cabeçalho encerra o script **antes** da chamada, e o pacote não é chamado. O `ORA-20004` (releitura que não confere) só aparece com adulteração do arquivo entre o `SPOOL OFF` e o `@ref.sql`; ele é coberto pelo bloco isolado do plano (passo 7), não por esta falha de arquivo.

Para cada rodada, usar uma **pasta nova e vazia**, para não sobrar `defs.sql` ou `ref.sql` de outra rodada. A pasta deve ser local, fora do OneDrive. O `A` e o `B` usam `SPOOL` internamente, então não abra um spool de evidência antes deles: a evidência é a saída da tela mais o `defs.sql` e o `ref.sql`. `defs.sql` e `ref.sql` trazem valores da sessão, e a redação L57 se aplica a eles antes de qualquer commit.

## Resultado desconhecido (R-S3)

**Na janela** (pytest do passo 7 ou `B_chama.sql`), a chamada não passa pelo fluxo de aprovação e **não grava o `kill_approval.log`**. Nesse caso, usar `conferencia_r_s3/conferencia_janela.sql`, conectado como STARTUPADMIN e só leitura. Ele lista toda tentativa registrada desde o t0 da rodada (`t0.sql` da pasta) ou, sem ele, desde a instalação do pacote (âncora `LAST_DDL_TIME`), com a conclusão de cada uma, sem pedir nada digitado (correção do C7, F3). O procedimento abaixo, com o gerador, vale **só para o resultado desconhecido do agente** (CLI ou Web), fora da janela.

Usar quando o agente (CLI ou Web) mostrar "resultado desconhecido: conferir sessão". Isso cobre `p_status` fora das listas, ERRO_ORACLE e exceção a partir da chamada. **Nunca tratar esse resultado como "não encerrada".** A tela não mostra a `ref` nesse caso; ela está no `kill_approval.log` (plano `1.11-janela-lacunas`, L2).

1. Na pasta de trabalho, rodar `docs\entregas\1.11\sqlv2\conferencia_r_s3\gera_defs_r_s3.ps1`, que só lê o log (`AGENTDBA_LOG_DIR` ou `C:\AgentDBA\logs`). Ele grava `r_s3_defs.sql` com a `ref` e o trio da última RESULTADO desconhecida. Para uma intervenção específica, usar `-IdIntervencao <ref>`. **Conferir o timestamp, o sid e o serial que o gerador imprime contra a tela ou o e-mail da intervenção.** O log grava o timestamp em UTC; o gerador imprime os dois, e a comparação é pela **hora local** (plano `1.11-janela-gemini`, G9). Se não baterem, ou se houver mais de uma intervenção desconhecida, rodar de novo com `-IdIntervencao` (correção do C7, F2). Se o gerador avisar **linha ignorada** (JSON truncado, por exemplo numa queda), a desconhecida mais recente pode ser ela: usar `-IdIntervencao`. Com `-IdIntervencao` e sem linha RESULTADO no log (queda ou falha de registro), o gerador usa a INTENCAO da mesma intervenção e avisa: o resultado vem só da auditoria, no passo 2. Sem acesso ao log: escrever as 4 linhas `DEFINE` à mão, como diz o cabeçalho do SQL.
2. No SQL*Plus, conectado como STARTUPADMIN e na mesma pasta: `@conferencia_r_s3.sql`, só leitura. Ele mostra a auditoria pela `ref`, a sessão na `GV$SESSION` pelo trio e a **conclusão**.
3. **Ação pela conclusão:**
   - `ENCERRADA`: seguir;
   - `MARCADA, AINDA PRESENTE`: repetir em 1 minuto;
   - `NAO ENCERRADA (...)`: a sessão não foi encerrada pelo pacote;
   - `SEM REGISTRO, SESSAO VIVA`: tratar como não encerrada e investigar;
   - `SEM REGISTRO, SESSAO AUSENTE`, `ERRO_ORACLE` ou `MAIS DE UMA LINHA`: parar e decidir com o responsável.

   Na janela, o passo 7 segue os critérios da seção "Critérios de rollback".

## Parte 1 já aplicada

O passo 2 da parte 1 (`ALTER TABLE ... ADD`) foi aplicado no MODELO em 2026-11-17 (`implantacao.md` §7.6), e o rollback não remove as colunas. Rodá-lo de novo daria ORA-01430, e o `WHENEVER SQLERROR EXIT` abortaria o script. Por isso a janela roda só os passos 0 e 1 e confere as colunas em `DBA_TAB_COLUMNS` (consulta do `roteiro_ensaio_4_1.md`, passo 2). O SQL não muda.

## Passos

| # | O que fazer | Conferir | Kill disponível? | Saída |
|---|---|---|---|---|
| 0–2 | **Parte 1, só passos 0 e 1** (ver acima), com `SPOOL`, e a conferência das colunas | pré-condições; backup igual a `rollback_ops_kill_v1.sql` pela ferramenta `tools/comparar_sql_tokens.py --blocos-pkg --metadata` (IGUAIS, código 0; DIFERENTES ou ERRO: **parar**); 3 colunas presentes; body VALID | sim (v1) | `j1_parte1.txt` |
| — | **Parada humana:** avaliar a parte 1 | | sim (v1) | |
| 3 | **Antes da janela:** CLI e Web rodando a `main` integrada, **sem** `OPS_KILL_PKG_VERSAO` no shell. A Web sobe, na raiz do projeto, com `streamlit run app.py --server.address 127.0.0.1 --server.port 8501` (só loopback; `docs/OPERACAO.md` §4) | nenhuma subida mostra o aviso "HABILITADO". Não fazer kill de prova: com o PKG ainda v1 e o gate ligado por engano, a chamada daria PLS-00306 e resultado desconhecido, sem encerrar sessão, e só sujaria o registro | **não** (gate desligado) | `j3_gate_desligado.txt` |
| ▶ | **Início da janela:** na pasta da rodada, como STARTUPADMIN, primeiro `@t0_janela.sql` (de `docs\entregas\1.11\sqlv2\conferencia_r_s3\`; grava `t0.sql` e mostra o valor), **antes** de qualquer `SPOOL` de evidência; depois `SPOOL` e `@ops_kill_v2_migracao_parte2.sql`. O script grava `inicio_janela` | `t0.sql` com uma linha `DEFINE t0 = "..."`, valor anotado no `j_veredito.md`. Se o `t0_janela.sql` parar (`SP2-0771`: já existe um `t0.sql`), a pasta não é nova: usar uma pasta nova e vazia | não | `j4_parte2.txt` |
| 4–5 | Spec e body v2; bloco S1; conferências do script | o script **não parou** no bloco S1 (sem `ORA-20001`: spec e body VALID e `KILL_SESSION` com 9 argumentos; se parou, ir ao rollback); `DBA_ERRORS` vazio; spec e body VALID; `DBA_ARGUMENTS` com 9 linhas, sem sobrecarga e sem DEFAULT; grant; `DBA_SOURCE` com 2 linhas (`ALVO_AUSENTE_NO_KILL` 1 e `ERRO_PRE_KILL` 1) e 4 linhas com `v_pode_encerrar`. **Falhou alguma?** Ir ao rollback, com o gate ainda desligado | não | (mesma) |
| 6 | **Janela própria do pytest** (plano `1.11-janela-gemini`, G4): abrir uma janela **nova** do PowerShell na raiz do projeto e, só nela, `$env:ORACLE_SANDBOX = "1"` e `$env:OPS_KILL_PKG_VERSAO = "2"`. Nunca `setx` nem perfil. A CLI e a Web continuam **sem** `OPS_KILL_PKG_VERSAO` até o passo 9: o kill do agente usa a mesma conta e viraria a "última tentativa de STARTUP_KILL" da conferência (R2 do C7 de `1.11-janela-ajustes`) | nessa janela, `[Environment]::GetEnvironmentVariable('OPS_KILL_PKG_VERSAO', 'User')` e `[Environment]::GetEnvironmentVariable('OPS_KILL_PKG_VERSAO', 'Machine')` vazios (a variável não está no perfil); **na raiz do projeto, também as conferências de processos e do terminal do VS Code do passo 1 da seção Rollback** (C7 de `1.11-janela-gemini`, F2): só aparecem os processos da CLI e da Web subidos no passo 3 (`CreationDate`) e nenhum `settings.json` cita a variável; a CLI e a Web abertas continuam sem o aviso "HABILITADO" | não | `j6_janela_pytest.txt` |
| 7 | Primeiro kill sandbox v2 com identidade correta, **na janela do passo 6**: `python -m pytest -q -rs -p no:cacheprovider tests/test_oracle_kill.py::test_sandbox_kill_sessao_valida_encerrada` | **passed** (ENCERRADA) | só o pytest da janela do passo 6 (v2); agente não | `j7_primeiro_kill.txt` |
| 7c | **Conferência do passo 7**, numa sessão SQL\*Plus própria como STARTUPADMIN, **na pasta da rodada**: `SPOOL j7_conferencia_janela.txt`, `@conferencia_janela.sql` e `SPOOL OFF` (seção "Critérios de rollback") | `referencia` = `T0 (t0.sql)` e `inicio_da_lista` igual ao t0 anotado no `j_veredito.md`; a última tentativa de STARTUP_KILL é a do passo 7, com conclusão ENCERRADA. Com outra `referencia` ou outro início, a lista pode trazer tentativas de antes da janela: refazer a 7c na pasta da rodada, sem valer a decisão 1 (C7 de `1.11-janela-gemini`, F3). No pytest, a sessão alvo some de qualquer jeito, porque o teste a fecha no `finally`: a prova do kill é o `status_codigo` ENCERRADA gravado pelo pacote, não a ausência da sessão (F4, decisão (a) do responsável) | agente não | `j7_conferencia_janela.txt` |
| ■ | **Fim da janela:** hora do passo 7. Anotar `inicio_janela` e o fim | | agente não | `j_veredito.md` |
| 8 | Demais testes sandbox v2, **na janela do passo 6**: `python -m pytest -q -rs -p no:cacheprovider -m sandbox_only tests/test_oracle_kill.py`. Depois, fechar essa janela (`exit`) | **21 passed e 1 skipped** (o teste que exige o v1) | só o pytest da janela do passo 6 (v2); agente não | `j8_demais.txt` |
| 9 | **Só depois do passo 8**, com a janela do passo 6 fechada: a CLI e a Web sobem de novo com `$env:OPS_KILL_PKG_VERSAO = "2"` no shell delas, sem `ORACLE_SANDBOX`. **Uma de cada vez, a CLI primeiro** (o Ollama atende um pedido por vez): a CLI sobe, mostra o aviso e **termina** (`exit`) **antes** de a Web subir. Só então a Web, com `streamlit run app.py --server.address 127.0.0.1 --server.port 8501` | o aviso "HABILITADO" aparece na subida da CLI e, na Web, **acima do título** da página; o log da subida da Web traz o aviso com "Canal: WEB" | **sim (v2)** | `j9_gate_ligado.txt` |
| 9b | **(Opcional) Kill de prova pelo agente, pela Web** (plano `1.11-ensaio-geral-ajustes`, AJ12). **Pré-requisitos, sem eles o 9b não roda:** (a) o responsável **avisou os destinatários de produção**, antes da janela, de que uma notificação de kill de prova vai chegar, com a data e a hora previstas, porque **a notificação SMTP é real e vai para os destinatários de produção**; (b) o passo 9 concluído, com a janela fechada no ■ e o passo 7 aprovado. **Orçamento:** cerca de **12 min, fora dos 30 min da janela**, porque vem depois do ■ e do 8. **Alvo:** uma janela SQL\*Plus **própria**, aberta pelo operador como STARTUP_DIAG (`conn_startup_diag.sql`), com `@A_gera_defs.sql` numa pasta nova (o `defs.sql` dá inst_id, sid e serial). **Nunca uma sessão de aplicação.** **Pedido:** pela Web, que segue no ar do passo 9 (se parou, sobe de novo com `streamlit run app.py --server.address 127.0.0.1 --server.port 8501`, no mesmo shell do passo 9); o operador pede o kill do alvo da janela A, e a **aprovação HITL é humana**, dada pelo operador no painel, nunca automática | `INTENCAO` e `RESULTADO` no `kill_approval.log`; a auditoria pela `ref` (`conferencia_r_s3\gera_defs_r_s3.ps1` e `@conferencia_r_s3.sql`, só leitura); **ORA-03113** na janela do alvo (a sessão foi encerrada); e a `conferencia_janela.sql` com o t0 (`referencia` = `T0 (t0.sql)`, última tentativa de STARTUP_KILL com conclusão ENCERRADA). Falha ou aborto: ver as linhas 9b da seção "Critérios de rollback" | **sim (v2)**, só para esse pedido ao alvo dedicado | `j9b_kill_prova.txt` |

**Janela própria quando a sessão principal executa** (plano `1.11-ensaio-geral-ajustes`, AJ6): a "janela própria" dos passos 6 a 8 é, para a sessão principal, **um processo `pwsh` filho por passo**. O `ORACLE_SANDBOX` e o `OPS_KILL_PKG_VERSAO` entram só no ambiente desse filho e somem quando ele termina; nunca `setx` nem perfil. A **7c** roda entre o 7 e o 8, em sessão SQL\*Plus própria, como na tabela acima. O `pwsh` do passo 8 é o último a carregar o gate; o passo 9 só começa depois que ele terminou.

## Critérios de rollback (plano `1.11-janela-lacunas`, L3; P3 e P4)

**Limite da janela: 30 minutos**, contados do `inicio_janela`, gravado pela parte 2 no passo ▶. Se o passo 7 não estiver aprovado nesse prazo: **rollback**.

**Por que a conferência vem antes do rollback** (plano `1.11-janela-ajustes`, J2): a `conferencia_janela.sql` lista as tentativas registradas desde o `LAST_DDL_TIME` do `PKG_OPS_KILL`, que é a âncora. O rollback recria o pacote, a âncora anda para depois das tentativas da janela, e elas somem da lista. Depois do rollback, a conferência diria "nenhuma linha", mesmo que o passo 7 tenha encerrado a sessão. Com o `t0.sql` da rodada (plano `1.11-janela-gemini`, G6), a lista parte do t0, que o DDL não move; a ordem continua a mesma, porque o `t0.sql` pode faltar e então vale a âncora.

**Proibido durante a janela, do ▶ até a conferência do passo 7 e um eventual rollback:**
- GRANT ou REVOKE no `PKG_OPS_KILL`;
- `ALTER PACKAGE … COMPILE`, inclusive o `ALTER PACKAGE ops_owner.pkg_ops_kill COMPILE BODY` do comentário da parte 1 (`ops_kill_v2_migracao_parte1.sql:84`);
- qualquer outro DDL no `PKG_OPS_KILL` ou na `OPS_KILL_AUDIT`. DDL na tabela pode invalidar o body, e a recompilação automática na chamada seguinte também move a âncora.

Se o pacote ficar INVALID, a saída é o rollback, não a recompilação manual.

**Saída da conferência salva antes de qualquer rollback.** Na pasta da rodada, como STARTUPADMIN:
- `SPOOL j7_conferencia_janela.txt`;
- `@conferencia_janela.sql` (de `docs\entregas\1.11\sqlv2\conferencia_r_s3\`). Ela lê o `t0.sql` da pasta da rodada, gravado no início da janela, e lista as tentativas desde ele. Sem `t0.sql`, usa a âncora `LAST_DDL_TIME`; a coluna `referencia` diz qual valeu (plano `1.11-janela-gemini`, G6). Cada linha traz também `status_sessao` (`KILLED` ou outro) e a `mensagem` da auditoria;
- `SPOOL OFF`.

O rollback só começa com esse arquivo gravado. A redação L57 vale para ele antes de qualquer commit. A conferência roda numa **sessão SQL\*Plus própria**: o cabeçalho comum dos scripts da janela (`WHENEVER` e `SET`) continua valendo na sessão depois do `@`. Se a conferência **abortar por erro** (o cabeçalho encerra o SQL\*Plus no primeiro erro, por exemplo de privilégio), o `j7_conferencia_janela.txt` com o erro conta como gravado e o rollback segue dentro do limite de 30 minutos (decisão 2 da triagem do plano `1.11-janela-gemini`).

| Passo | Situação | Ação |
|---|---|---|
| 4–5 | O script parou no bloco S1 (`ORA-20001`) ou alguma conferência não bateu | **Rollback**, com o gate ainda desligado |
| 6 | A variável está no perfil (User ou Machine), ou a CLI ou a Web mostra o aviso "HABILITADO", ou a conferência de processos mostra processo que não é do passo 3, ou algum `settings.json` cita a variável, ou o `Select-String` dá erro (C7 restrita de `1.11-janela-gemini`, A1) | **Parar.** Tirar a variável do perfil e do `settings.json`, parar o processo que não é do passo 3 (`Stop-Process -Id <ProcessId>`), subir a CLI e a Web sem ela, abrir outra janela própria e repetir o 6; erro do `Select-String`: seguir o passo 1 da seção Rollback. Se não resolver dentro do limite: **rollback** |
| 7 | `passed` (ENCERRADA) | Conferência do passo 7 (linha 7c); com ela ENCERRADA, Fim da janela (passo ■). O pytest também dá `passed` com `MARCADA_PARA_KILL` (decisão P2 do plano `1.11-janela-gemini`): se a 7c mostrar `MARCADA, AINDA PRESENTE`, seguir a linha do `failed` desconhecido (repetir só a conferência, no máximo 3 vezes) |
| 7 | `skipped` por versão ("instalado é v1") | O pacote não é o v2: **rollback imediato** |
| 7 | `skipped` por ambiente ("requer OPS_KILL_PKG_VERSAO=2") | O gate não está ligado no shell do pytest: **voltar ao passo 6** e repetir o 7, dentro do limite |
| 7 | `failed` com "PKG_OPS_KILL não reconhecido" | Versão desconhecida: **rollback imediato** |
| 7 | `failed` com código de recusa (ALVO_DIVERGENTE, PARAM_INVALIDO, NAO_USUARIO, USUARIO_PROTEGIDO, PROPRIA_SESSAO, ALVO_NAO_ENCONTRADO, ALVO_AUSENTE_NO_KILL, ERRO_PRE_KILL) | **Parar.** Diagnosticar pela auditoria (`OPS_KILL_AUDIT`) e repetir o 7. Sem explicação dentro do limite: **rollback** |
| 7 | `failed` com resultado desconhecido ou ERRO_ORACLE | **Primeiro a conferência da janela** (`conferencia_r_s3/conferencia_janela.sql`, só leitura, sem digitação; seção R-S3), **com a saída salva em `j7_conferencia_janela.txt`** (linha 7c). Nada roda na janela do pytest enquanto isso, e a CLI e a Web estão sem o gate desde o passo 3. **Só vale a conferência com `referencia` = `T0 (t0.sql)` e `inicio_da_lista` igual ao t0 anotado** (linha 7c; sem isso, refazê-la na pasta da rodada). Pela conclusão da última tentativa de STARTUP_KILL: **ENCERRADA**, com a sessão ausente da `GV$SESSION`: **fecha como sucesso, sem repetir o kill**, com o motivo anotado no `j_veredito.md` (decisão 1 da triagem do plano `1.11-janela-gemini`), e segue para o ■; **`MARCADA, AINDA PRESENTE`**: repetir só a conferência a cada 1 minuto, **no máximo 3 repetições**, cada uma salva em `j7_conferencia_janela_r2.txt`, `_r3` e `_r4`, dentro do limite; **qualquer outra conclusão, ou ainda MARCADA depois da 3ª repetição**: **rollback** pela seção Rollback, na ordem dela (o `j7_conferencia_janela.txt` já salvo vale para o passo 2) |
| 7 | `failed` com PLS-00306, ORA-04063 ou ORA-06508 (pacote não é o v2 ou está inválido) | **Rollback imediato** |
| 7 (manual, A2) | `B_chama.sql` deu `ORA-20002` (não é o v2) | **Rollback imediato** |
| 7 (manual, A2) | `B_chama.sql` deu `ORA-20003` (ponto de parada não confirmado) | Conferir os valores e rodar `B_chama.sql` de novo. O pacote não foi chamado |
| 7 (manual, A2) | `B_chama.sql` deu `ORA-20005` (o `defs.sql` não é de uma sessão STARTUP_DIAG ou está vazio) | Reconectar a janela A como STARTUP_DIAG e refazer A e B numa pasta nova e vazia. O pacote não foi chamado |
| 7 (manual, A2) | `B_chama.sql` deu `ORA-20004` (o `ref.sql` relido não confere) | **Parar.** Refazer A e B numa pasta nova e vazia, local e fora do OneDrive. O pacote não foi chamado |
| 8 | Algum teste falha | A janela já fechou com o v2 funcionando. **Parar e decidir com o responsável.** Não há rollback automático |
| 9 | O aviso "HABILITADO" não aparece na subida da CLI ou da Web | A janela já fechou. Corrigir o ambiente (variável no shell certo) e subir de novo. Sem rollback |
| 9b | **Abortar,** sem nova tentativa e com a janela do alvo fechada (`exit`), se: o HITL não aparece em 12 min; o alvo mostrado no HITL não é o da janela A; aparece "resultado desconhecido"; ou a Web não mostra o aviso "HABILITADO" | **Ordem do aborto** (C7 do plano `1.11-ensaio-geral-ajustes`, C1): (1) se houver cartão HITL, clicar **🛑 Abortar** no painel, que registra a recusa e limpa a pendência (um cartão deixado aberto mantém o **✅ Aprovar** ativo para a sessão que ele mostra); (2) parar a Web (Ctrl+C) e conferir que não há listener na 8501 (`Get-NetTCPConnection -State Listen -LocalPort 8501 -ErrorAction SilentlyContinue` sem saída; se o listener continuar, `Stop-Process -Id <OwningProcess>` e conferir de novo), também quando o HITL não apareceu, porque o pedido pode seguir na fila do Ollama; (2b) se apareceu "resultado desconhecido", fazer os passos 1 e 2 da seção "Resultado desconhecido (R-S3)" **com a janela do alvo ainda aberta**, porque a conclusão depende da presença da sessão na `GV$SESSION` (C7 restrita, C4); (3) só então o `exit` na janela do alvo. "Resultado desconhecido": a ação segue o passo 3 da seção "Resultado desconhecido (R-S3)". **Nunca dispara o rollback do v2 automaticamente:** a janela já fechou no ■, com o passo 7 aprovado, e o 9b é só uma prova do canal do agente. Segue a classificação da linha seguinte |
| 9b | Qualquer falha ou aborto do 9b: **classificar pelo critério D1** (plano `1.11-ensaio-geral`, §5) | **Contrato app↔PKG** (PLS-00306, ORA-06550, ORA-04063, ORA-06508, `p_status` fora das listas, auditoria sem linha, `status_codigo` inesperado ou `campos_divergentes` não nulo): **não é sucesso**; o caso vai ao responsável, que decide entre manter o v2 com o gate desligado ou fazer o rollback **pela seção Rollback, na ordem 1 → 2 → 3**. **Infra ou LLM** (HITL não apareceu, fila do Ollama, timeout antes de qualquer chamada): não há chamada ao PKG a avaliar; registra-se o fato e **não se repete no mesmo dia** sem decisão do responsável. **Na dúvida: conta como contrato.** **Registro:** a classe, a evidência (tela, `kill_approval.log`, auditoria pela `ref` ou a falta dela, `conferencia_janela.sql` com o t0) e a decisão vão para o `j_veredito.md` e para o `GOVERNANCA_LOG`. A CLI e a Web voltam a subir **sem o gate** até a decisão |

Rollback, em toda linha acima, inclusive "rollback imediato": seguir a seção abaixo **na ordem 1 → 2 → 3** (gate desligado e conferido, conferência salva, script). "Imediato" quer dizer sem nova tentativa do passo 7, não pular o passo 1 nem o 2. **Exceção: as linhas 9b** nunca disparam o rollback automaticamente; só o responsável decide, depois da classificação pelo D1.

## Rollback (implantacao.md §4)

1. **Desligar o gate:** fechar a janela do pytest (passo 6). Se a CLI e a Web estiverem com a variável, pará-las e subir sem `OPS_KILL_PKG_VERSAO` (a Web com `streamlit run app.py --server.address 127.0.0.1 --server.port 8501`). O aviso "HABILITADO" não pode aparecer. **Antes do passo 3, conferir no PowerShell** (plano `1.11-janela-gemini`, G5):
   - **nenhum processo antigo da CLI ou da Web:** `Get-CimInstance Win32_Process -Filter "Name = 'python.exe' OR Name = 'streamlit.exe'"` com `Where-Object { $_.CommandLine -match 'main\.py|src\.main|app\.py' }` (pega também a CLI subida como arquivo, `python src\main.py` ou pelo VS Code; C7 de `1.11-janela-gemini`, F1) e `Select-Object ProcessId, CreationDate` só mostra os processos que acabaram de subir sem a variável (cada um pode aparecer duas vezes, o lançador do Python e o processo filho dele, com a mesma linha de comando). Outro processo: pará-lo (`Stop-Process -Id <ProcessId>`) e conferir de novo. A linha de comando completa não vai para a evidência (L57);
   - **nada no perfil:** `[Environment]::GetEnvironmentVariable('OPS_KILL_PKG_VERSAO', 'User')` e `[Environment]::GetEnvironmentVariable('OPS_KILL_PKG_VERSAO', 'Machine')` vazios;
   - **nada no terminal do VS Code**, **na raiz do projeto:** `Select-String -Path "$env:APPDATA\Code\User\settings.json", ".vscode\settings.json", "..\..\.vscode\settings.json" -Pattern 'OPS_KILL_PKG_VERSAO' -ErrorAction Stop` sem resultado (o `terminal.integrated.env.windows` passa a variável a todo terminal novo; o terceiro caminho é o da raiz do `Workspace`, que também pode ser aberta no VS Code). Erro de arquivo não encontrado é falha da conferência, não "sem resultado": conferir o diretório atual e repetir (C7 de `1.11-janela-gemini`, F2). Se o erro se repetir com `Test-Path src\main.py` True (diretório certo), o caminho cujo `Test-Path` der False não existe e não injeta a variável: tirá-lo do `-Path`, repetir e anotar no `j_veredito.md` (C7 restrita, A2).

   Algum item falhou: corrigir e conferir de novo, **sem começar o passo 3**. Com o PKG v1 e o gate ligado em algum processo, um kill do agente daria PLS-00306 e resultado desconhecido.
2. **Conferência da janela salva** em `j7_conferencia_janela.txt` (seção "Critérios de rollback"), já com o gate desligado. Sem esse arquivo, o passo 3 não começa, porque depois dele as tentativas da janela somem da conferência. Com o gate desligado, o kill fica indisponível enquanto isso; não há prazo crítico.
3. `SPOOL` e depois `@rollback_ops_kill_v1.sql`. O script não pode parar no bloco S1 (`ORA-20001` quer dizer que o v1 não ficou VALID com 4 argumentos; nesse caso, PARAR e acionar o responsável). Conferir `DBA_ERRORS` vazio, VALID, `DBA_ARGUMENTS` com 4 linhas e o grant (consultas do `roteiro_ensaio_4_1.md`, passo 5).
4. **Sem `git revert`:** o Python v2 com o gate desligado não chama o PKG. O kill fica indisponível até nova decisão.

A ordem (1 antes de 3) evita PLS-00306, que daria resultado desconhecido. A ordem (2 antes de 3) preserva a conferência (correção do C7 do plano `1.11-janela-ajustes`, A1). Saída em `jr_rollback.txt`.

## Depois

A sessão principal confere as saídas e registra no GOVERNANCA_LOG o início e o fim da janela e o veredito. Fecha o plano e acrescenta as lições ao PROCESSO §7.
