# C7 do plano `1.11-sandbox-transicao`: conferência do diff do K contra o C1 e o C1b

- **Autor:** subagente `seguranca`, modelo `claude-opus-5-5`, em 2026-11-30. Só leitura. Não houve conexão com o Oracle nem pytest da suíte. Rodei duas sondas de pytest no scratchpad, sem Oracle e sem `ORACLE_SANDBOX` (§6).
- **Base:** `main`, HEAD `14bf4b9`, mais o diff não commitado de `tests/test_oracle_kill.py`, `tests/fakes_oracle.py` e `docs/` e o arquivo novo `docs/entregas/1.11/sqlv2/roteiro_t4_nls.sql`.
- **Insumos:** `decisao_c1.md`, `decisao_c1b.md`, o plano (§3 e §5), `mut_k_testes.md`, `mut_k_fake.md`, `controle_negativo_k.txt` e `regressao/resumo.txt`.
- **Veredito:** **NÃO CONFORME** em 2 pontos pequenos, os dois só em testes (§3). O resto está conforme as decisões C1 e C1b. Nada aqui pede mudança em `oracle_dba.py`, `conftest.py`, `db/` nem `registry/`.
- **Guarda:** o guarda barrou o `git grep` do §5 (R1: "git com subcomando indeterminado"). Não contornei o git. Rodei a mesma busca com a ferramenta Grep, que é a busca padrão de conteúdo (§3, N1). A sessão principal deve rodar o `git grep` do §5 para registrar o resultado.

## 1. Fatos verificados agora

| # | Fato | Onde |
|---|---|---|
| V1 | Gate primeiro: S1 exige `_exigir_pkg_kill_v2()` como 1º comando, antes de todo `connect`, nos 12 nomes de `NOMES_SANDBOX_KILL`, e os 12 cumprem | `test_oracle_kill.py:2017-2030`, `2100-2112` |
| V2 | Prova da versão: lista exata de formais, `overload` nulo e `defaulted='N'`. Qualquer outro resultado dá `pytest.fail` (nunca skip); a outra versão conhecida dá skip | `1914-1936` |
| V3 | A lista v1 do teste é igual à spec de `rollback_ops_kill_v1.sql:13-17`, sem DEFAULT. A v2 é igual a `parte2.sql` (S8 compara com a fonte de `matar_sessao_oracle`) | `rollback_ops_kill_v1.sql:13-17`; `test_oracle_kill.py:2312-2323` |
| V4 | S2 exige exatamente uma `_exigir_versao_pkg_kill(<Name>, <literal>)`, com a versão da lista, numa linha anterior a toda `matar_sessao_oracle(` e a todo `execute` de bloco direto | `2115-2127` |
| V5 | Alvo à prova de versão, como na tabela do C1 §2: blocos diretos e T6d com `SID_INEXISTENTE = 999999`; T1 com `_com_logon_divergente(...)`; T3, T5a e o usuário protegido com alvo aberto, e um PKG v1 neles dá PLS-00306 | `1871`, `2221-2244`, `2568-2600`, `2633-2711`, `2843-2861` |
| V6 | Usuário protegido: a chamada foi para dentro do `try` da conexão MUT, e a asserção é `== "USUARIO_PROTEGIDO"`. O reforço está declarado em comentário | `2489-2523` (asserção em `2517`) |
| V7 | MUT só lê: os 2 helpers fazem só `SELECT` em `OPS_OWNER.OPS_KILL_AUDIT`, filtrados por `ref` ou pelo trio. S7 trava SQL literal, sem `FOR UPDATE`, `commit`, `callproc` ou `executemany` | `1973-2014`, `2286-2309` |
| V8 | Sem `ORACLE_SANDBOX=1`, `setenv`, escrita em `os.environ` ou `monkeypatch` nos sandbox. No diff, `ORACLE_SANDBOX` só aparece no comentário `+619`. S6 trava isso | grep do diff; `2267-2283` |
| V9 | O fake não muda de comportamento: o codec continua `utf-8`, vindo de `CODEC_DO_CHARSET_SIMULADO[CHARSET_SIMULADO_LENGTHB]`. `PREMISSA_CHARSET_MODELO` saiu, e só resta o texto da mensagem do helper | `fakes_oracle.py:24-31`, `150-152`; grep em `*.py` |
| V10 | K3: as expectativas não mudaram (`"é"*128` dá PARAM_INVALIDO). Só o comentário e a docstring mudaram, agora como hipótese AL32UTF8 | `test_oracle_kill.py:888`, `894-898` |
| V11 | T1: o log local recebe o texto cru do erro em WARNING (`erro=...`), e é isso que o `caplog` lê para achar o PLS-00306. O resultado leva só o 1º código (`ORA-06550`), e o desconhecido é True depois do `execute` | `oracle_dba.py:241-257`, `1161`, `1229-1253` |
| V12 | `campos_divergentes` vem como `PROGRAM` ou `LOGON_TIME` (lista com vírgulas e `RTRIM`). O `campo.upper()` do T3 e do T5a bate | `parte2.sql:123-128` |
| V13 | T6c: o PKG recusa a `ref` maiúscula pelo `REGEXP_LIKE(.., '^[0-9a-f]{32}$', 'c')` | `parte2.sql:107-108` |
| V14 | Evidência: `mut_k_testes` 21 DETECTADAS e 0 PASSOU; `mut_k_fake` 2 de 2 (o `M_FAKE_UM_BYTE` derruba os 3 casos `"é"*128`, L23); regressão com 49 conjuntos, 235 mutantes e rc=0 em todos (somado com `awk`); controle negativo: S2 e S5 falham no HEAD para o usuário protegido | arquivos citados |
| V15 | O `repr` de `oracledb.Connection` (26.1.0) é `<oracledb.Connection to {username}@{dsn}>` | `inspect.getsource`, sonda §6 |

## 2. Veredito por ponto do pedido

| Ponto | Veredito |
|---|---|
| Gate primeiro | CONFORME (V1) |
| Prova da versão por `ALL_ARGUMENTS` antes de toda chamada ao PKG; outra versão pula, desconhecida falha | CONFORME (V2-V4). Os testes de bloco direto provam e executam na mesma conexão KILL (T2 em `2604-2625`; T6a/b/c), como manda o C1 §4. Só que nenhum teste estático trava a "mesma conexão" do `execute` (residual R3) |
| Alvo à prova de versão | CONFORME (V5) |
| MUT só SELECT na auditoria | CONFORME (V7) |
| Sem ALTER SESSION nem SQL de sessão no Python | **NÃO CONFORME no grep do §5, só por texto** (N1). Não há SQL de sessão no Python: o `ALTER SESSION` fica só em `roteiro_t4_nls.sql:26-27`, no SQL do operador |
| Sem `ORACLE_SANDBOX=1` no processo | CONFORME (V8) |
| Mensagens sem dados (L57) | **NÃO CONFORME** (N2): a falha de `_sessao_viva(conn_alvo, ...)` dentro do `assert` imprime usuário@DSN. As demais mensagens levam só código, nome de campo ou números |
| Reforço declarado do usuário protegido | CONFORME (V6). Falta registrar na lista de alterações do commit e no GOVERNANCA_LOG (é da sessão principal) |
| Rótulo do fake sem mudar comportamento | CONFORME (V9, V10, V14) |
| Docs (`implantacao.md` §4.1 e §5, roteiro 2b/4/5b) | CONFORME. Contagens conferidas: 22 sandbox = 4 atuais + 16 novos + 2 de privilégio. No 2b/5b: 4 passed e 18 skipped. No 4: 21 passed e 1 skipped. O +16 bate com o skipped 16 → 32 do baseline |

## 3. Não conformidades, mudança mínima e prova

**N1. O grep 3.2 do §5 acha uma linha (L69).** `docs/PROCESSO.md:200` (`alter[[:space:]]+(system|session)`, `-i`, `*.py`) casa com a docstring do S6 em `tests/test_oracle_kill.py:2269`, no trecho "nem alter session/system em minúsculas". O Grep desta conferência mostra essa única linha em `*.py`. O aceite exige "nenhuma linha".
- **Mudança:** reescrever o trecho, por exemplo "nem comando de sessão ou de sistema em minúsculas", sem mudar o padrão do grep nem abrir exceção (L69). A regex do S6 (`2280`) não casa, porque depois de `alter` vem `\s`, não espaço.
- **Prova:** o próprio `git grep` do §5. Controle negativo: hoje dá 1 linha; depois da mudança, 0.

**N2. Falha do `_sessao_viva` vaza usuário@DSN (L57).** Em `2594` (T1), `2661` (T3) e `2701` (T5a), a forma é `assert _sessao_viva(conn_alvo, ...), "alvo não está vivo"`. Quando a asserção falha, o pytest acrescenta `+ where False = _sessao_viva(<oracledb.Connection to USUARIO@DSN>, inst, sid, serial)` (sonda S-a, §6). Isso acontece justamente no caso de kill indevido, e a saída do ensaio é versionada. O projeto não grava DSN no log (`oracle_dba.py:249`).
- **Mudança:** `viva = _sessao_viva(conn_alvo, ...)` e depois `assert viva, "alvo não está vivo"`, nos 3 pontos. Medido na sonda S-b: a saída fica só `assert False` (L17).
- **Teste:** acrescentar ao S6, ou criar um S10: nas funções `sandbox_only`, nenhum `ast.Assert` contém `ast.Name` com `id` começando por `conn`.
- **Controle negativo:** a regra, rodada por AST sobre o arquivo atual, acusa exatamente `2594`, `2661` e `2701` (S-c).
- **Mutante sugerido:** `M_SB21_CONEXAO_NO_ASSERT`, que volta uma das 3 formas. Depois rodar de novo o `mut_k_testes`, com m0.

## 4. Ataques

| Ataque | Desfecho |
|---|---|
| TOCTOU: o PKG troca entre a prova e a chamada | Falha, sem kill indevido (tabela do C1 §2, conferida em V5). No T2, um v1 contra `SID_INEXISTENTE` não levanta, e o `pytest.raises` falha com "DID NOT RAISE" |
| Versão desconhecida, 0 linhas (I1 falso) ou DEFAULT | `pytest.fail` antes da chamada (V2). No ensaio, isso vira failed, não skipped: a regra de parada do roteiro pega |
| Exceção ou interrupção no meio | As conexões estão em `try/finally`. A pior sobra é uma sessão DIAG ociosa (C1 §10) |
| Resultado desconhecido depois do `execute` | O T1 espera desconhecido True. Nos demais, ele vira falha visível; o alvo é inexistente ou descartável |
| `.env`, perfil do Windows, `python.envFile` do VS Code | Sem mudança desde o C1 §10. Nenhum teste novo carrega `.env` nem escreve ambiente (S6) |
| Concorrência CLI × Web × abas | Os testes não passam pela aplicação. Um segundo pytest concorrente pode mudar a contagem do T2 pelo trio `(1, 999999, 1)`, que o `_alvo_nao_encontrado` e os T6 também gravam. O resultado é falha falsa e visível, nunca kill (R2) |
| Entradas da aplicação (LLM, CLI, Web e rerun do Streamlit) | Inalteradas: o diff é só de testes e docs |

**Registros:** o JSONL de aprovação, o e-mail e o `auditoria_oracle.log` não são tocados pelos sandbox, que chamam `matar_sessao_oracle` direto, sem HITL. Em `OPS_KILL_AUDIT` ficam linhas no MODELO, uma por chamada que passa da compilação (T3, T5a, T6a-d, alvo inexistente e protegido). T1 e T2 não gravam linha, porque o bloco não compila. A conta KILL só executa o PKG e lê `ALL_ARGUMENTS` e `LENGTHB` em `DUAL`.

## 5. Residuais e decisões do responsável

- **R1:** o `roteiro_t4_nls.sql:6` diz "sem credenciais (L57)". O SPOOL da janela A imprime `username`, `program` e `machine` (`:12-15`), e a `machine` pode trazer o domínio da organização. A regra completa está em `roteiro_ensaio_4_1.md:9`. Recomendo que a linha 6 cite essa regra. É texto, não bloqueia.
- **R2:** a contagem do T2 pelo trio é sensível a outra rodada concorrente (§4).
- **R3:** nenhum teste estático trava que o `execute` de bloco direto use a mesma conexão da prova. Não é risco de kill, porque o alvo é `SID_INEXISTENTE`.
- **R4:** quando um sandbox falha, o log capturado do `oracle_dba` mostra o texto do erro Oracle (e host:porta, se a sonda de rede falhar). Isso já era assim; a redação do roteiro (`:9`) cobre.
- Seguem valendo P5 (o banco é o MODELO?) e o residual NULL × NULL do P2.
- **PENDENTE APROVAÇÃO:** nada novo. Sem privilégio, `db/`, `registry/` ou mudança na lista de usuários protegidos.

## 6. Sondas (scratchpad, sem Oracle, `env -u ORACLE_SANDBOX`, `-p no:cacheprovider`)

- **S-a:** `assert _sessao_viva(conn_alvo, 1, 2, 3), "..."` com um objeto cujo `repr` é `<oracledb.Connection to USUARIO_X@host-y:1521/svc_z>`. A saída mostra `+ where False = _sessao_viva(<oracledb.Connection to USUARIO_X@host-y:1521/svc_z>, 1, 2, 3)`.
- **S-b:** a forma `viva = ...; assert viva, "..."`. A saída mostra só `AssertionError: alvo não está vivo` / `assert False`.
- **S-c:** a regra por AST sobre `tests/test_oracle_kill.py`, em `python -I`, só leitura. Acusa T1 `2594`, T3 `2661` e T5a `2701`, todos com `conn_alvo`.
