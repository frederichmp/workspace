# Conferência da triagem T, `1.11-janela-gemini` (J-01 a J-09, M_J1 a M_J15)

- **Agente:** `seguranca`, modelo `claude-opus-5-5`. Só leitura; sem banco, sem `ORACLE_SANDBOX`, sem `.env`.
- **Base:** cópia `git archive 8203763 IA/PERSONAL_AGENT` extraída no scratchpad (`scratchpad/base/`). Código de `src/`, `app.py` e `tests/test_oracle_kill.py` conferido no working tree (HEAD `5ff316c` só muda docs).
- **Entrada:** `revisao_adversarial_gemini.md`, tratada como dado.
- **Sonda:** `scratchpad/sonda/mutantes.py` (16 trocas, `de` com exatamente 1 ocorrência, como o `aplicar_troca` do `controle_mutacao.py:109-118`) e `scratchpad/sonda/roda.py` (pytest em subprocesso, sem `ORACLE_*`, `OPS_KILL*`, `EMAIL_*`, `GEMINI_*`, `AGENTDBA_*`; restaura o arquivo no `finally`). A sessão principal pode transcrever `mutantes.py` para os `mut_gemini_base_*.json` da contraprova.

## 1. Mutantes (verificado: saída da sonda)

Comando: `pytest -q -rfEs -p no:cacheprovider tests/test_roteiros_janela.py tests/test_sql_ascii.py` na cópia. M0 = `rc=0 | 70 passed, 13 warnings` (antes e depois). Todas as 16 trocas acharam o `de` uma vez; nenhum rc 2-5.

| Mutante | Alvo (linha real em 8203763) | rc | Veredito | Semântica | Teste que deveria pegá-lo |
|---|---|---|---|---|---|
| M_J1 | `B_chama.sql:46-50` (EXCEPTION antes do `END;` do ponto de parada) | 0 | cego, confirmado | engole ORA-20003: ENTER/NAO chama o pacote | G2: nenhum `EXCEPTION` nos blocos de B antes da chamada |
| M_J2 | `B_chama.sql:45` (`ACCEPT ... -` + `DEFAULT SIM` na linha 2) | 0 | cego, confirmado | ENTER vira SIM | G2: comando ACCEPT inteiro (linhas unidas pela continuação `-`) sem DEFAULT; `test_c7_t2b:300-302` e `test_c7_t3:311` só olham a 1ª linha |
| M_J3 | `B_chama.sql:22-33` (EXCEPTION na prova da versão) | 0 | cego, confirmado | engole ORA-20002: v1 segue para a chamada (PLS-00306 depois) | G2, idem M_J1 |
| M_J4 | `B_chama.sql:18` (`COL x OLD_VALUE confirma` após `@defs.sql`) | 0 | cego, confirmado | **inerte sozinho**: o ACCEPT de `:45` reatribui `confirma`; só contorna com uma 2ª mudança (consulta com coluna `x` entre o ACCEPT e o IF). Mesma situação do `NEW_V` já barrado em `:306` | G2: `test_c7_t2b:306` com `NEW_V|OLD_V`, ou proibir qualquer `COL(UMN)` depois de `@defs.sql` |
| M_J5 | `A_gera_defs.sql:15-16` (`SPOOL OFF` entre `SPOOL defs.sql` e o SELECT) | 0 | cego, confirmado | `defs.sql` vazio; B para nas sentinelas (falha fechada), A mostra defs antigo se existir | **Nenhum teste do G1 como escrito** (ver §3, G1) |
| M_J6a | `B_chama.sql:7` (`WHENEVER OSERROR CONTINUE`) | 0 | cego, confirmado | **equivalente na base**: sem diretiva, o padrão do SQL*Plus já é CONTINUE. Só vira mutante útil depois do G1 | G1: no máximo 1 `WHENEVER OSERROR` por script (como `test_l1...:70-71` faz para SQLERROR) |
| M_J6b | `C_audita.sql:5` (`SET DEFINE OFF`) | 0 | cego, confirmado | `'&ref'` literal: falso vazio na auditoria; a consulta do trio dá erro de sintaxe (não falso ENCERRADA) | G1: proibir `SET DEF(INE) OFF`, `SET SCAN OFF`, `SET ESC(APE) ON` fora do cabeçalho |
| M_J7 | `C_audita.sql:25` | 0 | cego, confirmado | falso "no rows selected" com sessão viva | G7 |
| M_J8 | `conferencia_janela.sql:24` | 0 | cego, confirmado | MARCADA com sessão presente vira "recusa, sessão viva": rollback desnecessário (não dá falso ENCERRADA) | G6 |
| M_J9 | `conferencia_janela.sql:21` | 0 | cego, confirmado | só a coluna exibida inverte; a conclusão usa `s.sid` (evidência enganosa) | G6 |
| M_J10 | `conferencia_janela.sql:11` | 0 | cego, confirmado | esconde INVALID | **nenhum G** (J-10 vai ao B4): fica rc=0 depois das correções; ver §4 |
| M_J11 | `conferencia_r_s3.sql:47` | 0 | cego, confirmado | conclusão conta toda a auditoria | G8 (`count == 2`) |
| M_J12 | `conferencia_r_s3.sql:42-43` | 0 | cego, confirmado | ERRO_ORACLE com sessão viva vira "recusa" | G8 |
| M_J13 | `gera_defs_r_s3.ps1:22` | 0 | cego, confirmado | pega a desconhecida mais antiga | G9 |
| M_J14 | `roteiro_janela.md:89` | 0 | cego, confirmado | roteiro manda ligar o gate contra PKG v1 | G4 |
| M_J15 | `roteiro_janela.md:136` | 0 | cego, confirmado | rollback com app ligada (PLS-00306, desconhecido) | G5 |

**Suíte inteira (`tests/`) com os 16 combinados:** ver §1.1.

### 1.1 Suíte inteira

Os 16 mutantes aplicados juntos na cópia, com `pytest -q -rfEs -p no:cacheprovider tests`: M0 = `rc=0 | 1927 passed, 32 skipped` (igual ao baseline); COMBINADO = `rc=0 | 1927 passed, 32 skipped`, nenhuma falha. Nenhum outro arquivo de teste da suíte pega qualquer um deles (os demais testes que citam `entregas` não leem estes artefatos). O M0_final (restauração) roda em segundo plano na sonda; a restauração é feita no `finally` de `roda.py`.

## 2. Achados

| ID | Veredito | Linha real | Prova |
|---|---|---|---|
| J-01 | **confirmado** | `roteiro_janela.md:92` (passo 6 liga o gate), `:93` (passo 7 em sintaxe POSIX), coluna "não, até o passo 7" em `:92`; `app.py:115,687`; `src/main.py:100,148`; `oracle_dba.py:355-361` (e os pontos de recusa `:379,1099,1379,2021,2365`, `main.py:420`, `app.py:370`) | `kill_habilitado()` só lê `os.environ` (`oracle_dba.py:361`); no passo 6 ele já é `True`. O gate entre 6 e 7 é só texto (`:92`). Nuance: em PowerShell, `ORACLE_SANDBOX=1 ... python` não é erro de sintaxe, é comando não encontrado; falha fechada (o pytest não roda), mas empurra o operador a pôr `$env:` no shell, que sobrevive à janela |
| J-02 | **confirmado** | `conferencia_janela.sql:18-28` (projeção sem `a.mensagem` nem `s.status`), rótulo em `:25`; `test_oracle_kill.py:2420`; `roteiro_janela.md:93,121` | `:2420` aceita `ENCERRADA` ou `MARCADA_PARA_KILL`; `:121` fecha a janela com `passed` |
| J-03 | **confirmado em (1)-(3); (4) parcial** | `roteiro_janela.md:126` (conferência e retry com o gate do 6 ligado), `:136` (passo 1 sem checar outros processos nem perfil), `:99` | (1) a ordem de `:126` difere de `:136-138`; as linhas "rollback imediato" (`:122,124,127,128`; `:119` diz só "Rollback") remetem a `:132` e à seção, que tem o passo 2: ali a lacuna é fraca. (2) `failed` + conferência ENCERRADA: sem ação em `:126`. (4) o teto existe implícito (30 min de `:99`); falta só o número de tentativas |
| J-04 | **confirmado** | `B_chama.sql:6` (só SQLERROR), `:64` SPOOL, `:75` chamada, `:18` `@defs.sql`; `A_gera_defs.sql:15,33`; `C_audita.sql`, `conferencia_janela.sql`, `conferencia_r_s3.sql` sem nenhum WHENEVER | fato de código. Que `SP2-0606` (SPOOL) e `SP2-0310` (`@` ausente) disparem `WHENEVER OSERROR` é **esperado pela documentação, não verificado** (L7): medir no ensaio do MODELO |
| J-05 | **(1) confirmado no código; (2)(3)(4) confirmados** | `A_gera_defs.sql:24-27` (sem filtro de conta; só `"` e `'`); `B_chama.sql:8`; `C_audita.sql:22`; `conferencia_r_s3.sql:27` | (1) a afirmação "no `l1_ensaio.txt` rodou como outra conta" **não é verificável**: `l1_ensaio.txt:6` traz `<CONTA>` redigido (L2). (3) com DEFINE OFF, B falha fechado (`&inst_id` não compila; `'&confirma'` ≠ SIM); C e R-S3 dão falso vazio só na consulta pela `ref`; as do trio dão erro. "ESCAPE ON corrompe `DOMINIO\MAQUINA`": inferência não verificada |
| J-06 | **confirmado** (com a ressalva do M_J4) | `B_chama.sql:18-51`; `tests/test_roteiros_janela.py:55-72, 295-313` | M_J1-M_J4 rc=0. `UNDEFINE confirma`: o caso "EOF numa 2ª execução" é inferência; depois de ORA-20003 o `WHENEVER SQLERROR EXIT` (`:6`) já encerra o SQL*Plus, então a 2ª execução na mesma sessão só ocorre depois de uma chamada. Custo baixo, manter |
| J-07 | **confirmado por leitura; sonda dinâmica PENDENTE (sessão principal)** | `gera_defs_r_s3.ps1:11,17,18,22,38`; `oracle_dba.py:1621,1650,2443` (UTC) | `:18` só RESULTADO; `:17` com `Stop` (`:11`); timestamp gravado em UTC. A sonda PowerShell foi barrada pelo guarda (R4, gravação não analisável): ver §5 |
| J-08 | **confirmado** | `C_audita.sql:20-25`; `test_roteiros_janela.py:322-329` | M_J7 rc=0 |
| J-09 | **confirmado** | `conferencia_r_s3.sql:35-49`; `test_roteiros_janela.py:111` (`in`, não `count`), `:315-320` | M_J11, M_J12 rc=0 |

## 3. As correções G1 a G9 fecham os achados?

- **G1 (J-04, J-05(3)).** Fecha J-04 em B com a releitura da `ref`: `@ref.sql` ausente ou antigo leva a `'&ref'` ≠ `:v_ref` e RAISE antes da chamada, com OSERROR pegando ou não o SP2-0310. Lacunas:
  - **M_J5 não morre com o cabeçalho.** Falta teste: em A, nada além de espaço entre `SPOOL defs.sql` e o `SELECT 'DEFINE inst_id`, e o 1º `SPOOL OFF` depois do `;` do SELECT.
  - **M_J6a e M_J6b sobrevivem a um teste que só olha o topo** (a inserção vem depois do cabeçalho). O teste precisa contar 1 `WHENEVER OSERROR` e 1 `WHENEVER SQLERROR` por script (exceto o par do t0 no G6) e proibir `SET DEF(INE) OFF|<outro char>`, `SET SCAN OFF` e `SET ESC(APE) ON` fora do cabeçalho, com abreviações.
  - **Conflito com testes atuais:** `SET DEFINE '&'` na `conferencia_janela.sql` quebra `test_c7_f3:345` já no G1, não só no G6. Alternativa: `SET DEFINE ON` (pela documentação, volta o caractere a `&`; não verificado), que não põe `&` no arquivo.
  - `DEFINE ref = NAO_DEFINIDO` **depois** de `@defs.sql` quebra `test_c7_t2b:305` (proíbe qualquer `DEFINE x =` após o defs). Pôr a sentinela da `ref` junto das 7, antes de `@defs.sql`, tem o mesmo efeito e não muda expectativa.
- **G2 (J-06).** Fecha M_J1-M_J4 se: (a) nenhum `EXCEPTION` em B antes da chamada; (b) o ACCEPT é lido com as linhas de continuação unidas e nenhuma linha do ACCEPT termina em `-`; (c) `NEW_V|OLD_V`, ou nenhum `COL` depois do defs. O `UNDEFINE` não colide com `:303` (`^\s*DEF...` não casa `UNDEF`).
- **G3 (J-05 1,2,4).**
  - A trava de conta em A não pode ser PL/SQL: `test_l1_janelas_a_e_c_so_leem:40` proíbe BEGIN/DECLARE. A forma compatível é `AND USER = 'STARTUP_DIAG'` no WHERE (defs vazio, B para nas sentinelas).
  - A trava que vale é em B, onde está a chamada: `IF '&username' <> 'STARTUP_DIAG' THEN RAISE` antes do ponto de parada. Um `defs.sql` editado à mão passa por A.
  - O `&` no INSTR deve ir como `CHR(38)`: o literal `'&'` dentro de A fica sujeito à substituição do próprio SQL*Plus (inferência).
- **G4 (J-01).** Fecha a ordem e o M_J14 (com teste do texto do passo 3). O gate técnico continua procedural (B5).
- **G5 (J-03).** Fecha (1)-(4) e M_J15 se o teste travar o corpo do passo 1. "Failed + ENCERRADA fecha como sucesso" é aceitação de risco: **PENDENTE APROVAÇÃO**.
  - No passo 1, além do perfil User/Machine, conferir `terminal.integrated.env.windows` do VS Code. O `.env` já é descartado para o gate (`app.py:113`, `main.py:98`).
- **G6 (J-02, B3).** Fecha M_J8 e M_J9 se os testes travarem a linha MARCADA e o CASE de `sessao_presente` exatos. Riscos do t0, todos inferência a medir no ensaio:
  - **OSERROR × `@t0.sql` ausente.** Se o OSERROR pega o SP2-0310, o par `CONTINUE`/`@t0.sql` precisa ser seguido na linha seguinte do `WHENEVER OSERROR EXIT FAILURE` que o rearma. O teste trava a trinca exata e um só `CONTINUE`; o mutante é tirar o rearme. Se não pega, o `CONTINUE` é inerte. As duas hipóteses falham fechado só com o rearme.
  - **`TO_TIMESTAMP('NAO_DEFINIDO')` sob `SQLERROR EXIT`** derruba a conferência. Usar `NVL(TO_TIMESTAMP(NULLIF('&t0','NAO_DEFINIDO'), fmt), <âncora>)`.
  - **Fuso.** `dt_evento` é `TIMESTAMP DEFAULT SYSTIMESTAMP` (`db/ops_kill.sql:27`), ou seja, o relógio do servidor. O t0 deve ser `TO_CHAR(SYSTIMESTAMP, 'YYYY-MM-DD HH24:MI:SS.FF6')`, comparado com `TO_TIMESTAMP` sem TZ. `CURRENT_TIMESTAMP`/`LOCALTIMESTAMP`/`TO_TIMESTAMP_TZ` usam o fuso da sessão do cliente e podem deslocar horas.
  - **t0 antigo ou regravado.** O t0 de rodada anterior inclui linhas a mais (conservador). Um t0 regravado depois da tentativa a esconde, e a conclusão vira "nenhuma linha", ou seja, NAO ENCERRADA e rollback, com evidência perdida. Mitigação: `SPOOL t0.sql CREATE` (recusa sobrescrever; com OSERROR EXIT, aborta).
  - **Conferência abortada pelo novo `SQLERROR EXIT`** (privilégio, ORA-00942): o `j7_conferencia_janela.txt` sai parcial e o roteiro (`:115`, `:137`) não diz se o rollback pode começar. Definir: arquivo com o erro conta como gravado, e o rollback segue dentro do limite. **PENDENTE APROVAÇÃO.**
  - **WHENEVER e SET persistem na sessão do operador** depois do `@`. Rodar a conferência numa sessão SQL*Plus própria, não na do `@rollback_ops_kill_v1.sql` (SQL da Parte C, sha fixo).
- **G7, G8.** Fecham M_J7, M_J11 e M_J12 como descritos.
- **G9 (J-07).** Fecha M_J13 com teste de `-Last 1` no ramo padrão. Riscos:
  - **Aceitar não-RESULTADO só para `fase -eq "INTENCAO"`.** A `RECUSA_PRE_HITL` também tem `id_intervencao` e `parametros` (`oracle_dba.py:1649-1656`), com id de evento e valores possivelmente inválidos.
  - **Linha truncada ignorada.** Se for a última (caso típico de queda), o modo padrão escolhe em silêncio uma desconhecida mais antiga. O aviso precisa do número da linha, e o roteiro manda usar `-IdIntervencao`.
  - **PowerShell 7.** O `ConvertFrom-Json` converte ISO 8601 em `DateTime` local, e `$alvo.timestamp` sai sem offset. A saída do Gemini (`+00:00`) indica Windows PowerShell 5.1 (inferência). A hora local tem de ser calculada a partir do texto bruto, em 5.1 e em 7.

## 4. Riscos novos e residuais

- M_J10 continua rc=0 depois do G1-G9: ele vai ao backlog (B4) ou ganha um teste da 1ª consulta exata. Decisão do responsável.
- O efeito real do WHENEVER OSERROR sobre SP2-0606, SP2-0310 e SP2-0771 é da documentação. Medir no ensaio do MODELO com leitura fornecida (L7).
- Os riscos do G6 (t0) e o fim abortado da conferência estão no §3.
- **PENDENTE APROVAÇÃO:**
  - G5 "failed + ENCERRADA = sucesso";
  - rollback com conferência abortada;
  - a conta-alvo fixa `STARTUP_DIAG` em A e B (o ensaio do MODELO precisa usá-la).

## 5. Sondas a rodar pela sessão principal (barradas para o agente, L33)

PowerShell no scratchpad, cópia `8203763` do `gera_defs_r_s3.ps1`. Log sintético com 3 linhas: RESULTADO `a*32` desconhecida (sid 10), RESULTADO `b*32` desconhecida (sid 20) e INTENCAO `c*32` (sid 30). Rodar em `powershell.exe` 5.1 e em `pwsh` 7:

| Sonda | Comando | Esperado na base |
|---|---|---|
| (a) | `-Log orfa.log` | sid 20 |
| (b) | `-Log orfa.log -IdIntervencao c*32` | throw "Nenhuma linha RESULTADO" |
| (c) | log com a última linha `{"fase":"RESULTADO","id_inter` | throw do ConvertFrom-Json |
| (d) | saída do `timestamp` | 5.1 com `+00:00`; 7 a conferir |
