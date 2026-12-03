# C7 de 1.11-janela-gemini (conjunto `8203763..9533f66`)

- **Agente:** `seguranca`, claude-opus-5-5. Só leitura; gravado só este arquivo. Sem banco, sem `.env`, sem `ORACLE_SANDBOX`.
- **Veredito:** **NÃO CONFORME (só roteiro e testes; nenhuma mudança em SQL, `db/`, `registry/` ou código do §2).**
  - G1, G2, G3, G6, G7, G8 e G9 fecham J-02, J-04, J-05, J-06, J-07, J-08 e J-09 no que foi pedido.
  - G4 e G5 fecham J-01 e J-03 só em parte: F1, F2 e F3.
  - Nenhum caminho novo de credencial. Nenhum caminho novo de kill autônomo: todo kill do agente ainda exige HITL e o gate.
  - O caminho novo de **falso sucesso** é o F3. Ele vem da decisão 1 (G5) combinada com o t0 (G6).
- **Guarda:** duas buscas recursivas foram barradas (R2: grep e Grep na raiz). Parei e refiz com caminho limitado (`README.md`, `src/main.py`), sem contorno.

## 1. Veredito por achado da revisão (linhas conferidas agora, HEAD `9533f66`)

| J | Veredito | Onde (agora) |
|---|---|---|
| J-04 | fechado | Cabeçalho `WHENEVER OSERROR/SQLERROR EXIT` + `SET DEFINE ON` + `SET ESCAPE OFF` em `A_gera_defs.sql:11-14`, `B_chama.sql:8-11`, `C_audita.sql:7-10`, `conferencia_janela.sql:10-13`, `conferencia_r_s3.sql:10-13` e `t0_janela.sql:9-12`. Releitura da ref: `B_chama.sql:90-96` (`-20004` antes da chamada). Sentinela da ref: `:23`. |
| J-05 | fechado (1)(2)(3)(4); residual R3 | `A_gera_defs.sql:33-38` (aspas, `CHR(38)`, `CHR(10)`, `CHR(13)`, `username = 'STARTUP_DIAG'`); `B_chama.sql:28-33` (`-20005` logo depois do `@defs.sql`); `VERIFY ON` só em `:100-118`. |
| J-06 | fechado | Nenhum `EXCEPTION` no B; `UNDEFINE confirma` em `:61`, logo antes do `ACCEPT` (`:62`, uma linha, sem `DEFAULT`); nenhum `COLUMN` depois do `@defs.sql`. Uma resposta injetada no `ACCEPT` só vem do próprio operador, e ele já pode digitar `SIM`. |
| J-02 | fechado no SQL; **F4** (evidência, P2) | `conferencia_janela.sql:47-56` projeta `status_sessao`, separa KILLED e NAO KILLED e mostra a `mensagem`. |
| J-08 | fechado | Consultas exatas travadas (`test_g7_*`); `C_audita.sql:28,31`. Ver também o F5 (texto). |
| J-09 | fechado | `conferencia_r_s3.sql:43-58`; o `ERRO_ORACLE` (`:51`) fica antes do `s.presente = 1` (`:52`). |
| J-07 | fechado; residual R1 | `gera_defs_r_s3.ps1:23-30` (`try/catch` por linha), `:36-40` (INTENCAO só com `-IdIntervencao`), `:58-61` (hora local do texto bruto). |
| J-01 | **parcial: F2** | Ordem nova `3 → ▶ → 4–5 → 6 → 7 → 7c → ■ → 8 → 9` em `roteiro_janela.md:91-99`. Comandos em PowerShell. O passo 6 confere só o perfil. |
| J-03 | **parcial: F1 e F3** | `roteiro_janela.md:130` (desconhecido), `:139` (ordem 1 → 2 → 3), `:143-148` (passo 1 do rollback). |

**Ordem do roteiro.** Os passos 6 a 9, o ▶, a 7c e o rollback 1 → 2 → 3 estão coerentes. Conferido:
- O ▶ roda `@t0_janela.sql` e depois a parte 2 **na mesma sessão**, que herda o cabeçalho do t0.
- A parte 2 (`item6/ops_kill_v2_migracao_parte2.sql`) não tem `&`, `@` nem `SPOOL`. Ela define o próprio `WHENEVER SQLERROR` (`:8`). Por isso a herança de `OSERROR EXIT`/`DEFINE ON` não muda o comportamento dela.
- A frase do passo 2 do rollback ("já com o gate desligado") e o caminho do desconhecido (conferência salva antes do passo 1) não conflitam na prática: a CLI e a Web estão sem o gate desde o passo 3, e nada roda na janela do pytest.

## 2. Achados

### F1 (corrigir antes da janela; J-03(3)): o filtro de processos do passo 1 do rollback não acha a CLI iniciada como arquivo

- **Linha:** `roteiro_janela.md:144`, com `-match 'src\.main|app\.py'`. O teste trava esse texto literal em `tests/test_roteiros_janela.py:687`.
- **Fato:** `src/main.py:15-20` coloca a raiz e `src/` no `sys.path` "independentemente do diretório de execução". Portanto `python src\main.py`, `python main.py` (com o diretório atual em `src`) e o "Run Python File" do VS Code (`python.exe c:/.../src/main.py`) sobem a CLI.
- **Sonda** (sessão deste agente, PowerShell, só `-match` sobre texto):

  ```
  python -m src.main                               -> True
  python src\main.py                               -> False
  "C:\venv\Scripts\python.exe" c:/proj/src/main.py -> False
  python main.py                                   -> False
  streamlit run app.py                             -> True
  ```
- **Cenário:**
  1. Uma CLI antiga, iniciada pelo VS Code com `OPS_KILL_PKG_VERSAO=2`, sobrevive ao passo 1 do rollback.
  2. A conferência de processos mostra só os processos novos.
  3. Roda o passo 3, e o v1 volta a ser o pacote instalado.
  4. Um HITL aprovado nessa CLI dá PLS-00306 e um resultado desconhecido, com e-mail e INTENCAO/RESULTADO no log. É exatamente o J-03(3).
  5. Não há kill: o v1 não compila a chamada de 9 argumentos.
- **Mudança mínima:** usar `-match 'main\.py|src\.main|app\.py'`. Um falso positivo (outro `main.py`) só aparece na lista e é conservador. É expectativa alterada de propósito em `:687`.
- **Teste:** `test_c7_f1_filtro_de_processos_acha_todas_as_subidas`.
  - Extrai do corpo do passo 1 o padrão entre `-match '` e `'`.
  - Compila com `re.IGNORECASE`.
  - Exige casar `python -m src.main`, `python src\main.py`, `"C:\venv\Scripts\python.exe" c:/proj/src/main.py`, `python main.py`, `streamlit run app.py` e `python -m streamlit run C:\x\app.py`.
  - Exige não casar `python -m pytest -q tests/test_oracle_kill.py`.
  - **Controle negativo:** no HEAD, cai em 3 das 6 formas.
  - **Mutante `M_C7_F1_REGEX_ANTIGO`:** volta o padrão para `src\.main|app\.py`. Deve sair DETECTADO.

### F2 (corrigir antes da janela; J-01(b)): o passo 6 não confere processos antigos nem o terminal do VS Code, e a conferência do VS Code depende do diretório atual

- **Linhas:**
  - `roteiro_janela.md:94`: o "Conferir" do passo 6 cobre só o perfil User e Machine e "CLI e Web abertas sem HABILITADO". Esse aviso só aparece na subida.
  - `:146`: `".vscode\settings.json"` é relativo.
- **Fato (sonda deste agente):**
  - Com o diretório atual fora da raiz, o `Select-String` com um caminho inexistente só escreve um erro não terminante e não devolve linha. Assim, "sem resultado" fica satisfeito ao pé da letra.
  - Existem `Workspace\.vscode\settings.json` e `PERSONAL_AGENT\.vscode\settings.json` (`Test-Path`: True e True). O roteiro só confere o segundo, e só se o diretório atual for a raiz do projeto.
  - Pelo `:62`, a pasta da rodada fica fora do projeto.
- **Inferência:** a raiz do git é `Workspace/`, então o VS Code pode ser aberto nela. Não abri o conteúdo dos `settings.json`.
- **Cenário:**
  1. Entre o ▶ (v2 instalado) e o passo 9, uma CLI ou Web antiga, ou uma nova aberta por um terminal do VS Code com `terminal.integrated.env.windows`, tem `kill_habilitado()` True (`oracle_dba.py:361`).
  2. Um HITL aprovado nela faz um kill real por STARTUP_KILL.
  3. Esse kill vira a "última tentativa de STARTUP_KILL" da 7c (R2).
  4. Exige aprovação humana, então não é autônomo. É o caminho (b) do J-01 que o G4 fechou só para o perfil.
- **Mudança mínima:** no "Conferir" do passo 6, as mesmas três conferências do passo 1 do rollback, com o padrão do F1. Só podem aparecer os processos com `CreationDate` do passo 3.
- **Mudança no `Select-String` dos dois lugares:** fixar "na raiz do projeto", acrescentar `"..\..\.vscode\settings.json"` (a raiz do `Workspace`) e usar `-ErrorAction Stop`.
- **Teste:** estender `test_g4_gate_so_na_janela_do_pytest_e_no_passo_9`. Ele passa a exigir em `passos["6"][2]`:
  - o `Get-CimInstance` com o padrão novo;
  - o `Select-String` com os três caminhos e `-ErrorAction Stop`.

  O mesmo `Select-String` passa a valer em `test_g5_...:691`, com a expectativa alterada de propósito.
  - **Controle negativo:** cai no HEAD.
  - **Mutantes:** `M_C7_F2_PASSO6_SEM_PROCESSOS` (remove o `Get-CimInstance` do passo 6) e `M_C7_F2_SEM_ERRORACTION` (remove `-ErrorAction Stop`). Os dois devem sair DETECTADOS.
- **Residual:** um `*.code-workspace` com `settings` e o `python.envFile`/`useEnvFile` da extensão Python podem injetar a variável sem passar por esses arquivos. Ela entra no `os.environ` antes da subida, e então `app.py:102` e `main.py:87` a tratam como do shell. O aviso "HABILITADO" na subida continua sendo a rede de segurança para os processos novos. B5 (gate técnico) segue no backlog.

### F3 (corrigir antes da janela; caminho novo da decisão 1 com o G6): a 7c não amarra a linha lida à rodada

- **Linhas:**
  - `roteiro_janela.md:96`: o "Conferir" da 7c diz "a última tentativa de STARTUP_KILL é a do passo 7", sem dizer como saber disso. Está travado literal em `test_roteiros_janela.py:609`.
  - `:130`: a decisão 1, "ENCERRADA, com a sessão ausente: fecha como sucesso, sem repetir o kill".
  - `conferencia_janela.sql:16-21`: `@t0.sql` sob `OSERROR CONTINUE`, que lê o `t0.sql` **do diretório atual** do SQL\*Plus.
  - A linha 7c não diz "na pasta da rodada" (só `:114` diz).
- **Cenário:**
  1. A sessão da 7c é aberta numa pasta com um `t0.sql` antigo, de um ensaio do G6 ou de outra rodada. A lista começa antes e inclui tentativas antigas de STARTUP_KILL, por exemplo as ENCERRADA do ensaio 4.1, no mesmo MODELO (`:7`, `:10`).
  2. O passo 7 dá `failed` desconhecido **sem linha de auditoria**, por exemplo com a conexão perdida antes do registro.
  3. A última linha é uma ENCERRADA antiga, com a sessão ausente.
  4. A decisão 1 fecha a janela como sucesso sem nenhum kill do v2.
  5. O aviso "Nenhuma linha depois de um resultado desconhecido" (`conferencia_janela.sql:65`) não dispara, porque há linha.
- **Mudança mínima (roteiro):**
  - Na 7c e na linha do desconhecido: "`referencia` = `T0 (t0.sql)` e `inicio_da_lista` igual ao t0 anotado no `j_veredito.md`; a última tentativa de STARTUP_KILL tem `dt_evento` depois do início do passo 7. Se não tiver: tratar como NAO ENCERRADA (sem decisão 1)."
  - Na 7c: acrescentar "na pasta da rodada".
- **Teste:** `test_g4_conferencia_7c_salva_e_encerrada` passa a exigir o novo `c7[2]` (expectativa alterada de propósito). `test_g5_passo7_desconhecido_...` passa a exigir a mesma condição antes de "**fecha como sucesso**".
  - **Controle negativo:** cai no HEAD.
  - **Mutantes:** `M_C7_F3_7C_SEM_T0` (remove a condição do `c7[2]`) e `M_C7_F3_DECISAO1_SEM_DT` (remove a condição da linha `:130`). Os dois devem sair DETECTADOS.

### F4 (PENDENTE APROVAÇÃO, P2): "sessão ausente" não é evidência independente no caminho do pytest

- **Fato:** `tests/test_oracle_kill.py:2421-2425` fecha `conn_alvo` no `finally`. Depois do pytest, a sessão alvo some com ou sem o kill.
  - Com `status_codigo` ENCERRADA ou MARCADA, a conclusão é sempre ENCERRADA (`conferencia_janela.sql:49`).
  - O ramo "MARCADA, AINDA PRESENTE" da `:125` e o "com a sessão ausente" da `:130` ficam quase inalcançáveis no pytest.
  - A prova real é o `status_codigo` gravado pelo pacote.
- **Não abre kill.** Decisão do responsável, sem decidir por ele:
  - (a) aceitar e escrever isso na 7c ("no pytest, a ausência é esperada; vale o `status_codigo`");
  - (b) tarefa própria para o teste conferir a ausência antes do `close` (P2 manteve o teste fora do escopo).

### F5 (texto, baixa)

- `roteiro_janela.md:60` ("Se a C mostrar `NAO_DEFINIDO`") e `C_audita.sql:4` ("as consultas falham ou não acham linha") estão desatualizados desde o G1. Sem `ref.sql` ou `defs.sql`, a C encerra por erro de SO (`g1_ensaio.txt`). Deve ficar "se a C encerrar com erro de arquivo ou mostrar NAO_DEFINIDO".
- `:66` ("desde a instalação do pacote") também está desatualizado: depois do G6, vale o t0 ou a âncora.
- **Mutante:** dispensável. Um teste de presença da frase nova basta.

## 3. Residuais (sem correção agora)

- **R1 (J-07, modo padrão).** O gerador não avisa sobre uma INTENCAO órfã mais recente que a desconhecida escolhida (`gera_defs_r_s3.ps1:42`).
  - Mitigação verificada: na próxima subida, `reconciliar_intencoes_orfas` anexa uma RESULTADO `NAO_CONCLUIDA` com `resultado_desconhecido=True` (`oracle_dba.py:1744-1770`), que o `-Last 1` pega.
  - Lacuna: só entre a queda e a próxima subida, ou com falha de registro sem nova subida.
  - Inferência: o timestamp da RESULTADO reconciliada é o da reconciliação, então "não bate com a tela" e o `-IdIntervencao` devolve a mesma linha. Sugestão de texto no `:70`.
- **R2 (ps1).**
  - `:57` grava o `r_s3_defs.sql` antes do `Parse` da `:61`: um timestamp ilegível derruba o script depois da gravação, sem a linha de resumo.
  - Um `throw` antes da `:57` deixa na pasta o `r_s3_defs.sql` da conferência anterior. Isso já existia antes do G9; a exibição dos 4 valores no SQL mitiga.
  - Sugestão: `Remove-Item r_s3_defs.sql -ErrorAction SilentlyContinue` no início.
  - O `-notmatch '^[0-9a-f]{32}$'` (`:47`) não diferencia maiúsculas (`-cnotmatch` diferenciaria). Os ids vêm minúsculos do Python, e o efeito seria SEM REGISTRO, o que é conservador.
- **R3 (cabeçalho, inferência, não ensaiado).** O cabeçalho não neutraliza outros ajustes de `login.sql`/`glogin.sql`:
  - `SET TERMOUT OFF` esconderia a lista dos 7 valores antes do `ACCEPT`, o que enfraquece o ponto de parada;
  - `SET ECHO ON` ecoa comandos no `ref.sql`, mas a releitura (`-20004`) e o erro de compilação falham fechado;
  - `SQLTERMINATOR OFF` deixaria o `defs.sql` vazio, e a janela B para no `-20005`.

  Proposta, se o ensaio confirmar: acrescentar `SET TERMOUT ON` e `SET ECHO OFF` ao cabeçalho comum dos 6 scripts (teste do cabeçalho idêntico).
  - **Ensaio para a sessão principal (sem banco):** o SQL\*Plus não está no PATH deste agente. Com `sqlplus -S -L /nolog`, rodar na pasta de rascunho um `login.sql` com `SET TERMOUT OFF` e `SET ECHO ON` (via `SQLPATH`) e um `p.sql` com `DEFINE sid = 123`, `DEFINE sid`, `UNDEFINE confirma`, `ACCEPT ... PROMPT`, `SPOOL r.sql`, `PROMPT DEFINE ref = abc` e `SPOOL OFF`, com `echo SIM |`. Registrar se o valor e o prompt aparecem e o conteúdo do `r.sql`.
- **R4.** Um processo local que escreva no `ref.sql` entre o `SPOOL OFF` e o `@ref.sql` (`B_chama.sql:83-90`) poderia redefinir `sid` ou `username` depois da trava `-20005`. Isso é evasão deliberada local, fora do modelo, e a pasta é local por `:62`.
- **Sem achado de credencial:** a busca por `password`, `senha`, `pwd=`, `ORACLE_PASSWORD` e conexão `usuario/...@host:porta` em `janela_gemini/` só achou arquivos `mut_gemini_base_*`, que não estão no range. A busca deu um falso positivo de texto (`mut_gemini_base_a.md:13`, "PASSOU").

## 4. Para a sessão principal

- F1, F2, F3 e F5 são roteiro e testes, fora do §2: um commit de correção, seguido de C8 e de uma C7 restrita ao delta.
- **Expectativas alteradas de propósito:** `test_roteiros_janela.py:609`, `:687` e `:691`.
- Os mutantes estão descritos acima, para o `controle_mutacao.py`.
- **PENDENTE APROVAÇÃO:** F4 (a ou b) e R3 (rodar o ensaio e decidir o cabeçalho).
