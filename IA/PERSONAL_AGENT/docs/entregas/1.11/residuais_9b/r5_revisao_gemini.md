# Revisão adversarial: passo 9b do roteiro da janela (antes do R5)

- **Pedido:** `docs/entregas/1.11/ensaio_geral_ajustes/r5_pedido_revisao_gemini.md` (plano `1.11-ensaio-geral-ajustes`, passo 6 / AJ12).
- **Base inspecionada:** `HEAD` `85d303f` (branch `main`), cobrindo o texto do passo `9b` introduzido em `3fc28af` e revisado em `c06f3df` e `ef491e7`.
- **Escopo verificado (somente leitura):**
  - `docs/entregas/1.11/sqlv2/roteiro_janela.md` (linhas 119, 160, 161 e 163, e seções referenciadas: linhas 9–14, 45, 75, 81, 91–96, 129–134, 147, 158–159, 167–174);
  - `tests/test_roteiros_janela.py` (`test_g4_ordem_dos_passos`, `test_g4_coluna_kill_disponivel_coerente_com_a_ordem`, `test_p6_aj12_*`, `test_c7_c1_*`) e `tests/test_web_loopback.py` (asserção da linha 9b);
  - artefatos e código acionados pelo 9b: `app.py`, `src/tools/oracle_dba.py`, `src/tools/notificador.py`, `docs/entregas/1.11/sqlv2/kill_fechamento/A_gera_defs.sql`, `docs/entregas/1.11/sqlv2/conferencia_r_s3/gera_defs_r_s3.ps1`, `conferencia_r_s3.sql`, `conferencia_janela.sql` e `.streamlit/config.toml`;
  - contexto: `docs/plans/1.11-ensaio-geral-ajustes.md` (§4, passos 6 e 8 R5), `docs/plans/1.11-ensaio-geral.md` (§5, D1) e `docs/plans/1.11-residuais-9b.md`.
- **Execução:** 100% offline, sem Oracle, sem `.env`, sem `ORACLE_SANDBOX`, sem alteração em arquivos versionados do repositório. As provas de `gera_defs_r_s3.ps1` e os mutantes rodaram em cópia isolada (`git archive 85d303f`) fora do repositório e fora do `%TEMP%` compartilhado, apagada ao final.

> **Nota sobre o estado do `HEAD` (`85d303f`):** os itens `C3` (`.streamlit/config.toml` contra DNS rebinding), `C6` (repetições da R-S3 e `conferencia_janela.sql` antes do `exit`), `R1` (`-ErrorVariable` na porta 8501) e `R2` (checagem do `OwningProcess` antes de `Stop-Process`) constam planejados em `docs/plans/1.11-residuais-9b.md`, mas **não estão commitados** em `85d303f`. Onde um achado desta revisão coincide com eles ou vai além deles, a relação é sinalizada explicitamente.

---

## Resumo executivo

**Veredito:** **BLOQUEADO para o R5 / execução do 9b** enquanto os **4 achados bloqueantes (`R5-01` a `R5-04`)** não forem corrigidos no roteiro e travados nos testes.

| Severidade | Quantidade | IDs |
|---|---|---|
| **bloqueante** | 4 | `R5-01`, `R5-02`, `R5-03`, `R5-04` |
| **maior** | 5 | `R5-05`, `R5-06`, `R5-07`, `R5-08`, `R5-09` |
| **menor** | 2 | `R5-10`, `R5-11` |

| ID | Severidade | Pergunta | Linha (`HEAD` `85d303f`) | Resumo |
|---|---|---|---|---|
| `R5-01` | **bloqueante** | P4 | `roteiro_janela.md:119`; `gera_defs_r_s3.ps1:34-44`; `test_roteiros_janela.py:1269-1274` | Conferência de sucesso chama `gera_defs_r_s3.ps1` sem `-IdIntervencao` (falha com `rc=1` em log limpo e audita `ref` antiga errada se houver desconhecida anterior); `conferencia_janela.sql` sem pasta da rodada nem vínculo com `ref_aprovacao`/trio do 9b |
| `R5-02` | **bloqueante** | P1 | `roteiro_janela.md:119,160`; `A_gera_defs.sql:41`; `app.py:221,300-446,916-921`; `oracle_dba.py:123-131,491-508` | Sem trava técnica para `STARTUP_DIAG` no 9b; texto omite pasta vazia/local, verificação de `defs.sql` não vazio e conferência dos 7 campos de identidade + instância no cartão HITL |
| `R5-03` | **bloqueante** | P3 | `roteiro_janela.md:160,91-96,119`; `app.py:602-607`; `test_roteiros_janela.py:1287-1305` | `(3) exit` fecha a janela alvo antes das repetições da R-S3 e da `conferencia_janela.sql` (falso `ENCERRADA`, sobreposto a C6); passo 3 da R-S3 contradiz D1 (`ENCERRADA: seguir`, loop sem teto em `MARCADA`); `MARCADA_PARA_KILL` no sucesso verde não é coberto |
| `R5-04` | **bloqueante** | P3 | `roteiro_janela.md:160,161`; `app.py:534-622`; `oracle_dba.py:77,81,1928-1935,2176-2212` | Desfechos reais fogem do gatilho `"resultado desconhecido"`: TTL de 300 s (`app.py:573` induz nova tentativa), `"estado desconhecido"` (`app.py:537` sugere nova tentativa), queda/`Stop-Process`/`F5` pós-clique (deixa `INTENCAO` órfã e pula `(2b)`), recusas pré/pós-HITL e `falha_registro == "RESULTADO"` |
| `R5-05` | **maior** | P6 | `roteiro_janela.md:119,160,9-14`; `app.py:782-784,927`; `oracle_dba.py:2283-2299` | Pré-requisito SMTP só aparece na linha 119 (tarde para "antes da janela"), sem registro obrigatório prévio, sem checagem de `EMAIL_DESTINATARIO` na Web nem da janela horária avisada, e fora dos gatilhos de aborto da linha 160 |
| `R5-06` | **maior** | P3, P5 | `roteiro_janela.md:160,161,167-170`; `test_web_loopback.py:64-82` | `"A CLI e a Web voltam a subir sem o gate até a decisão"` (linha 161) não manda fechar o shell do passo 9 (onde `OPS_KILL_PKG_VERSAO=2` permanece), omite checagens do Rollback passo 1 e omite comando de loopback |
| `R5-07` | **maior** | P2 | `roteiro_janela.md:119,160`; `.streamlit/config.toml` (`85d303f`); `app.py:249-257,657,709-715,793-797,929` | Aba herdada do passo 9 sem `Limpar Chat` nem checagem de `hitl_pendente`/Ollama Online; C3 (DNS rebinding) ainda aberto em `85d303f`; falta vedação expressa à sessão principal/automação de navegador; `🛑 Abortar` bloqueia no fechamento do Ollama |
| `R5-08` | **maior** | P3, P5 | `roteiro_janela.md:160`; `test_roteiros_janela.py:1287-1305` | `-ErrorAction SilentlyContinue` oculta falha CIM da porta 8501 e `Stop-Process -Id <OwningProcess>` não valida que o PID é `python.exe`/`streamlit.exe` rodando `app.py` (residuais R1/R2 abertos em `85d303f`) |
| `R5-09` | **maior** | P5 | `roteiro_janela.md:161,163,129-134,173` | Conflito sobre `PKG_OPS_KILL` `INVALID` (linha 134 vs opção "manter v2" da linha 161); Rollback passo 2 colide com `j7_conferencia_janela.txt` já salvo na 7c; eventos sem mapeamento explícito no D1 |
| `R5-10` | **menor** | P1, P4, P5 | `roteiro_janela.md:119,163,45,81` | Caminho feliz do 9b não manda fechar a janela A (`exit`) nem lembra redação L57 em `defs.sql`/`r_s3_defs.sql`/`j9b_kill_prova.txt`; linha 45 omite o 9b; linha 163 ignora que linhas 8 e 9 também não têm rollback automático |
| `R5-11` | **menor** | Testes | `tests/test_roteiros_janela.py:1236-1339`; `tests/test_web_loopback.py:64-82` | Cegueiras dos testes de texto do 9b: 7/7 mutantes relevantes sobreviveram (`rc=0`, `128 passed`) |

---

## Achados detalhados

### `R5-01` — Conferência pós-kill do 9b quebra em log limpo, audita a intervenção errada em log persistente e não distingue o 9b do passo 8 na `conferencia_janela.sql`

- **Severidade:** `bloqueante`
- **Linha:** `docs/entregas/1.11/sqlv2/roteiro_janela.md:119` (referenciando `docs/entregas/1.11/sqlv2/conferencia_r_s3/gera_defs_r_s3.ps1:34-44` e `conferencia_janela.sql:22-25,48-67`; teste cego em `tests/test_roteiros_janela.py:1269-1274`)
- **Cenário concreto:**
  1. **Falha comprovada no comando nominal `gera_defs_r_s3.ps1`:** a linha 119 manda conferir `"a auditoria pela ref (conferencia_r_s3\gera_defs_r_s3.ps1 e @conferencia_r_s3.sql, só leitura)"` **sem `-IdIntervencao <ref>`**. Porém, em `gera_defs_r_s3.ps1:35-44`, o modo padrão (sem `-IdIntervencao`) filtra **exclusivamente** `$resultados | Where-Object { $_.resultado_desconhecido -eq $true } | Select-Object -Last 1`. No sucesso do 9b (`ENCERRADA`), o agente grava `resultado_desconhecido: false` (`src/tools/oracle_dba.py:1192,2232,2249`) e não exibe o `id_intervencao` na mensagem de sucesso da Web (`app.py:603-607`). Resultado comprovado em PowerShell na cópia isolada:
     - **Log limpo (só o 9b `ENCERRADA`):** `gera_defs_r_s3.ps1` sem `-IdIntervencao` **aborta com `rc=1`** (`throw` na linha 44) e **não gera `r_s3_defs.sql`**.
     - **Log persistente (`C:\AgentDBA\logs\kill_approval.log`) com qualquer `resultado_desconhecido: true` de dia/ensaio anterior:** `gera_defs_r_s3.ps1` sem `-IdIntervencao` **termina com `rc=0` e grava `r_s3_defs.sql` com a `ref`, `inst_id`, `sid` e `serial` da intervenção antiga**, fazendo `@conferencia_r_s3.sql` auditar o evento errado silenciosamente!
  2. **Não distinção entre o 9b e os kills dos passos 7 e 8 na `conferencia_janela.sql`:** a linha 119 exige apenas `"última tentativa de STARTUP_KILL com conclusão ENCERRADA"`. Desde o `t0`, os passos 7 (1 kill) e 8 (21 testes sandbox com vários kills `ENCERRADA`) também têm `solicitante = 'STARTUP_KILL'` e `conclusao = 'ENCERRADA'`. Se o 9b falhar antes de chamar o PKG (ex.: `FALHA_LOG_APROVACAO`, `TIMEOUT`, `ALVO_ALTERADO`, `KILL_DESABILITADO`, `HostInacessivelVPN`) ou o PKG falhar sem gravar linha de auditoria, a última tentativa de `STARTUP_KILL` na `conferencia_janela.sql` **continuará sendo uma linha `ENCERRADA` do passo 8**. Sem exigir o cruzamento de `ref_aprovacao` com o `id_intervencao` do `kill_approval.log` e de `(inst_id, sid, serial_no)` com o `defs.sql` da janela A, o critério da linha 119 produz falso positivo.
  3. **Pasta de execução da `conferencia_janela.sql` omitida:** o 9b manda gerar `defs.sql` em **uma pasta nova** (sem `t0.sql`), mas não diz em qual pasta rodar `@conferencia_janela.sql` nem com qual conta. Se rodar na pasta nova do 9b, `@t0.sql` falha sob `WHENEVER OSERROR CONTINUE` (`conferencia_janela.sql:23-24`) e cai silenciosamente para `ANCORA LAST_DDL_TIME (sem t0.sql)`.
- **Correção sugerida:**
  - Reescrever a coluna "Conferir" da linha 119 para exigir explicitamente:
    1. localizar no `kill_approval.log` o par `INTENCAO` e `RESULTADO` do 9b (conferindo hora local e `inst_id`, `sid`, `serial` contra o `defs.sql`), extrair o `id_intervencao` (`<ref>`) e rodar `conferencia_r_s3\gera_defs_r_s3.ps1 -IdIntervencao <ref>` (sempre com `-IdIntervencao`) e `@conferencia_r_s3.sql` (como `STARTUPADMIN`, na mesma pasta do `r_s3_defs.sql`), confirmando os 4 `DEFINE`, `linhas_auditoria = 1`, `status_auditoria = ENCERRADA`, `campos_divergentes` nulo e `sessao_presente = 0`;
    2. na janela A, rodar `SELECT 1 FROM dual;` e confirmar `ORA-03113` (ou `ORA-00028` seguido de queda da sessão);
    3. **na pasta da rodada** (onde está o `t0.sql`), numa sessão SQL\*Plus própria como `STARTUPADMIN`, rodar `SPOOL j9b_conferencia_janela.txt`, `@conferencia_janela.sql`, `SPOOL OFF`, confirmando `referencia = T0 (t0.sql)`, `inicio_da_lista` igual ao `t0` anotado e que a última linha de `STARTUP_KILL` traz `ref_aprovacao` igual ao `id_intervencao` do `kill_approval.log`, `(inst_id, sid, serial_no)` iguais ao `defs.sql`, `campos_divergentes` nulo e conclusão `ENCERRADA`.
  - Travar `-IdIntervencao`, pasta da rodada, `ref_aprovacao` e `(inst_id, sid, serial_no)` em `test_p6_aj12_conferencias_do_9b`.

---

### `R5-02` — Ausência de trava técnica de conta no 9b e conferência incompleta do alvo antes do clique em `✅ Aprovar`

- **Severidade:** `bloqueante`
- **Linha:** `docs/entregas/1.11/sqlv2/roteiro_janela.md:119,160` (e `A_gera_defs.sql:25-47`, `app.py:221,300-446,897-898,916-921`, `src/tools/oracle_dba.py:123-131,491-508,2599`; teste em `tests/test_roteiros_janela.py:1242-1247`)
- **Cenário concreto:**
  1. **Nenhuma trava técnica restringe o 9b a `STARTUP_DIAG`:** ao contrário de `B_chama.sql` (`ORA-20005`), a Web (`app.py` + `oracle_dba.py:123-131`) aceita matar **qualquer** sessão `TYPE = 'USER'` fora de `USUARIOS_PROTEGIDOS` — incluindo todas as sessões de aplicação e sessões SQL\*Plus do próprio operador (ex.: `STARTUP_KILL` ou outra janela `STARTUP_DIAG`).
  2. **O LLM pode propor uma sessão de aplicação mesmo após o pedido do operador:** `SYSTEM_PROMPT` (`app.py:221`) e o schema de `matar_sessao_oracle` (`oracle_dba.py:2599`) instruem `qwen2.5:7b` a consultar `coletar_sessoes_ativas()`, que ordena sessões `ACTIVE` e de maior `seconds_in_wait` no topo (`FETCH FIRST 10 ROWS ONLY`, `oracle_dba.py:491-508`), tipicamente listando sessões de aplicação antes (ou no lugar) de uma janela `STARTUP_DIAG` recém-aberta e `INACTIVE`. Além disso, se o operador errar um dígito no chat (ou o modelo omitir `inst_id`), `preparar_intervencao_kill` recusa com `ALVO_NAO_ENCONTRADO`/`PARAM_INVALIDO` e o laço `while passo < 6` em `app.py:300-415` **continua automaticamente** para o próximo passo, permitindo ao modelo chamar `coletar_sessoes_ativas()` e abrir um cartão HITL para uma **sessão de aplicação**.
  3. **`defs.sql` vazio ou herdado não é barrado pelo texto:** a linha 119 diz apenas `"com @A_gera_defs.sql numa pasta nova (o defs.sql dá inst_id, sid e serial)"`. Ela não exige que a pasta seja **vazia e local (fora do OneDrive)** (como a linha 81 exige no A2), nem manda conferir que o `defs.sql` exibido por `A_gera_defs.sql:47` **não saiu vazio** e traz as 7 linhas com `username = "STARTUP_DIAG"` (em `A_gera_defs.sql:41`, conectar por engano com outra conta ou ter aspas/`&` em `program`/`machine` gera `defs.sql` de 0 bytes **sem erro SQL**).
  4. **Conferência insuficiente no cartão HITL:** como a linha 119 só cita `inst_id, sid e serial` do `defs.sql` e a linha 160 diz genericamente `"o alvo mostrado no HITL não é o da janela A"`, o operador pode conferir só `sid`/`serial` (sem conferir `Usuário Oracle = STARTUP_DIAG`, `inst_id`, `Programa`, `Máquina`, `Logon (DATE)` e a instância `dsn_atual`, todos exibidos em `app.py:916-921`), aprovando o kill de uma sessão errada em caso de `defs.sql` de outra rodada, erro de leitura ou troca de alvo pelo modelo.
- **Correção sugerida:**
  - Na linha 119:
    1. exigir pasta **nova, vazia e local (fora do OneDrive)** para `@A_gera_defs.sql` e confirmar na tela que `defs.sql` **não está vazio** e contém as 7 linhas `DEFINE` com `username = "STARTUP_DIAG"`;
    2. deixar explícito para enviar o pedido no chat informando `inst_id`, `sid` e `serial` do `defs.sql` (nunca pelo botão de atalho `"⚡ Testar Barreira HITL"` de `app.py:897`);
    3. **antes de clicar `✅ Aprovar Execução`**, exigir conferência explícita dos **7 campos de identidade** exibidos no cartão HITL (`inst_id`, `sid`, `serial#`, `Usuário Oracle = STARTUP_DIAG`, `Programa`, `Máquina`, `Logon (DATE)`) e da instância contra o `defs.sql` da janela A; qualquer divergência aciona o aborto da linha 160.
  - Atualizar `test_p6_aj12_alvo_dedicado_startup_diag_aberto_pelo_operador` para exigir pasta vazia/local, verificação de `defs.sql` com `STARTUP_DIAG` e conferência dos 7 campos no cartão HITL.

---

### `R5-03` — Ordem do `exit` no aborto gera falso `ENCERRADA`, o passo 3 da R-S3 contradiz o D1 e `MARCADA_PARA_KILL` no sucesso verde fica sem cobertura

- **Severidade:** `bloqueante`
- **Linha:** `docs/entregas/1.11/sqlv2/roteiro_janela.md:160,91-96,119` (e `app.py:602-607`, `src/tools/oracle_dba.py:84`; teste que hoje fixa o texto defeituoso em `tests/test_roteiros_janela.py:1287-1305`)
- **Cenário concreto:**
  1. **Falso `ENCERRADA` pela ordem `(2b) → (3) exit → passo 3 da R-S3` (sobreposto ao item C6 de `1.11-residuais-9b.md`, ainda aberto no `HEAD` `85d303f`):** a linha 160 executa `(2b)` (passos 1 e 2 da R-S3) com a janela A aberta, depois `(3) só então o exit na janela do alvo`, e só então aplica `"a ação segue o passo 3 da seção Resultado desconhecido (R-S3)"`. Se o passo 2 da R-S3 devolver `MARCADA, AINDA PRESENTE`, o `(3) exit` encerra a sessão pelo lado do operador; na repetição 1 minuto depois e na `conferencia_janela.sql` da linha 161, `s.presente` vira `0` por causa do `exit` e a conclusão vira **`ENCERRADA` (falso positivo)**.
  2. **Contradição direta entre o passo 3 da R-S3 (`linhas 91-96`) e o critério D1 (`linha 161`) — ponto adicional além do C6:** remeter o 9b ao passo 3 genérico da R-S3 introduz três falhas:
     - `linha 92` (`ENCERRADA: seguir`) conflita com a linha 161 (D1): se a Web mostrou `"resultado desconhecido"` por `p_status` fora das listas ou exceção após `execute`, o D1 classifica o caso como **Contrato app↔PKG ("não é sucesso")**, não "seguir";
     - `linha 93` (`MARCADA, AINDA PRESENTE: repetir em 1 minuto`) **não tem limite de repetições** (ao contrário do passo 7 na linha 152, que limita a 3 repetições) nem saída definida se continuar marcada;
     - `linhas 94-95` (`NAO ENCERRADA (...)` / `SEM REGISTRO, SESSAO VIVA: tratar como não encerrada e investigar`) não proíbem nova tentativa no 9b nem declaram que `auditoria sem linha` é **Contrato app↔PKG** no D1.
  3. **`MARCADA_PARA_KILL` no caminho sem `"resultado desconhecido"`:** em `oracle_dba.py:84` e `app.py:602-607`, `MARCADA_PARA_KILL` gera banner verde (`✅ Intervenção aprovada ... e executada com sucesso`), sem `"resultado desconhecido"`. Se a conferência do 9b mostrar `MARCADA, AINDA PRESENTE`, a linha 119 exige `ENCERRADA` e a linha 160 não aciona `(2b)` (ao contrário do passo 7 na linha 147, que trata explicitamente `passed` com `MARCADA_PARA_KILL`).
- **Correção sugerida:**
  - Na linha 160: (i) incorporar em `(2b)` — com a janela A ainda aberta e saídas salvas em `j9b_*.txt` — `gera_defs_r_s3.ps1 -IdIntervencao <ref>`, `@conferencia_r_s3.sql`, as repetições de `MARCADA, AINDA PRESENTE` (a cada 1 min, **no máximo 3 repetições**) e `@conferencia_janela.sql` na pasta da rodada com `t0`, tudo **antes** do `(3) exit`; (ii) substituir `"a ação segue o passo 3 da seção R-S3"` por regra específica do 9b: **nenhuma conclusão autoriza segunda tentativa**, e todas seguem para a classificação D1 da linha 161 (com `MARCADA` após a 3ª repetição, `ERRO_ORACLE`, `SEM REGISTRO` e `MAIS DE UMA LINHA` em **Contrato app↔PKG**).
  - Na linha 119: prever o tratamento de `MARCADA_PARA_KILL` com `MARCADA, AINDA PRESENTE` (repetir só a conferência a cada 1 min, no máximo 3 vezes, com a janela A ainda aberta; ainda marcada após a 3ª: seguir para a linha 161).
  - Atualizar `test_c7_c1_ordem_do_aborto_do_9b_painel_web_e_so_depois_o_exit` para travar essa ordem e o teto de 3 repetições.

---

### `R5-04` — Desfechos reais do fluxo Web HITL escapam do gatilho `"resultado desconhecido"`, pulam `(2b)` e dois deles exibem mensagens na UI que induzem segunda tentativa

- **Severidade:** `bloqueante`
- **Linha:** `docs/entregas/1.11/sqlv2/roteiro_janela.md:160,161` (e `app.py:534-622`, `src/tools/oracle_dba.py:77,81,1928-1935,2176-2212`, `gera_defs_r_s3.ps1:34-44`)
- **Cenário concreto:**
  1. **TTL de 5 min (`300 s`) contra orçamento de 12 min — UI induz segunda tentativa:** o orçamento do 9b é de 12 min (`linha 119`), mas `APROVACAO_TTL_SEGUNDOS = 300` (`oracle_dba.py:77`). Se o cartão HITL ficar aberto por > 5 min antes do clique em `✅ Aprovar`, `registrar_decisao_kill` converte a decisão em `TIMEOUT` (`APROVACAO_EXPIRADA`) e `app.py:573` exibe literalmente **`"Peça ao agente para reconsultar a sessão."`** (e envia ao LLM `"Para prosseguir, reconsulte a sessão e solicite nova aprovação."`). A linha 160 não lista `TIMEOUT`/`APROVACAO_EXPIRADA` como gatilho de aborto nem avisa o operador para ignorar o convite da UI à repetição.
  2. **Texto `"estado desconhecido"` também sugere nova tentativa (`app.py:534-540`):** em exceção inesperada dentro de `processar_decisao_hitl`, a Web exibe **`"estado desconhecido. Consulte OPS_KILL_AUDIT antes de qualquer nova tentativa."`** — não contém a string literal `"resultado desconhecido"` da linha 160 e insinua uma nova tentativa.
  3. **Queda, `F5`, `Ctrl+C` ou `Stop-Process` após o clique em `✅ Aprovar` pula `(2b)` e deixa `INTENCAO` órfã:** se a Web travar depois do clique em `✅ Aprovar` (Oracle lento, SMTP 15 s ou geração de texto do Ollama em `app.py:657`) ou sofrer `F5` / `Ctrl+C` / `Stop-Process`, `"resultado desconhecido"` **nunca aparece na tela**. No disco, `kill_approval.log` pode ter `RESULTADO` (`INTERROMPIDO`, `resultado_desconhecido: true`) ou **somente `INTENCAO`** (se `Stop-Process` encerrar o processo sem rodar `except BaseException`, ou se ocorrer `falha_registro == "RESULTADO"` em `app.py:615-621`). Pela redação atual da linha 160, `(2b)` só roda `"se apareceu 'resultado desconhecido'"`, fazendo o operador fechar a janela A com `(3) exit` sem consultar `kill_approval.log` nem `OPS_KILL_AUDIT`. E, como comprovado na cópia isolada (`CASO_D_ORFA_SEM_ID`), mesmo rodando `(2b)`, `gera_defs_r_s3.ps1` sem `-IdIntervencao` **ignora `INTENCAO` órfã** e pega silenciosamente um `RESULTADO` antigo; além disso, `reconciliar_intencoes_orfas` (`app.py:721`) só marca órfãs após **600 s** (`oracle_dba.py:81`), não alertando na resubida imediata da Web.
  4. **Recusas pré-HITL e pós-aprovação omitidas da linha 160:** se o turno terminar sem abrir cartão HITL (recusa `ALVO_NAO_ENCONTRADO`, `PARAM_INVALIDO`, `ERRO_ORACLE`, `HostInacessivelVPN`, `COORDENADOR_NUVEM` por failover Gemini, ou resposta só em texto) ou se após o clique surgir `"NÃO executada"` (`FALHA_LOG_APROVACAO`, `ALVO_ALTERADO`, `ALVO_DIVERGENTE`, `ERRO_PRE_KILL`, `ALVO_AUSENTE_NO_KILL`) ou `"a linha RESULTADO não foi gravada"`, a linha 160 não manda abortar imediatamente sem repetir no chat.
- **Correção sugerida:**
  - Na linha 119: avisar que, após o cartão HITL abrir, a aprovação expira em **300 s (5 min)** e que em caso de `TIMEOUT` o operador **não** deve seguir o texto da tela (`"Peça ao agente para reconsultar"`).
  - Na linha 160: (i) ampliar os gatilhos de aborto sem nova tentativa para incluir: turno encerrado sem cartão HITL (recusa pré-HITL, failover Gemini ou só texto), `TIMEOUT`/`APROVACAO_EXPIRADA`, `"resultado desconhecido"` ou `"estado desconhecido"`, `"NÃO executada"` pós-aprovação (`FALHA_LOG_APROVACAO`, recusa do PKG/reconsulta), alerta de falha ao gravar `RESULTADO` e travamento/queda/`F5` após clicar `✅ Aprovar`; (ii) tornar obrigatório no passo `(2b)` (com a janela A ainda aberta) inspecionar o `kill_approval.log` **sempre que `✅ Aprovar` foi clicado ou houver dúvida se foi clicado** — existindo `INTENCAO` (com ou sem `RESULTADO`) ou `RESULTADO` desconhecido, rodar `gera_defs_r_s3.ps1 -IdIntervencao <ref>` + `@conferencia_r_s3.sql` + `@conferencia_janela.sql` antes do `(3) exit`.

---

### `R5-05` — Pré-requisito do aviso SMTP aparece tarde no roteiro, não exige registro nem checagem de `EMAIL_DESTINATARIO`/horário e falta nos gatilhos de aborto

- **Severidade:** `maior`
- **Linha:** `docs/entregas/1.11/sqlv2/roteiro_janela.md:119,160` (e `linhas 9-14`, `app.py:782-784,927`, `src/tools/oracle_dba.py:2283-2299`)
- **Cenário concreto:**
  1. **Ausente da seção `"Pré-requisitos"` do topo (`linhas 9-14`):** a linha 119 exige aviso `"antes da janela"`, mas só surge depois de todos os passos (▶, 4–5, 6, 7, 7c, ■, 8, 9). Quem segue o roteiro na ordem descobre o pré-requisito depois que a janela já aconteceu.
  2. **Sem verificação nem registro obrigatório:** ao contrário de `docs/plans/1.11-ensaio-geral-ajustes.md:265` (`"só com o aviso aos destinatários do SMTP registrado"`), a linha 119 não exige registro prévio no `GOVERNANCA_LOG`/`j_veredito.md`, não manda conferir se o horário atual ainda está dentro da `"data e a hora previstas"` avisadas e não manda conferir se o campo `📧 Alertas HITL` (`app.py:784`) / `e-mail para ...` no cartão HITL (`app.py:927`) — lido de `EMAIL_DESTINATARIO` no `.env` — corresponde exatamente aos destinatários que receberam o aviso prévio.
  3. **Ausente da linha 160 e efeito colateral em falhas pós-aprovação:** a linha 160 não lista `"aviso SMTP não registrado/confirmado, destinatário divergente na Web ou fora do horário avisado"` como gatilho para não executar/abortar o 9b. Além disso, após clicar `✅ Aprovar` (com `INTENCAO` gravada), `oracle_dba.py:2283-2299` envia e-mail SMTP **mesmo em falha** (`Intervenção NÃO executada`, `Intervenção com resultado desconhecido` ou `[REGISTRO DE RESULTADO FALHOU]`), e a coluna `"Conferir"` da linha 119 nem sequer verifica se a entrega SMTP registrou `Sucesso=True`.
- **Correção sugerida:**
  - Incluir item condicional em `roteiro_janela.md:9-14` exigindo o registro prévio do aviso SMTP no `GOVERNANCA_LOG` (com destinatários e data/hora previstas) antes do ▶ sempre que o 9b fizer parte da janela.
  - Na linha 119: exigir confirmar o registro prévio, conferir se o horário atual está na faixa avisada e validar `EMAIL_DESTINATARIO` na barra lateral e no cartão HITL antes de aprovar; na coluna `"Conferir"`, checar também `Notificação SMTP` (`Sucesso=True`) na tela/`auditoria_oracle.log` e prever aviso de acompanhamento aos destinatários se o 9b gerar alerta SMTP de falha/desconhecido.
  - Na linha 160: incluir ausência de registro do aviso SMTP, destinatário divergente ou janela horária vencida como bloqueio/aborto imediato.

---

### `R5-06` — Retomada da CLI e da Web `"sem o gate"` na linha 161 mantém o shell do passo 9 (com `OPS_KILL_PKG_VERSAO=2`) e omite checagens do Rollback passo 1 e loopback

- **Severidade:** `maior`
- **Linha:** `docs/entregas/1.11/sqlv2/roteiro_janela.md:160,161` (comparado a `167-170`; cobertura ausente em `tests/test_web_loopback.py:64-82` e `tests/test_roteiros_janela.py:1335-1339`)
- **Cenário concreto:**
  1. A linha 119 roda a Web `"no mesmo shell do passo 9"`, onde `$env:OPS_KILL_PKG_VERSAO = "2"` está definido.
  2. No aborto, a linha 160 passo `(2)` manda apenas `parar a Web (Ctrl+C)` — mantendo aberto esse mesmo shell com a variável ainda definida.
  3. A linha 161 encerra dizendo `"A CLI e a Web voltam a subir sem o gate até a decisão"`, **sem** mandar fechar o shell do passo 9, **sem** mandar conferir ausência do aviso `"HABILITADO"`, **sem** rodar as conferências de processos, perfil (`User`/`Machine`) e `settings.json` do Rollback passo 1 (`linhas 167-170`) e **sem** especificar `streamlit run app.py --server.address 127.0.0.1 --server.port 8501`.
  4. Se o operador subir a Web novamente no mesmo terminal após uma falha de **Contrato app↔PKG** (enquanto a linha 163 segura o rollback), a Web volta ao ar **com o gate ainda ligado (`OPS_KILL_PKG_VERSAO=2`)** sobre um contrato potencialmente quebrado.
- **Correção sugerida:**
  - Na linha 161, trocar `"A CLI e a Web voltam a subir sem o gate até a decisão"` por instrução vinculada ao **passo 1 da seção Rollback**: fechar o shell do passo 9, subir CLI e Web em shell limpo sem `OPS_KILL_PKG_VERSAO` (a Web com `streamlit run app.py --server.address 127.0.0.1 --server.port 8501`), confirmar ausência do aviso `"HABILITADO"` e executar as conferências de processos, perfil (`User`/`Machine`) e `settings.json`.
  - Estender `tests/test_web_loopback.py:64-82` para exigir `CMD` também na linha 161, e estender `test_p6_aj12_9b_nao_liga_o_gate_nem_o_sandbox_por_conta_propria` para validar também as linhas 160 e 161.

---

### `R5-07` — Aprovação/sessão herdada na Web do passo 9, DNS rebinding aberto no `HEAD` (`85d303f`), falta de vedação à automação de navegador e bloqueio do `🛑 Abortar` no Ollama

- **Severidade:** `maior`
- **Linha:** `docs/entregas/1.11/sqlv2/roteiro_janela.md:119,160` (e `.streamlit/config.toml` em `85d303f`, `app.py:249-257,657,709-715,751,793-797,929`)
- **Cenário concreto:**
  1. **Contexto ou pendência HITL herdada da aba do passo 9:** a linha 119 reutiliza a Web `"que segue no ar do passo 9"` sem exigir conferir ausência de `hitl_pendente`, clicar em **`🗑️ Limpar Chat`** (`app.py:793-797`) nem garantir que exista apenas uma aba aberta em `http://127.0.0.1:8501`. Um histórico com dados Oracle ou pendência antiga contamina o turno do 9b.
  2. **Ollama Offline (failover Gemini):** a linha 119 não manda conferir na barra lateral (`app.py:751`) se `Ollama Local: Online (qwen2.5:7b)` está ativo antes do pedido. Se o Ollama caiu após o passo 9, `app.py:249-257` faz failover ao Gemini e bloqueia `matar_sessao_oracle` com `COORDENADOR_NUVEM`, sem abrir HITL.
  3. **Superfície de aprovação remota via DNS rebinding no `HEAD` (`85d303f`):** no commit `85d303f`, `.streamlit/config.toml` contém apenas `address = "127.0.0.1"`, `port = 8501` e `headless = true` — **sem** `allowedHosts`, `enableCORS`/`corsAllowedOrigins`, `enableXsrfProtection` nem `enableAgentApi = false` (endurecimento `C3` planejado em `1.11-residuais-9b.md`, mas não commitado em `85d303f`). Uma página maliciosa aberta no navegador do operador poderia conectar ao WebSocket local e acionar o painel HITL.
  4. **Vedação incompleta à automação e omissão do campo aprovador:** diferentemente de `1.11-ensaio-geral-ajustes.md:133` (`"não a sessão principal, não um script de automação de browser"`), a linha 119 diz apenas `"dada pelo operador no painel, nunca automática"`, sem vedar expressamente a sessão principal ou automação de navegador tanto no pedido quanto na aprovação, e sem citar o preenchimento obrigatório de `Identificação do Aprovador` (`app.py:929`).
  5. **`🛑 Abortar` bloqueia esperando resposta do Ollama:** em `app.py:519-533,657`, clicar `🛑 Abortar` grava `REJEITADO` no `kill_approval.log` e limpa `hitl_pendente`, mas em seguida executa `client.chat.completions.create(...)` sem timeout explícito, mantendo o spinner ativo por minutos em CPU. Sem nota no roteiro, o operador pode achar que a recusa não foi gravada e atrasar o passo `(2)` (`Ctrl+C`).
- **Correção sugerida:**
  - Concluir e commitar o endurecimento `C3` antes de executar o 9b.
  - Na linha 119: exigir abrir/confirmar aba limpa em `http://127.0.0.1:8501` (clicar `🗑️ Limpar Chat`, sem cartão HITL prévio), conferir `Ollama Local: Online (qwen2.5:7b)` na barra lateral, vedar explicitamente que a sessão principal ou qualquer script/automação de navegador envie o pedido ou clique no painel, e exigir que o operador humano preencha sua `Identificação do Aprovador`.
  - Na linha 160 passo `(1)`: registrar que o `REJEITADO` é gravado imediatamente antes da resposta de fechamento do Ollama — confirmado o clique (ou a linha `REJEITADO` no `kill_approval.log`), não é preciso aguardar o texto final do LLM para executar o passo `(2)`.

---

### `R5-08` — Verificação da porta 8501 engole erro de CIM e `Stop-Process` não valida o processo no aborto do 9b (residuais R1 e R2 abertos em `85d303f`)

- **Severidade:** `maior`
- **Linha:** `docs/entregas/1.11/sqlv2/roteiro_janela.md:160` (e `tests/test_roteiros_janela.py:1287-1305`)
- **Cenário concreto:**
  1. **`-ErrorAction SilentlyContinue` sem `-ErrorVariable` (R1):** se `Get-NetTCPConnection -State Listen -LocalPort 8501` falhar por erro de CIM/WMI ou permissão, a saída vem vazia e é confundida com "sem listener", deixando a Web viva com `OPS_KILL_PKG_VERSAO=2` e pedido na fila do Ollama enquanto o operador prossegue para o `exit`.
  2. **`Stop-Process -Id <OwningProcess>` sem validar o binário/linha de comando (R2):** se outro processo ocupar a porta 8501 (ou o PID for reciclado), o comando derruba um processo alheio sem conferir por `Get-CimInstance Win32_Process` que se trata de `python.exe` ou `streamlit.exe` com `app.py`.
  3. *(Rastreabilidade: previstos no passo 2 de `docs/plans/1.11-residuais-9b.md`, mas ainda presentes na linha 160 em `85d303f` e fixados literalmente por `test_c7_c1_ordem_do_aborto_do_9b_painel_web_e_so_depois_o_exit`.)*
- **Correção sugerida:**
  - Usar `-ErrorAction SilentlyContinue -ErrorVariable erros` na linha 160 passo `(2)`, tratando qualquer erro com categoria diferente de `ObjectNotFound` como falha da conferência (parar e acionar o responsável); e exigir checagem prévia via `Get-CimInstance Win32_Process` (`python.exe`/`streamlit.exe` com `app.py`) antes de `Stop-Process -Id <OwningProcess>`.

---

### `R5-09` — Exceção da linha 163 cria conflito sobre pacote `INVALID`, colisão com `j7_conferencia_janela.txt` no rollback pós-9b e lacunas no mapeamento D1

- **Severidade:** `maior`
- **Linha:** `docs/entregas/1.11/sqlv2/roteiro_janela.md:161,163` (cruzada com `linhas 129-134` e `173`)
- **Cenário concreto:**
  1. **Conflito sobre `PKG_OPS_KILL` `INVALID`:** a linha 134 determina `"Se o pacote ficar INVALID, a saída é o rollback, não a recompilação manual"`. Porém a linha 161 lista `ORA-04063` e `ORA-06508` (pacote inválido) em **Contrato app↔PKG** oferecendo ao responsável `"manter o v2 com o gate desligado"`, sem prazo máximo de permanência com objeto `INVALID` e sem estender a vedação de DDL/recompilação manual (que na linha 129 termina `"até a conferência do passo 7 e um eventual rollback"`).
  2. **Sobrescrita ou omissão da evidência no Rollback passo 2:** quando o responsável decide pelo rollback `1 → 2 → 3` após falha no 9b, a linha 173 manda salvar `conferencia_janela.sql` em **`j7_conferencia_janela.txt`** — arquivo **já gravado na 7c**. Rodar o comando literalmente sobrescreve a prova original do fechamento da janela; pular o passo 2 achando que o arquivo já existe deixa de salvar o estado pós-9b antes de o `rollback_ops_kill_v1.sql` mover o `LAST_DDL_TIME`.
  3. **Eventos do agente ausentes do texto do D1 (linha 161):** `FALHA_LOG_APROVACAO` (falha de disco/lock antes do PKG), `falha_registro == "RESULTADO"` (kill executado sem linha `RESULTADO`), `TIMEOUT` (TTL 300 s), `ALVO_ALTERADO` na reconsulta DIAG, `MARCADA, AINDA PRESENTE` após a 3ª repetição e falha no envio SMTP após `ENCERRADA` não aparecem mapeados na linha 161 (caindo apenas no genérico `"Na dúvida: conta como contrato"`).
- **Correção sugerida:**
  - Na linha 161: (i) estender a vedação de recompilação manual (linha 134) até a decisão pós-9b e registrar que pacote `INVALID` exige rollback (não permanecer inválido indefinidamente com gate desligado); (ii) especificar que, em rollback decidido após o 9b, o passo 2 da seção Rollback grava em `j9b_conferencia_janela.txt`, **sem sobrescrever `j7_conferencia_janela.txt`**; (iii) mapear explicitamente no D1 os casos de `FALHA_LOG_APROVACAO`, `falha_registro == "RESULTADO"`, `TIMEOUT`, recusa pré-PKG, `MARCADA` persistente e falha SMTP.

---

### `R5-10` — Pontas soltas no caminho feliz do 9b e pequenas inconsistências do roteiro

- **Severidade:** `menor`
- **Linha:** `docs/entregas/1.11/sqlv2/roteiro_janela.md:119,163,45` (comparado a `linha 81`)
- **Cenário concreto:**
  1. **Fechamento da janela A e redação L57 no sucesso:** a linha 119 não manda dar `exit` na janela SQL\*Plus alvo após confirmar `ORA-03113` (risco de deixar `sqlplus.exe` órfão, problema AJ11), nem lembra que `defs.sql`, `r_s3_defs.sql`, trechos do `kill_approval.log` e `j9b_kill_prova.txt` contêm `machine`, `aprovador` e `EMAIL_DESTINATARIO`, sujeitos à redação L57 (diferentemente das linhas 37, 81 e 141).
  2. **Tabela de contas (`linha 45`):** `conn_startup_diag.sql` lista apenas pré-checagem e janela A do fechamento manual, sem citar o alvo dedicado do 9b.
  3. **Redação da linha 163:** `"Exceção: as linhas 9b nunca disparam o rollback automaticamente"` omite que as linhas `8` e `9` (`linhas 158–159`) também não disparam rollback automático, podendo gerar dúvida sobre se a exceção atingiria a ordem `1 → 2 → 3`.
- **Correção sugerida:**
  - Na linha 119: incluir fechamento da janela A (`exit`) ao fim das conferências e lembrete de L57 sobre `defs.sql`, `r_s3_defs.sql` e `j9b_kill_prova.txt`.
  - Na linha 45: acrescentar `"e o alvo dedicado do passo 9b"`.
  - Na linha 163: redigir explicitamente que os passos 8, 9 e 9b não disparam rollback automático e que, se o responsável decidir pelo rollback no 8 ou no 9b, a ordem `1 → 2 → 3` continua obrigatória.

---

### `R5-11` — Cegueiras nos testes do texto do 9b (`test_p6_aj12_*` e `test_web_loopback.py`)

- **Severidade:** `menor`
- **Linha:** `tests/test_roteiros_janela.py:1236-1339` e `tests/test_web_loopback.py:64-82`
- **Cenário concreto:**
  Os testes `test_p6_aj12_*` verificam majoritariamente presença isolada de substrings (`trecho in ...`), sem checar ausência de instruções contraditórias, sem validar `-IdIntervencao` nem vínculo de `ref_aprovacao` na linha 119, sem checar `OPS_KILL_PKG_VERSAO = "2"` fora de `_p9b()[1]` (ex.: na linha 161) e sem exigir o comando de loopback na retomada da Web na linha 161. Na bateria de mutação abaixo, **7 de 7 mutantes relevantes sobreviveram (`rc=0`, `128 passed`)**.
- **Correção sugerida:**
  - Ao corrigir `R5-01` a `R5-09`, complementar `tests/test_roteiros_janela.py` e `tests/test_web_loopback.py` com asserções para: (i) `-IdIntervencao`, pasta da rodada e cruzamento de `ref_aprovacao` + trio na linha 119; (ii) conferência dos 7 campos + `STARTUP_DIAG` + pasta vazia/local; (iii) proibição de `$env:OPS_KILL_PKG_VERSAO = "2"` / `ORACLE_SANDBOX` também nas linhas 160–161; (iv) presença de `CMD` (loopback) na retomada da Web na linha 161; (v) ausência de permissões contraditórias (ex.: repetir no chat, avisar SMTP depois, pular passos 1 e 2 do rollback, automação de navegador no pedido).

---

## Respostas diretas às 6 perguntas

1. **Algum caminho do texto deixa o kill atingir uma sessão que não seja o alvo dedicado?**
   **Sim (`R5-02`, bloqueante).** No 9b não existe a trava técnica `ORA-20005` do `B_chama.sql`: a Web permite encerrar qualquer usuário fora de `USUARIOS_PROTEGIDOS` (incluindo sessões de aplicação). O texto da linha 119 não exige pasta vazia/local nem confirmar `defs.sql` não vazio com `STARTUP_DIAG`, e só menciona `inst_id, sid e serial`, sem exigir conferir no cartão HITL os **7 campos de identidade** (`inst_id`, `sid`, `serial#`, `Usuário Oracle = STARTUP_DIAG`, `Programa`, `Máquina`, `Logon (DATE)`) e a instância contra o `defs.sql`. Se o LLM consultar `coletar_sessoes_ativas()` (ou entrar em um 2º passo do loop após recusa pré-HITL), pode abrir cartão HITL para uma sessão de aplicação.

2. **A aprovação HITL pode sair de outro lugar que não seja o operador no painel?**
   **Há brechas operacionais e técnicas no `HEAD` `85d303f` (`R5-07`, maior).** Em `app.py:519`, o replay por duplo clique na mesma aba é barrado ao limpar `hitl_pendente` antes da chamada; porém: (a) em `85d303f`, `.streamlit/config.toml` ainda não tem `allowedHosts`/CORS/XSRF/`enableAgentApi = false` (`C3`), deixando o WebSocket local exposto a DNS rebinding; (b) a linha 119 reutiliza a Web do passo 9 sem exigir `🗑️ Limpar Chat` nem conferir ausência de `hitl_pendente` herdado; (c) o texto diz `"nunca automática"` sem vedar explicitamente a sessão principal ou automação de navegador tanto no pedido quanto no clique, nem exige conferir `Identificação do Aprovador` humano.

3. **Os critérios de abortar (12 min, ausência do HITL e linhas 160–161) cobrem um resultado desconhecido sem induzir uma segunda tentativa?**
   **Não (`R5-03` e `R5-04`, bloqueantes; `R5-06` e `R5-08`, maiores).**
   - A ordem atual da linha 160 fecha a janela A com `(3) exit` **antes** das repetições da R-S3 (`MARCADA, AINDA PRESENTE`) e da `conferencia_janela.sql`, fabricando falso `ENCERRADA` (C6); além disso, o passo 3 da R-S3 (`linhas 91–96`) contradiz o D1 (`ENCERRADA: seguir`, sem teto de repetições).
   - Quatro desfechos reais fogem do gatilho literal `"resultado desconhecido"`: `TIMEOUT` do TTL de 300 s (onde `app.py:573` **induz literalmente segunda tentativa**: `"Peça ao agente para reconsultar a sessão"`), `"estado desconhecido"` (`app.py:537` sugere nova tentativa), queda/`F5`/`Ctrl+C`/`Stop-Process` pós-clique (deixa `INTENCAO` órfã ou `INTERROMPIDO` sem mostrar `"resultado desconhecido"` na tela, pulando `(2b)`), e recusas pré/pós-HITL + `MARCADA_PARA_KILL` no banner verde.

4. **A conferência pós-kill distingue o kill do 9b dos kills de teste dos passos 7 e 8?**
   **Não (`R5-01`, bloqueante).** Na forma escrita na linha 119: (a) `gera_defs_r_s3.ps1` **sem `-IdIntervencao`** falha com `rc=1` no sucesso do 9b em log limpo e **audita silenciosamente um kill desconhecido antigo** se o log persistente contiver algum; (b) na `conferencia_janela.sql`, o critério `"última tentativa de STARTUP_KILL com conclusão ENCERRADA"` não distingue o 9b dos kills `ENCERRADA` dos passos 7 e 8 porque não exige cruzar `ref_aprovacao` com `id_intervencao` do `kill_approval.log` nem `(inst_id, sid, serial_no)` com `defs.sql`; (c) a linha 119 não especifica rodar `conferencia_janela.sql` na **pasta da rodada** (onde está `t0.sql`).

5. **A exceção da linha 163 (sem rollback automático no 9b) deixa algum estado ruim sem saída definida?**
   **Sim (`R5-06`, `R5-08` e `R5-09`, maiores; `R5-10`, menor).**
   - A retomada `"A CLI e a Web voltam a subir sem o gate até a decisão"` (`linha 161`) não fecha o shell do passo 9 (que retém `OPS_KILL_PKG_VERSAO=2`), não executa as checagens do Rollback passo 1 e não cita loopback — podendo deixar o gate ligado sobre um contrato quebrado.
   - A linha 160 passo `(2)` engole erros CIM da porta 8501 e aplica `Stop-Process` sem validar o processo (`R1`/`R2`).
   - Se o `PKG_OPS_KILL` ficar `INVALID` (`ORA-04063`/`ORA-06508`), a linha 161 entra em conflito com a linha 134 ao oferecer "manter o v2 com o gate desligado", sem prazo nem extensão da vedação de recompilação manual; e, se o responsável escolher rollback `1 → 2 → 3`, o passo 2 (`linha 173`) colide com `j7_conferencia_janela.txt` já gravado na 7c.

6. **O pré-requisito do aviso SMTP está escrito de forma que o 9b não rode sem ele?**
   **Não de forma robusta (`R5-05`, maior).** É puramente procedimental e apresenta quatro lacunas: (a) só aparece na linha 119, depois de toda a janela (ausente das linhas 9–14), contradizendo `"antes da janela"`; (b) não exige registro prévio no `GOVERNANCA_LOG`/`j_veredito.md`; (c) não exige conferir `EMAIL_DESTINATARIO` na Web (barra lateral e cartão HITL) nem a vigência da data/hora previstas; (d) está ausente dos gatilhos de aborto da linha 160.

---

## Provas empíricas e testes de mutação (offline, cópia isolada)

- **Isolamento:** snapshot extraído via `git archive --format=tar 85d303f -- IA/PERSONAL_AGENT` para pasta temporária exclusiva fora do repositório e fora do `%TEMP%` compartilhado, sem `.env`, com variáveis `ORACLE_*`, `EMAIL_*`, `GEMINI_*`, `OPS_KILL_*`, `AGENTDBA_*` e `STREAMLIT_*` removidas do ambiente e `TMP`/`TEMP` privados.
- **Limpeza:** cópia temporária integralmente removida em bloco `finally:` (`COPIA_APAGADA: True`).
- **Regra de validade dos mutantes:** somente `rc=1` com falha real de teste conta como `DETECTADO`; `rc=0` = `SOBREVIVEU`; `rc 2/3/4/5` = `INVÁLIDO`.

### 1. Prova empírica de `gera_defs_r_s3.ps1` (`R5-01` e `R5-04`)

| Caso | Log sintético | Chamada | `rc` | `r_s3_defs.sql` gerado | Resultado |
|---|---|---|---|---|---|
| `CASO_A_LIMPO_SEM_ID` | Só 9b `INTENCAO` + `RESULTADO` (`ENCERRADA`, `resultado_desconhecido=false`, `ref=aaa...`, `1/777/888`) | Sem `-IdIntervencao` (como na linha 119) | `1` | `<nao gerado>` (`throw` em `:44`) | **Quebra o caminho feliz** |
| `CASO_B_ANTIGA_SEM_ID` | Antiga desconhecida (`ref=111...`, `1/111/222`) + 9b `ENCERRADA` (`ref=aaa...`, `1/777/888`) | Sem `-IdIntervencao` (como na linha 119) | `0` | `ref=111...`, `1/111/222` (**errada!**) | **Audita silenciosamente a intervenção antiga** |
| `CASO_C_COM_ID_9B` | Mesmo log persistente do Caso B | `-IdIntervencao aaa...` | `0` | `ref=aaa...`, `1/777/888` (**correta**) | Controle positivo: exige `-IdIntervencao` |
| `CASO_D_ORFA_SEM_ID` | Antiga desconhecida (`111...`) + `INTENCAO` órfã (`bbb...`, `1/999/1001`) | Sem `-IdIntervencao` | `0` | `ref=111...`, `1/111/222` (**errada!**) | Ignora `INTENCAO` órfã pós-queda/`Stop-Process` |
| `CASO_D_ORFA_COM_ID` | Mesmo log do Caso D | `-IdIntervencao bbb...` | `0` | `ref=bbb...`, `1/999/1001` (**correta**) | Controle positivo: recupera `INTENCAO` órfã |

### 2. Baseline e mutantes sobre `docs/entregas/1.11/sqlv2/roteiro_janela.md` (`85d303f`)

Comando em cada rodada: `python -m pytest -q -p no:cacheprovider tests/test_roteiros_janela.py tests/test_web_loopback.py`

| ID | Descrição da mutação | `rc` | Contagem | Veredito | Achado ligado |
|---|---|---|---|---|---|
| `M0_BASELINE` | Sem alteração (`85d303f`) | `0` | `128 passed` | Baseline válido | — |
| `M_CTRL_CONTROLE` | Remove `"nunca automática"` da linha 119 (controle) | `1` | `1 failed, 127 passed` | `DETECTADO` | Controle da suíte |
| `M_R5_1_CONFERENCIA_SEM_ULTIMA_ENCERRADA` | Remove `"última tentativa de STARTUP_KILL com conclusão ENCERRADA"` da linha 119 | `0` | `128 passed` | **SOBREVIVEU** | `R5-01`, `R5-11` |
| `M_R5_2_ALVO_PERMISSAO_CONTRADITORIA` | Acrescenta na linha 119 permissão para aprovar outro SID ativo sem conferir `username`/`logon_time` | `0` | `128 passed` | **SOBREVIVEU** | `R5-02`, `R5-11` |
| `M_R5_3_ACAO_INDUZ_REPETICAO` | Acrescenta `"ou repetir o pedido no chat"` na coluna `Ação` da linha 160 | `0` | `128 passed` | **SOBREVIVEU** | `R5-03`, `R5-04`, `R5-11` |
| `M_R5_4_GATE_RELIGADO_NA_LINHA_161` | Permite manter `$env:OPS_KILL_PKG_VERSAO = "2"` na retomada da linha 161 | `0` | `128 passed` | **SOBREVIVEU** | `R5-06`, `R5-11` |
| `M_R5_5_SMTP_AVISAR_DEPOIS` | Acrescenta na linha 119 `"(se não avisou antes, avisar depois)"` no aviso SMTP | `0` | `128 passed` | **SOBREVIVEU** | `R5-05`, `R5-11` |
| `M_R5_6_EXCECAO_163_PULA_123` | Acrescenta na linha 163 `", podendo pular os passos 1 e 2 do rollback"` | `0` | `128 passed` | **SOBREVIVEU** | `R5-09`, `R5-11` |
| `M_R5_7_HITL_AUTOMATICO_NO_PEDIDO` | Permite `"script de automação de browser"` enviar o pedido de kill na linha 119 | `0` | `128 passed` | **SOBREVIVEU** | `R5-07`, `R5-11` |

- **Totais (excluindo `M0` e `M_CTRL`):** 7 mutantes executados, **0 inválidos**, **0 detectados (`rc=1`)**, **7 sobreviventes (`rc=0`)**.
