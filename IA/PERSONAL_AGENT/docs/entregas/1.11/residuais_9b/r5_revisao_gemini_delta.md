# Revisão adversarial (delta): passo 9b do roteiro da janela, depois das correções

- **Pedido:** `docs/entregas/1.11/residuais_9b/r5_pedido_revisao_gemini_delta.md` (plano `1.11-residuais-9b`, passo 2 com emenda E1/E1a).
- **Base inspecionada:** `HEAD` `1200ec7` (texto e testes consolidados em `0b816c5`, comparados a `e9afcb9`; C3 já commitado em `2f5cce7`).
- **Escopo verificado (somente leitura):**
  - `git diff e9afcb9..1200ec7 -- docs/entregas/1.11/sqlv2/roteiro_janela.md` (linhas 15, 46, 101–108, 129, 146–151, 170–171, 173 e 183);
  - `tests/test_roteiros_janela.py` (`test_c7_c1_*`, `test_r5_*`, `test_c7p2_*`) e `tests/test_web_loopback.py` (`test_r5_06_*`);
  - código e scripts citados: `app.py`, `src/tools/oracle_dba.py`, `docs/entregas/1.11/sqlv2/conferencia_r_s3/gera_defs_r_s3.ps1`, `conferencia_r_s3.sql`, `conferencia_janela.sql`;
  - contexto: `p3_triagem_gemini.md`, `p2/conferencia_p2.md`, `p2/conferencia_p2_restrita.md`.
- **Execução:** 100% offline, sem Oracle, sem `.env`, sem `ORACLE_SANDBOX`, sem alteração em arquivos versionados. Sondas nos dois motores PowerShell (`pwsh 7.7.0` e `powershell 5.1`) e mutantes rodaram em cópias isoladas (`git archive 1200ec7`) fora do repositório e fora do `%TEMP%` compartilhado, integralmente apagadas ao final (`COPIA_APAGADA: True`).

---

## Resumo executivo

**Veredito:** **SEM ACHADO BLOQUEANTE ABERTO.** Os **4 bloqueantes** e demais achados da revisão anterior (`R5-01` a `R5-11`) foram fechados no texto (permanecendo apenas o residual técnico já registrado de `R5-02` no código Python).

O delta introduziu **1 achado maior (`D-01`)** — colisão de reexecução/sobrescrita de `j9b_conferencia_janela.txt` entre a linha 129 `(4)` e a linha 170 `(2b)` — e **4 achados menores (`D-02` a `D-05`)**. A correção de `D-01` (uma cláusula curta na linha 170 `(2b)`) é recomendada antes da janela, mas não há achado bloqueante aberto.

| Severidade | Quantidade | IDs |
|---|---|---|
| **bloqueante** | 0 | — |
| **maior** | 1 | `D-01` |
| **menor** | 4 | `D-02`, `D-03`, `D-04`, `D-05` |

| ID | Severidade | Pergunta | Linha (`HEAD` `1200ec7`) | Resumo |
|---|---|---|---|---|
| `D-01` | **maior** | P2, P5, P6 | `roteiro_janela.md:129,170`; `test_roteiros_janela.py:1332-1339,1617-1638` | Quando o banner ✅ aparece mas as conferências da linha 129 `(4)` não fecham como `ENCERRADA`, seguir a linha 170 `(2b)` literalmente reexecuta `(2)–(4)`, **sobrescreve** o `j9b_conferencia_janela.txt` (e `_r2.._r4`) já gravado, pode virar falso `ENCERRADA` se o PMON limpar uma `MARCADA` entre a 3ª repetição e o `(2b)`, e duplica as 3 repetições |
| `D-02` | **menor** | P1, P3 | `roteiro_janela.md:104-108,129`; `test_roteiros_janela.py:1510-1544` | Comando `"Achar a ref"` descarta linha JSON truncada sem `Write-Warning`; em `SEM_STOP` (como o operador roda), `timestamp` inválido na última `INTENCAO` ainda emite a `INTENCAO` anterior; falta citar `-Log` para `gera_defs_r_s3.ps1` quando `AGENTDBA_LOG_DIR` está no `.env` e esclarecer que o `RESULTADO` da `ref` é confirmado pela saída de `(3)` |
| `D-03` | **menor** | P4 | `roteiro_janela.md:170,171` | Ambiguidade na falha de SMTP com kill `ENCERRADA` ("o kill vale" vs retomada "sem o gate até a decisão"); gatilhos pré-`✅` (`alvo diferente`, `SMTP`, sem `"HABILITADO"`) e spinner > 3 min ausentes da lista `Infra ou LLM` (caem em "Na dúvida: contrato"); `Pacote INVALID` não cita `status = INVALID` da 1ª consulta de `conferencia_janela.sql` |
| `D-04` | **menor** | P5, P6 | `roteiro_janela.md:129,151,170` | Pior caso somado (12 min HITL + 5 min TTL + 3 min spinner + 3 min repetições) excede "cerca de 12 min" sem explicitar que 12 min é o teto do cartão HITL; `@conferencia_r_s3.sql` em `(3)` não nomeia `SPOOL j9b_conferencia_r_s3.txt`; linha 151 ainda cita apenas `j7_conferencia_janela.txt` em caso de aborto por erro |
| `D-05` | **menor** | P3, Testes | `roteiro_janela.md:170`; `tests/test_roteiros_janela.py:1322-1325,1534,1617-1659` | Em `pwsh 7` (`ConciseView`), imprimir `$erros` não mostra `ObjectNotFound` (só `$erros.CategoryInfo.Category`); teste da `ref` injeta `$ErrorActionPreference = 'Stop'` que não está no roteiro; 4/4 mutantes direcionados sobre o delta sobreviveram (`rc=0`, `146 passed`) |

---

## Achados detalhados

### `D-01` — Reexecução incondicional de `(2b)` na linha 170 sobrescreve `j9b_conferencia_janela.txt` já gravado na linha 129 `(4)`, pode fabricar falso `ENCERRADA` e duplicar as 3 repetições

- **Severidade:** `maior`
- **Linha:** `docs/entregas/1.11/sqlv2/roteiro_janela.md:129,170` (e `tests/test_roteiros_janela.py:1332-1339,1617-1638`)
- **Cenário concreto:**
  1. No passo 9b (`linha 129`), o operador aprova o kill e a tela mostra o banner verde `✅` (por exemplo, `MARCADA_PARA_KILL`, ou `ENCERRADA` com a sessão ainda em `GV$SESSION`, ou `campos_divergentes` não nulo / `ERRO_ORACLE` / `SEM REGISTRO`).
  2. Seguindo a coluna `"Conferir"` da linha 129, o operador executa `(2)`, `(3)` e `(4)`, gravando `SPOOL j9b_conferencia_janela.txt` — e, se deu `MARCADA, AINDA PRESENTE`, realiza as **3 repetições** a cada 1 minuto (`j9b_conferencia_janela_r2.txt`, `_r3` e `_r4`).
  3. Como continuou `MARCADA` após a 3ª repetição (ou não fechou como `ENCERRADA`), a linha 129 manda ir às linhas 9b dos critérios (`linha 170`, gatilho `"o banner ✅ aparece, mas as conferências da linha 9b dos passos não fecham como ENCERRADA"`).
  4. Na coluna `"Ação"` da linha 170, o operador faz `(2)` (para a Web e checa a 8501 — levando ~1–2 min) e chega em **`(2b)`**:
     > `(2b) sempre que o ✅ Aprovar Execução foi clicado, ou há dúvida se foi, fazer as conferências (2), (3) e (4) da coluna "Conferir" da linha 9b dos passos com a janela do alvo ainda aberta ... a conferencia_janela.sql salva em j9b_conferencia_janela.txt e, com MARCADA, AINDA PRESENTE, no máximo 3 repetições a cada 1 minuto`
  5. **Três efeitos colaterais concretos ao seguir `(2b)` literalmente:**
     - **Sobrescrita da prova:** `SPOOL j9b_conferencia_janela.txt` (sem `APPEND`) **sobrescreve** o `j9b_conferencia_janela.txt` (e `_r2.._r4`) já gravado na linha 129 `(4)` — colisão análoga à do M1, agora dentro do próprio 9b.
     - **Falso `ENCERRADA` na evidência:** se a sessão havia permanecido `MARCADA` nas 3 repetições da linha 129 (já classificada como `Contrato app↔PKG`) e o PMON concluir a limpeza durante o passo `(2)`, a nova execução de `SPOOL j9b_conferencia_janela.txt` em `(2b)` substitui a evidência original de `MARCADA` por **`ENCERRADA`**.
     - **Duplicação de repetições e estouro de tempo:** se ainda estiver `MARCADA`, `(2b)` autoriza mais 3 repetições (6 no total, +3 min além do teto).
- **Correção sugerida:**
  - Na linha 170 passo `(2b)`, acrescentar a guarda: **`"(se ainda não foram feitas e salvas na linha 9b dos passos; se já foram, não sobrescrever `j9b_conferencia_janela.txt` nem repetir as 3 conferências — seguir direto ao (3))"`**.
  - Cobrir essa guarda em `test_c7_c1_ordem_do_aborto_do_9b_painel_web_e_so_depois_o_exit` (ou `test_c7p2_m1_*`) e incluir o mutante `M_D1_REPETE_2B_SOBRESCREVENDO_J9B`.

---

### `D-02` — Comando `"Achar a ref"` silencia linha truncada, divergiu do teste em `SEM_STOP`, e faltou `-Log` / vínculo explícito do `RESULTADO`

- **Severidade:** `menor`
- **Linha:** `docs/entregas/1.11/sqlv2/roteiro_janela.md:104-108,129` (e `tests/test_roteiros_janela.py:1510-1544`)
- **Cenário concreto:**
  1. **Linha truncada silenciosa (comprovado em `pwsh 7.7.0` e `powershell 5.1`, caso `T3_INTENCAO_SEGUIDA_DE_TRUNC`):** em `roteiro_janela.md:105`, `try { $r = $bruta | ConvertFrom-Json } catch { $r = $null }` descarta qualquer JSON truncado com `rc=0` e `stderr` vazio — sem emitir `Write-Warning` (diferentemente de `gera_defs_r_s3.ps1:32`). Se a própria `INTENCAO` do 9b estiver truncada no fim do arquivo, o comando imprime silenciosamente a `INTENCAO` antiga (`111...`). O fluxo **ainda falha fechado** pela conferência humana do trio e da `hora_local` (`linha 108`), mas o operador não recebe aviso de que houve linha corrompida no log.
  2. **Diferença entre `SEM_STOP` (operador) e `COM_STOP` (teste):** `test_r5_comando_da_ref_roda_e_mostra_a_ultima_intencao:1534` antepõe `$ErrorActionPreference = 'Stop'` ao comando, o que não existe no bloco das linhas 104–106. Como comprovado no caso `T6_INTENCAO_TS_INVALIDO`, sem `Stop` um `timestamp` inválido na última `INTENCAO` emite erro no `stderr` e **ainda imprime a `INTENCAO` anterior** (`rc=0`), enquanto com `Stop` aborta sem saída (`rc=1`). (O Python sempre grava ISO-8601 válido em `oracle_dba.py:1621`, mantendo o risco baixo.)
  3. **`AGENTDBA_LOG_DIR` no `.env` sem menção a `-Log` para o gerador:** a linha 108 alerta que `AGENTDBA_LOG_DIR` no `.env` vale para a Web e não para o shell do operador; se o responsável descobrir que a Web grava em outra pasta, nem a linha 108 nem a linha 129 `(3)` lembram de passar `-Log <caminho>` (ou definir `$env:AGENTDBA_LOG_DIR` naquele shell de leitura) ao chamar `gera_defs_r_s3.ps1 -IdIntervencao <ref>`.
  4. **Como conferir `o RESULTADO da mesma ref` na linha 129 `(2)`:** o comando das linhas 104–106 filtra apenas `fase -eq 'INTENCAO'`. Quem efetivamente confirma se há `RESULTADO` para a `<ref>` (ou avisa `Sem linha RESULTADO desta intervencao no log`) é a saída de `gera_defs_r_s3.ps1 -IdIntervencao <ref>` no passo `(3)`.
- **Correção sugerida:**
  - Na linha 105: adicionar `Write-Warning` no `catch` quando `$bruta.Trim()` não for vazio (alinhado ao `gera_defs_r_s3.ps1:32`).
  - Na linha 108: acrescentar que, se a Web gravar em outra pasta via `.env`, informar `-Log <caminho>` no `gera_defs_r_s3.ps1 -IdIntervencao <ref>` (ou apontar `$log` / `$env:AGENTDBA_LOG_DIR` para essa pasta no shell de conferência).
  - Na linha 129 `(2)`/`(3)`: explicitar que a presença da linha `RESULTADO` (e `resultado_banco`) para a `<ref>` é conferida na saída impressa pelo `gera_defs_r_s3.ps1 -IdIntervencao <ref>` em `(3)` (se o gerador avisar `fase=INTENCAO`, falta a linha `RESULTADO` -> linha 170).

---

### `D-03` — Ambiguidade na falha SMTP com `ENCERRADA`, lacunas na lista de `Infra ou LLM` e cobertura de `INVALID` na linha 171

- **Severidade:** `menor`
- **Linha:** `docs/entregas/1.11/sqlv2/roteiro_janela.md:170,171`
- **Cenário concreto:**
  1. **Falha SMTP com kill `ENCERRADA` vs retomada `"sem o gate"` (`linha 171`):** a linha 171 determina `"SMTP: falha no envio com o kill ENCERRADA conta como Infra (o kill vale e a falha é registrada)"`, mas encerra a mesma célula com `"A CLI e a Web voltam a subir sem o gate até a decisão"`. Não fica claro se uma falha exclusiva de SMTP com kill validado como `ENCERRADA` mantém a Web no ar com o gate ligado (apenas registrando o incidente de Infra) ou exige derrubar a Web e aguardar decisão do responsável.
  2. **Gatilhos pré-`✅` e spinner > 3 min ausentes de `Infra ou LLM` (`linha 171`):** na linha 170, o operador pode abortar **antes do clique em `✅`** por `"o alvo mostrado no HITL não é o da janela A"`, `"a Web não mostra o aviso 'HABILITADO'"` ou `"falta o registro do aviso SMTP / 📧 Alertas HITL difere / a hora saiu da faixa avisada"`. Nenhum desses casos aparece na lista de `Infra ou LLM` da linha 171 (tampouco `"spinner por mais de 3 min depois do ✅"`), caindo por omissão na cláusula `"Na dúvida: conta como contrato"` — o que é seguro (falha fechada), mas rotula como suspeita de contrato `app↔PKG` abortos em que o PKG nunca foi acionado.
  3. **`Pacote INVALID` (`linha 171`):** `ORA-04063` e `ORA-06508` continuam listados dentro dos parênteses da 1ª frase de `Contrato app↔PKG` (cujo texto logo após os parênteses oferece "manter o v2") antes de serem excepcionados na frase seguinte (`Pacote INVALID`), e esta não cita o caso em que a 1ª consulta de `conferencia_janela.sql` (`SELECT object_type, status ... FROM sys.dba_objects`) revela `status = 'INVALID'` sem que `ORA-04063`/`ORA-06508` tenha aparecido na tela.
- **Correção sugerida:**
  - Na linha 171: (i) esclarecer no item **SMTP** se a falha só de SMTP com `ENCERRADA` mantém o gate ligado (registrando o desvio de Infra) ou também derruba o gate até decisão; (ii) incluir em **Infra ou LLM** (ou em categoria própria "Pré-requisito/HITL antes do ✅") o alvo divergente no cartão HITL, ausência do aviso `"HABILITADO"` antes do pedido e falha do pré-requisito SMTP (sem chamada ao PKG); (iii) em **Pacote INVALID**, incluir `"ou status INVALID na 1ª consulta da conferencia_janela.sql"` e referenciar `(para INVALID, ver abaixo)` no item de Contrato.

---

### `D-04` — Estouro do orçamento nominal de ~12 min no pior caso, ausência de `SPOOL` nomeado para `@conferencia_r_s3.sql` e linha 151 citando só `j7_`

- **Severidade:** `menor`
- **Linha:** `docs/entregas/1.11/sqlv2/roteiro_janela.md:129,151,170`
- **Cenário concreto:**
  1. **Aritmética do orçamento (`linha 129` vs `linha 170`):** todos os laços são limitados e sempre terminam em estado definido, mas o pior caso válido soma até **12 min** para o HITL abrir + até **5 min** (TTL de 300 s) de conferência antes do clique + até **3 min** de spinner pós-`✅` + até **3 min** de repetições de `MARCADA` (~20–23 min), ultrapassando os `"cerca de 12 min"`. Sem esclarecer que 12 min é o prazo de espera do cartão HITL (e que conferências/repetições vêm depois), o operador pode ficar em dúvida se deve interromper as conferências ao bater 12 min.
  2. **Arquivo de saída de `@conferencia_r_s3.sql` sem nome na linha 129 `(3)`:** a linha 129 diz `"cada saída salva em j9b_*.txt"` e lista na coluna `"Saída"` apenas `j9b_kill_prova.txt; j9b_conferencia_janela.txt (e _r2 a _r4, se houver repetição)`. O passo `(3)` (`@conferencia_r_s3.sql`) não mostra `SPOOL j9b_conferencia_r_s3.txt` / `SPOOL OFF` (nem `_r2.._r4` em repetição); um operador pode omitir o `SPOOL` de `(3)` ou gravá-lo por engano sobre `j9b_kill_prova.txt`.
  3. **Linha 151 desatualizada em relação à linha 147:** a linha 147 passou a prever `SPOOL jrb_conferencia_janela.txt` depois da 7c, mas a linha 151 ainda diz `"o j7_conferencia_janela.txt com o erro conta como gravado"` sem citar `jrb_conferencia_janela.txt`.
- **Correção sugerida:**
  - Na linha 129: explicitar que o prazo de 12 min refere-se à espera pelo cartão HITL (conferências e eventuais repetições de 1 min rodam até o desfecho definido, mantendo-se a checagem da faixa horária avisada antes do clique em `✅`); e nomear `SPOOL j9b_conferencia_r_s3.txt` (e `_r2.._r4`) no passo `(3)` e na coluna `Saída`.
  - Na linha 151: ajustar para `"o j7_conferencia_janela.txt (ou jrb_conferencia_janela.txt, depois da 7c) com o erro conta como gravado"`.

---

### `D-05` — Exibição de `$erros` no `pwsh 7` (`ConciseView`) oculta `ObjectNotFound` e cegueiras residuais dos testes do delta

- **Severidade:** `menor`
- **Linha:** `docs/entregas/1.11/sqlv2/roteiro_janela.md:170` e `tests/test_roteiros_janela.py:1322-1325,1534,1617-1659`
- **Cenário concreto:**
  1. **Sonda comprovada de `$erros` no `pwsh 7.7.0` vs `powershell 5.1`:** na linha 170 passo `(2)`, o roteiro exige `"$erros vazio ou só com a categoria ObjectNotFound"`, sem mostrar o comando para ler a categoria. Em `powershell 5.1`, imprimir `$erros` exibe `+ CategoryInfo : ObjectNotFound`; porém, em **`pwsh 7.7.0`** (modo `ConciseView` padrão), imprimir `$erros` mostra apenas a mensagem em português (`Nenhum objeto MSFT_NetTCPConnection correspondente encontrado...`) e **não exibe a palavra `ObjectNotFound`**. Só `$erros.CategoryInfo.Category` imprime `ObjectNotFound` nos dois motores.
  2. **Cegueiras residuais dos testes do delta:** `test_r5_comando_da_ref_roda_e_mostra_a_ultima_intencao:1534` injeta `$ErrorActionPreference = 'Stop'` que não está no comando do roteiro; e 4 mutantes direcionados (`M_D1` a `M_D4`, tabela abaixo) sobreviveram com `rc=0` (`146 passed`), incluindo explicitar sobrescrita de `j9b_conferencia_janela.txt` em `(2b)` (`M_D1`), remover `j9b_kill_prova.txt` da coluna `Saída` (`M_D2`), apagar a explicação de `AGENTDBA_LOG_DIR` na linha 108 (`M_D3`) e manter o gate ligado em falha SMTP na linha 171 (`M_D4`).
- **Correção sugerida:**
  - Na linha 170 passo `(2)`: citar explicitamente `$erros.CategoryInfo.Category` para conferir `ObjectNotFound` de forma igual no `pwsh 7` e no `powershell 5.1`.
  - Em `tests/test_roteiros_janela.py`: testar o comando `"Achar a ref"` também sem `$ErrorActionPreference = 'Stop'` (comportamento real do shell interativo) e adicionar travas para `D-01` e `M_D1`–`M_D4`.

---

## Respostas diretas às 6 perguntas

### 1. Cada achado `R5-01` a `R5-11` ficou fechado no texto novo?

| ID | Situação em `1200ec7` | Onde no texto novo | Observação |
|---|---|---|---|
| `R5-01` | **Fechado** | `roteiro_janela.md:101-108,129` | Comando da `ref` na última `INTENCAO`, `gera_defs_r_s3.ps1 -IdIntervencao <ref>` obrigatório, `conferencia_janela.sql` na pasta da rodada cruzando `ref_aprovacao` e trio. Apenas detalhe menor em `D-02` (`-Log` / confirmação do `RESULTADO` em `(3)`). |
| `R5-02` | **Fechado no texto** | `roteiro_janela.md:129,170` | Pasta nova, vazia e local fora do OneDrive; conferência de `defs.sql` não vazio com 7 `DEFINE` e `STARTUP_DIAG`; trio informado no chat; vedação ao botão `⚡ Testar Barreira HITL`; conferência dos 7 campos + instância antes do `✅`. Residual técnico no código Python segue registrado em `p3_triagem_gemini.md:33,51`. |
| `R5-03` | **Parcial (criou `D-01`)** | `roteiro_janela.md:129,170` | O `exit` passou para o fim (`(6)` e `(3)`), o passo 3 da R-S3 foi desativado no 9b, `MARCADA` ganhou teto de 3 repetições e `MARCADA_PARA_KILL` no banner verde foi coberto. **Falta:** em `170 (2b)`, impedir reexecução/sobrescrita de `j9b_conferencia_janela.txt` e novas 3 repetições quando a linha 129 `(4)` já rodou e salvou os arquivos (`D-01`). |
| `R5-04` | **Fechado** | `roteiro_janela.md:129,170,171` | TTL de 300 s (5 min) avisado; gatilhos cobrem turno sem cartão, `TIMEOUT` (ignorando "reconsultar" da tela), `"estado desconhecido"`, `"NÃO executada"`, falha de `RESULTADO`, spinner > 3 min, queda/`F5` pós-`✅`; `(2b)` obrigatório sempre que `✅` foi clicado ou há dúvida. |
| `R5-05` | **Fechado** | `roteiro_janela.md:9,15,129,170,171` | Pré-requisito 6 no topo (registrado no `GOVERNANCA_LOG` antes do ▶), faixa horária e `📧 Alertas HITL` conferidos, gatilho de aborto na linha 170, anotação do detalhe `"Notificação SMTP"` e aviso de acompanhamento. Apenas ambiguidade menor sobre gate em falha exclusiva de SMTP (`D-03`). |
| `R5-06` | **Fechado** | `roteiro_janela.md:171`; `test_web_loopback.py:87-94` | Manda fechar o shell do passo 9, subir em shell novo sem a variável com `streamlit run app.py --server.address 127.0.0.1 --server.port 8501`, conferir ausência de `"HABILITADO"` e fazer o passo 1 da seção Rollback; travado por teste. |
| `R5-07` | **Fechado** | `roteiro_janela.md:129,170`; `.streamlit/config.toml` (`2f5cce7`) | `C3` commitado em `2f5cce7`; aba única e limpa (`🗑️ Limpar Chat`, sem HITL pendente); `Ollama Local: Online`; vedação expressa à sessão principal e automação de navegador; aprovador humano identificado; nota para não esperar o spinner após `🛑 Abortar`. |
| `R5-08` | **Fechado** | `roteiro_janela.md:170` | R1 (`-ErrorVariable erros`, só `ObjectNotFound`) e R2 (`Get-CimInstance Win32_Process` validando `python.exe`/`streamlit.exe` + `app.py` antes do `Stop-Process`) presentes e travados. Apenas melhoria menor de citar `$erros.CategoryInfo.Category` para `pwsh 7` (`D-05`). |
| `R5-09` | **Fechado** | `roteiro_janela.md:147,171,173,183` | `Pacote INVALID` sem opção de manter v2 e proibição de recompilação estendida até a decisão; rollback pós-7c gravando em `jrb_conferencia_janela.txt`; eventos mapeados no D1. Pequenos ajustes em `D-03` e `D-04` (`linha 151`). |
| `R5-10` | **Fechado** | `roteiro_janela.md:46,129,173` | `exit` no passo `(6)` do sucesso, lembrete L57, `conn_startup_diag.sql` citando o alvo do 9b na linha 46, e linha 173 incluindo passos 8, 9 e 9b sem rollback automático com ordem `1 → 2 → 3`. |
| `R5-11` | **Fechado no escopo pedido** | `tests/test_roteiros_janela.py:1312-1659`; `test_web_loopback.py:87-94` | 11 testes novos + `test_r5_06_*` + testes de ordem e proibições contraditórias cobrem os 7 mutantes anteriores. Ficam 4 cegueiras residuais sobre o delta (`D-05`). |

### 2. O texto novo criou um caminho novo para:
- **Kill fora do alvo dedicado?** **Não.** Nenhuma instrução nova chama o PKG ou enfraquece a conferência dos 7 campos no cartão HITL (permanece apenas o residual técnico já conhecido de `R5-02`).
- **Aprovação que não seja humana?** **Não.** O texto passou a proibir expressamente sessão principal e automação de navegador tanto no pedido quanto no clique, com C3 já commitado em `2f5cce7`.
- **Segunda tentativa?** **Não.** O texto proíbe expressamente nova tentativa em toda conclusão, manda ignorar `"Peça ao agente para reconsultar a sessão"` no `TIMEOUT` e remove a remissão ao passo 3 da R-S3.
- **Falso `ENCERRADA` na evidência?** **Sim, em um caso de borda (`D-01`, maior):** se o banner `✅` aparecer, a linha 129 `(4)` esgotar as 3 repetições em `MARCADA` (salvando `j9b_conferencia_janela.txt` e `_r2.._r4`) e o PMON encerrar a sessão antes de o operador executar `(2b)` da linha 170, rodar `(2b)` literalmente com `SPOOL j9b_conferencia_janela.txt` sobrescreve a evidência de `MARCADA` com `ENCERRADA`. Fora desse caso (inclusive no rollback via `jrb_conferencia_janela.txt`), o risco de falso `ENCERRADA` foi fechado.

### 3. O comando `"Achar a ref"` escolhe a `INTENCAO` certa e mostra a hora certa no PowerShell 7 e no 5.1? A falha dele leva a parar, nunca a escolher outra intervenção?
- **Hora e `INTENCAO` certa nos dois motores:** **Sim, comprovado empiricamente** em `pwsh 7.7.0` e `powershell 5.1.26100.9818`, tanto sem quanto com `$ErrorActionPreference = 'Stop'`, com CRLF, linha vazia, acentos UTF-8 sem BOM e caminho com espaços e colchetes (`T1_NORMAL_CRLF` e `T2_TRUNC_NO_FIM`): devolve exatamente a última `INTENCAO`, `hora_utc_gravada` literal com microssegundos, `hora_local` correta com fuso local (`-03:00`), `ref` e trio, sem `aprovador`.
- **Comportamento em falha (`D-02`, menor):**
  - Log ausente (`T4_SEM_ARQUIVO`, ex.: pasta no `.env`), arquivo vazio (`T8`) ou só linha truncada (`T7`): não produz nenhuma `ref` (leva a parar).
  - Linha truncada **sendo a própria `INTENCAO` do 9b** (`T3`) ou `timestamp` inválido em `SEM_STOP` (`T6`): o comando imprime a `INTENCAO` **anterior** (no `T3` sem nenhum aviso/erro; no `T6` com erro vermelho no `stderr`). **Ainda assim não escolhe outra intervenção no procedimento**, porque a linha 108 obriga conferir o trio contra `defs.sql` e `hora_local` contra o clique e parar se não baterem. Acrescentar `Write-Warning` no `catch` e citar `-Log` para `gera_defs_r_s3.ps1` deixa a falha visível de imediato.

### 4. Os gatilhos de aborto (linha 170) e a classificação D1 (linha 171) cobrem todo desfecho da Web? Algum leva a ação contraditória?
- **Cobertura dos desfechos da Web (`app.py:284-671`):** **Sim, todos os desfechos possíveis pós-pedido e pós-`✅` são capturados** pelos gatilhos da linha 170 (inclusive rótulos literais validados em `app.py`, `TIMEOUT`, `"estado desconhecido"`, `"NÃO executada"` / `"NÃO EXECUTADA"`, falha de `RESULTADO`, banner verde que não fecha nas conferências, queda/`F5` e spinner > 3 min).
- **Ações ambíguas/desalinhadas (`D-01`, maior; `D-03`, menor):**
  - Na transição `linha 129 (4) → linha 170 (2b)`, seguir `(2b)` literalmente repete conferências já feitas e sobrescreve `j9b_conferencia_janela.txt` (`D-01`).
  - Em falha exclusiva de SMTP com kill `ENCERRADA` (`linha 171`), `"o kill vale e a falha é registrada"` entra em atrito com a frase final da célula (`"A CLI e a Web voltam a subir sem o gate até a decisão"`), e gatilhos pré-`✅` sem chamada ao PKG (`alvo errado no HITL`, `SMTP`, sem `"HABILITADO"`) caem em `"Na dúvida: contrato"` por não constarem em `Infra ou LLM` (`D-03`).

### 5. A ordem `"conferências com o alvo aberto, depois exit"`, com até 3 repetições, termina sempre num estado definido dentro do orçamento de cerca de 12 min?
- **Termina sempre num estado definido?** **Sim** (todos os laços têm teto finito: 12 min para HITL, 5 min de TTL, 3 min de spinner, 3 repetições de 1 min para `MARCADA`), **com a ressalva de `D-01`**, em que a transição `129 (4) → 170 (2b)` pode induzir um segundo ciclo de 3 repetições se `(2b)` não for pulado quando `(4)` já rodou.
- **Dentro dos ~12 min?** **No pior caso, não (`D-04`, menor):** 10–12 min de espera pelo HITL + 2–5 min de conferência do cartão + até 3 min de spinner + até 3 min de repetições chegam a ~18–23 min. Como o 9b já está fora dos 30 min da janela, basta deixar claro que 12 min é o teto para o cartão HITL aparecer (e não para interromper conferências pós-`✅`).

### 6. Os nomes de arquivo de evidência (`j7_`, `j9b_`, `jrb_`) evitam sobrescrever qualquer prova, inclusive num rollback depois dos passos 8, 9 ou 9b?
- **Entre 7c, 9b e rollback (passos 8, 9 ou 9b):** **Sim.** `j7_conferencia_janela.txt` (7c), `j9b_conferencia_janela.txt` (9b) e `jrb_conferencia_janela.txt` (Rollback passo 2 depois da 7c) são disjuntos e travados por `test_c7p2_m1_*`.
- **Sobrescrita remanescente:** **Sim, dentro do próprio 9b (`D-01`, maior)** — `j9b_conferencia_janela.txt` gravado na linha 129 `(4)` pode ser sobrescrito por `(2b)` da linha 170 se o banner `✅` apareceu mas `(4)` não fechou como `ENCERRADA`. Adicionalmente (`D-04`, menor), `(3)` (`@conferencia_r_s3.sql`) não fixa `SPOOL j9b_conferencia_r_s3.txt` (risco de gravar sobre `j9b_kill_prova.txt` ou não salvar) e a linha 151 ainda menciona só `j7_conferencia_janela.txt` em caso de aborto por erro.

---

## Sondas empíricas e testes de mutação (offline, cópias isoladas de `1200ec7`)

- **Isolamento:** snapshots via `git archive --format=tar 1200ec7 -- IA/PERSONAL_AGENT` em pastas temporárias fora do repositório e fora do `%TEMP%` compartilhado, sem `.env`, sem `ORACLE_*`/`EMAIL_*`/`GEMINI_*`/`OPS_KILL_*`/`AGENTDBA_*`/`STREAMLIT_*`, `TMP`/`TEMP` privados.
- **Limpeza:** ambas as cópias removidas em `finally:` (`COPIA_APAGADA: True`).

### 1. Sonda do comando `"Achar a ref"` (`roteiro_janela.md:104-106`) em `pwsh 7.7.0` e `powershell 5.1.26100.9818`

| Caso | `pwsh 7` (`SEM_STOP`) | `pwsh 7` (`COM_STOP`) | `powershell 5.1` (`SEM_STOP`) | `powershell 5.1` (`COM_STOP`) |
|---|---|---|---|---|
| `T1_NORMAL_CRLF` (espaço+`[1]`, UTF-8 s/ BOM) | `rc=0`, `ref=aaa...`, `11:00:00.654321+00:00`, `08:00:00 -03:00`, `1/777/888`, sem `aprovador`, `err=''` | idem | idem | idem |
| `T2_TRUNC_NO_FIM` (truncada após 9b válida) | `rc=0`, `ref=aaa...`, `err=''` | idem | idem | idem |
| `T3_INTENCAO_SEGUIDA_DE_TRUNC` (9b truncada após antiga `111...`) | `rc=0`, `ref=111...`, **`err=''` (sem aviso)** | idem | `rc=0`, `ref=111...`, **`err=''` (sem aviso)** | idem |
| `T4_SEM_ARQUIVO` | `rc=0`, `out=''`, erro `Get-Content` | `rc=1`, `out=''`, erro `Get-Content` | `rc=0`, `out=''`, erro `Get-Content` | `rc=1`, `out=''`, erro `Get-Content` |
| `T5_SO_TIMEOUT_APOS_ANTIGA` | `rc=0`, `ref=111...`, `err=''` (trio/hora antigos) | idem | idem | idem |
| `T6_INTENCAO_TS_INVALIDO` | `rc=0`, **`ref=111...`**, erro `Parse` no `stderr` | `rc=1`, `out=''`, erro `Parse` | `rc=0`, **`ref=111...`**, erro `Parse` no `stderr` | `rc=1`, `out=''`, erro `Parse` |
| `T7_SO_TRUNCADA` / `T8_ARQUIVO_VAZIO` | `rc=0`, `out=''`, `err=''` | idem | idem | idem |

### 2. Sonda de `$erros` (`Get-NetTCPConnection` em porta livre)

- **`pwsh 7.7.0`:** `$erros` imprime mensagem em português **sem** a palavra `ObjectNotFound`; `$erros.CategoryInfo.Category` imprime `ObjectNotFound`.
- **`powershell 5.1`:** `$erros` imprime `+ CategoryInfo : ObjectNotFound`; `$erros.CategoryInfo.Category` imprime `ObjectNotFound`.

### 3. Baseline e mutantes sobre o delta (`1200ec7`)

Comando: `python -m pytest -q -p no:cacheprovider tests/test_roteiros_janela.py tests/test_web_loopback.py`
Regra de validade: somente `rc=1` com falha real conta como `DETECTADO`; `rc=0` = `SOBREVIVEU`; `rc 2/3/4/5` = `INVÁLIDO`.

| ID | Mutação em `roteiro_janela.md` | `rc` | Contagem | Veredito | Achado ligado |
|---|---|---|---|---|---|
| `M0_BASELINE` | Sem alteração (`1200ec7`) | `0` | `146 passed` | Baseline válido | — |
| `M_D_CTRL` | Remove `-IdIntervencao` da linha 129 (controle) | `1` | `1 failed, 145 passed` | `DETECTADO` | Controle da suíte |
| `M_D1_REPETE_2B_SOBRESCREVENDO_J9B` | Explicita em `170 (2b)` sobrescrever `j9b_conferencia_janela.txt` mesmo já gravado na linha 129 | `0` | `146 passed` | **SOBREVIVEU** | `D-01`, `D-05` |
| `M_D2_SAIDA_SEM_J9B_KILL_PROVA` | Remove `j9b_kill_prova.txt` da coluna `Saída` da linha 129 | `0` | `146 passed` | **SOBREVIVEU** | `D-04`, `D-05` |
| `M_D3_REF_SEM_TRATAMENTO_TRUNCADA_AVISO` | Substitui a explicação de `AGENTDBA_LOG_DIR` no `.env` (`linha 108`) por `"se não achar o log no caminho padrão, ignorar."` | `0` | `146 passed` | **SOBREVIVEU** | `D-02`, `D-05` |
| `M_D4_SMTP_FALHA_CONTRADIZ_RETOMADA` | Acrescenta em `171` (`SMTP`) `"; a Web segue com o gate ligado"` | `0` | `146 passed` | **SOBREVIVEU** | `D-03`, `D-05` |

- **Totais (excluindo `M0` e `M_D_CTRL`):** 4 mutantes executados, **0 inválidos**, **0 detectados (`rc=1`)**, **4 sobreviventes (`rc=0`)**.
