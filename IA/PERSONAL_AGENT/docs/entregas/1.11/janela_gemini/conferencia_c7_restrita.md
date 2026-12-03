# C7 restrita de 1.11-janela-gemini (delta `9533f66..091202c`)

- **Agente:** `seguranca`, claude-opus-5-5. Só leitura; nada conectado ao Oracle; sem `ORACLE_SANDBOX`.
- **Veredito:** **CONFORME.** O delta fecha F1, F2, F3 e F5 do `conferencia_c7.md` e não abre caminho novo de kill nem de credencial. Há duas correções de texto **recomendadas antes da janela** (A1 e A2, fora do §2) e um residual para o responsável (A3). F4 e R3 seguem fora, pendentes do responsável.

## 1. Fatos verificados agora (HEAD `091202c`)

- `git diff --stat 9533f66..091202c`: 7 arquivos; código de produção e `db/` intocados. Mudam só `roteiro_janela.md`, o comentário de `C_audita.sql:4-5`, `tests/test_roteiros_janela.py`, o plano, o GOVERNANCA_LOG e as entregas do C7.
- `pytest -q tests/test_roteiros_janela.py tests/test_sql_ascii.py` (sem `ORACLE_SANDBOX`): **115 passed**. O `c7fix_controle_negativo.txt` (HEAD `9533f66`): 6 failed, 85 passed. O `mut_c7g_rot.md`: 8/8 DETECTADAS.
- Sonda PowerShell 7.7.0 no scratchpad, com arquivos fictícios: `Select-String -Path <ausente>, a.json ... -ErrorAction Stop` dá `ItemNotFoundException`. Com o ausente **no meio** e um match no primeiro, também dá o erro **sem imprimir o match**: os caminhos são resolvidos antes da busca.
- `Test-Path`, sem ler conteúdo: `%APPDATA%\Code\User\settings.json` True; `Workspace\.vscode\settings.json` True; `PERSONAL_AGENT\.vscode\settings.json` True; `Workspace\IA\.vscode\settings.json` False; `Code - Insiders` False. Nenhum `*.code-workspace` nas três pastas.

## 2. Veredito por achado

| Achado | Veredito | Linhas |
|---|---|---|
| F1 | **fechado** | `roteiro_janela.md:144`, com `-match 'main\.py|src\.main|app\.py'`. Fonte única: o passo 6 (`:94`) remete a ele e não repete o padrão. `test_c7_f1_*` extrai o padrão do corpo e exige uma única ocorrência (`test_roteiros_janela.py:165-166`). O padrão antigo não sobra em nenhum outro arquivo versionado, fora as entregas e o histórico. |
| F2 | **fechado** (ver A1 e A2) | `:94` (o passo 6 confere processos e VS Code na raiz do projeto); `:146` (três caminhos, `-ErrorAction Stop`, erro tratado como falha). Pela sonda, o `Stop` falha fechado: um arquivo ausente nunca vira "sem resultado". |
| F3 | **fechado no cenário do C7** (t0 antigo de outra pasta); ver A3 | `:96` (7c na pasta da rodada, `referencia` = `T0 (t0.sql)` e `inicio_da_lista` = t0 anotado); `:130` (mesma condição antes de "fecha como sucesso", em ordem travada por `test_roteiros_janela.py:662-671`). Os formatos batem: `t0_janela.sql:18` grava `FF6`, e `conferencia_janela.sql:40` faz `TO_TIMESTAMP` e `TO_CHAR` com `FF6`. |
| F5 | **fechado** | `:60`, `:66` e `C_audita.sql:4-5`. |

**Pontos pedidos:**
- **A 7c amarrada ao t0 trava a janela sem saída?** Não. Se a 7c não puder valer (por exemplo, `t0.sql` apagado), o passo 7 não fecha, e o limite de 30 minutos (`:103`) leva ao rollback. O passo 2 do rollback aceita o `j7_conferencia_janela.txt` gravado, qualquer que seja a `referencia` (`:119`, `:149`). Isso falha fechado. Ver a observação O1.
- **`-ErrorAction Stop` sem arquivo de usuário:** falha fechado, mas sem saída escrita (A2).
- **O padrão novo em célula de tabela:** não acontece. O `|` do regex está no item de lista `:144`, fora da tabela. A célula do passo 6 (`:94`) só remete ao passo 1 do rollback. O `_passos()` lê a célula certa: o mutante `M_C7_F2_PASSO6_SEM_PROCESSOS` sai DETECTADO.

## 3. Expectativas alteradas: justificadas, nenhuma enfraquecida

1. **`test_g4_conferencia_7c_salva_e_encerrada:611-615`.** O `c7[2]` novo contém o texto antigo inteiro e acrescenta a condição do t0 (F3). Também passa a exigir "na pasta da rodada".
2. **`test_g5_passo7_desconhecido...:664-665`.** É só um marco a mais, em ordem, antes de "fecha como sucesso". É aditivo.
3. **`test_g5_rollback_passo1...:692-703`.** O regex e o `Select-String` antigos foram trocados pelos novos, que são superconjuntos (mais um padrão, mais um caminho, mais o `Stop`). A frase do erro como falha foi acrescentada, e o `assert not re.search(...)` continua.

## 4. Achados novos

### A1 (baixa; recomendado antes da janela): o critério do passo 6 não cobre as conferências novas

- **Linha:** `roteiro_janela.md:124`. A "Situação" do 6 cobre só o perfil e o aviso "HABILITADO". O `:94` passou a exigir também processos e VS Code, mas não há ação para três casos:
  - processo que não é do passo 3;
  - `settings.json` que cita a variável;
  - erro do `Select-String`.
- **Cenário:**
  1. No passo 6, aparece uma CLI antiga (gate ligado) ou um `settings.json` com a variável.
  2. Sem linha na tabela, o operador pode seguir para o 7.
  3. O cenário do F2 volta: um HITL nessa CLI vira a "última tentativa de STARTUP_KILL" da 7c.
  4. Exige aprovação humana, então não é kill autônomo.
- **Mudança mínima:** acrescentar à "Situação" da linha 6, mantendo o prefixo que `test_g4_criterios...:629` procura: "ou a conferência de processos mostra processo que não é do passo 3, ou algum `settings.json` cita a variável, ou o `Select-String` dá erro". Na "Ação": "parar o processo (`Stop-Process`), tirar a variável do `settings.json` e repetir o 6".
- **Teste:** em `test_g4_criterios...`, a linha `uma("| 6 | A variável está no perfil (User ou Machine)")` deve conter "processo que não é do passo 3", "`settings.json` cita a variável", "`Select-String` dá erro" e "`Stop-Process`".
  - **Controle negativo:** cai no HEAD, porque o texto não existe.
  - **Mutante `M_C7R_A1_SEM_PROCESSO`:** tira a primeira cláusula. Deve sair DETECTADO.

### A2 (baixa; recomendado antes da janela): arquivo que não existe trava o passo 1 do rollback e o passo 6

- **Linha:** `:146`. O texto diz: "Erro de arquivo não encontrado ... conferir o diretório atual e repetir". Se um dos três arquivos não existir de fato, o erro se repete para sempre, e o `:148` proíbe começar o passo 3.
  - Hoje os três existem nesta máquina (verificado).
  - Basta faltar o `settings.json` do usuário noutra máquina, ou alguém apagar `Workspace\.vscode\settings.json`.
- **Efeito:** falha fechado. O gate está desligado e o v2 continua instalado sem uso (`:149`, `:151`). Mas não há saída escrita, e o rollback fica parado.
- **Mudança mínima:** "Se o erro se repetir com `Test-Path src\main.py` True (diretório certo), o caminho cujo `Test-Path` der False não existe e não injeta a variável: tirá-lo do `-Path`, repetir e anotar no `j_veredito.md`."
- **Teste:** `_corpo_rollback_passo1()` contém "`Test-Path src\main.py`" e "tirá-lo do `-Path`".
  - **Controle negativo:** cai no HEAD.
  - **Mutante:** remove a frase. Deve sair DETECTADO.
- **Contra-ataque:** tirar um caminho que existe, com o diretório errado, é impossível com o `Test-Path src\main.py` True: os relativos resolvem a partir da raiz do projeto.

### A3 (residual; PENDENTE APROVAÇÃO): a condição de `dt_evento` do F3 não entrou

- **Fato:** a mudança mínima do F3 (`conferencia_c7.md:100`) incluía duas exigências:
  - "a última tentativa de STARTUP_KILL tem `dt_evento` depois do início do passo 7";
  - "Se não tiver: tratar como NAO ENCERRADA".

  A correção aplicou só a amarração ao t0. O mutante previsto, `M_C7_F3_DECISAO1_SEM_DT`, virou `..._SEM_T0`. O plano (`:355-358`) não registra o motivo.
- **Cenário restante:**
  1. Outra chamada de STARTUP_KILL acontece entre o t0 e o passo 7, por exemplo de um processo que escapou do passo 6 ou de outra estação. Que a credencial seja usada fora desta máquina é inferência, não verificado.
  2. O passo 7 dá resultado desconhecido sem linha de auditoria.
  3. A decisão 1 fecha com uma ENCERRADA que não é do v2 do pytest.
- **Por que não é trivial:** a `ref_aprovacao` do pytest é `uuid4().hex` (`tests/test_oracle_kill.py:2416`) e não se distingue da do agente. A auditoria não traz o usuário alvo. A comparação de horário exige a hora do servidor no início do passo 7, porque o `dt_evento` é do servidor.
- **Decisão do responsável:**
  - (a) aceitar o residual, porque os passos 3 e 6 excluem o chamador local;
  - (b) acrescentar um carimbo de servidor antes do passo 7 (um segundo `t0`) e exigir `dt_evento` posterior a ele na decisão 1.

## 5. Observação (sem correção exigida)

- **O1.** Exigir `referencia` = T0 recusa também a âncora. Na rodada, a âncora é sempre posterior ou igual ao t0: a parte 2 faz DDL no pacote depois do `t0_janela.sql`. Ou seja, a âncora não traz a tentativa antiga do cenário do F3.
  - Aceitar "`inicio_da_lista` >= t0 anotado" daria saída quando o `t0.sql` se perder.
  - Uma DDL depois do passo 7 esvazia a lista, e isso continua falhando fechado (`conferencia_janela.sql:65`).
  - Como a regra atual já tem saída (o limite e depois o rollback), a troca é opcional.

## 6. Fora do escopo

F4 e R3 continuam pendentes do responsável (`conferencia_c7.md:106-114`, `:133`). O C8 final confere a suíte completa: o esperado é 1969 + 3 = 1972 passed e 32 skipped. Isso é inferência pela contagem dos testes novos, não verificado aqui.
