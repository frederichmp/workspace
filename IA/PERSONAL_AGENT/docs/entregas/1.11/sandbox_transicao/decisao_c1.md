# C1 do plano `1.11-sandbox-transicao`: decisão de segurança para T1 a T6

- **Autor:** subagente `seguranca`, modelo `claude-opus-5-5`, em 2026-11-26. Só leitura; não houve conexão nem pytest.
- **Base:** `main`, HEAD `871ae13`, mais o working tree da parte A do SQL v2. Baseline: 1769 passed, 16 skipped.
- **Insumo:** `passo0.md` e o plano, §1 a §4.
- **Veredito:** **PENDENTE.** As decisões técnicas estão abaixo e não pedem mudança em `oracle_dba.py`, `conftest.py` nem `db/`. Faltam as confirmações do responsável da §9.
- **Guarda:** um `grep -rn` pelo Bash, que listava `app.py`, foi barrado (R2: busca recursiva sobre a raiz). Segui o caminho que a própria mensagem indica, a ferramenta Grep limitada a `src/`, e não tentei contornar. A informação buscada era acessória: a configuração de logging.

## 1. Fatos verificados agora

| # | Fato | Onde |
|---|---|---|
| F1 | O `sandbox_only` pula sem `ORACLE_SANDBOX == "1"` | `tests/conftest.py:185-188` |
| F2 | O gate dos sandbox é `OPS_KILL_PKG_VERSAO == "2"` e nada mais. Não prova a versão instalada | `tests/test_oracle_kill.py:1871-1874` |
| F3 | A função de produção só chama o PKG com `kill_habilitado()`, e chama com o bloco de 9 formais. `execute_iniciado=True` vem antes do `execute`. Erro do Oracle volta como ERRO_ORACLE, `resultado_desconhecido=True` e `codigo_erro` = o primeiro `ORA-` | `oracle_dba.py:1099-1104`, `1161-1187`, `1229-1253`, `139`, `226-238` |
| F4 | A validação local limita a 128 **caracteres**; o PKG limita a 128 **bytes** (`LENGTHB`). A `ref` local é `[0-9a-f]{32}` | `oracle_dba.py:107`, `1000-1009`, `46`, `1039`; `parte2.sql:104-108` |
| F5 | Ordem no PKG v2: (1) parâmetros, PARAM_INVALIDO; (2) PROPRIA_SESSAO; (3) SELECT com `DECODE(UTL_RAW.CAST_TO_RAW(..))`; (4) ALVO_DIVERGENTE; (5/6) NAO_USUARIO e USUARIO_PROTEGIDO. O `registra`, com transação autônoma e COMMIT, grava todo desfecho, inclusive PARAM_INVALIDO; em PARAM_INVALIDO as colunas `alvo_*` ficam nulas e a `ref` é gravada com `SUBSTRB(..,1,64)` | `ops_kill_v2_migracao_parte2.sql:55-63`, `100-200` |
| F6 | O bloco do Python v1 usa 4 associações nomeadas: `p_inst_id`, `p_sid`, `p_serial`, `p_status` | `git show ede7525:.../oracle_dba.py:772-777` |
| F7 | `OPS_KILL_AUDIT` tem `id` (identity), `dt_evento`, `inst_id`, `sid`, `serial_no`, `alvo_*`, `status_codigo`, `ref_aprovacao VARCHAR2(64)` e `campos_divergentes` | `item6/ops_kill.sql:25-39` |
| F8 | **Achado.** `test_sandbox_kill_propria_sessao_ou_usuario_protegido` fecha a conexão MUT (finally em 2004-2008) **antes** de chamar `matar_sessao_oracle` (2011). A §5 da `implantacao.md:222` exige "com a conexão alvo aberta" (achado 6.5), e o código atual não cumpre | `test_oracle_kill.py:1991-2016` |
| F9 | `test_sandbox_kill_param_invalido` usa `sid=-1`, que a validação local recusa antes do getenv. Não chega ao PKG, e o docstring "caso validado no MODELO" engana | `test_oracle_kill.py:1964-1988`; `oracle_dba.py:1062-1076` |
| F10 | Com o `python-oracledb` 26.1.0 instalado, `ConnectParams(program="", machine="")` devolve os padrões (`sys.executable` e o nome do host), não vazio. Sonda local sem conexão: `python -I -c "...ConnectParams(program='', machine='')..."` | sonda de 2026-11-26 |
| F11 | O grep de regressão do §5 recusa `alter\s+(system\|session)` em `*.py` | `docs/PROCESSO.md:200` |
| F12 | O `logger` do `oracle_dba` não tem handler próprio. Os `FileHandler` só existem quando `src/main.py` é importado | `oracle_dba.py:70`; `src/main.py:121-127` |

**Inferência**, que só o banco confirma (L7):
- I1: a conta KILL enxerga `ALL_ARGUMENTS` do `PKG_OPS_KILL` por ter EXECUTE, como diz a documentação.
- I2: com F8, o PKG v2 devolve ALVO_NAO_ENCONTRADO, porque a sessão MUT já saiu da GV$SESSION, e o passo 4 do ensaio falharia.
- I3: o charset do MODELO é multibyte. É a premissa do fake no K3, `test_oracle_kill.py:894-897`, ainda não verificada.

## 2. Regra que vale para todos: o alvo à prova de versão

A prova da versão sozinha não fecha a TOCTOU: o PKG pode ser trocado entre a leitura de `ALL_ARGUMENTS` e o `execute`, pela parte 2 ou pelo rollback rodando em paralelo. **Decisão:** além da prova, cada teste escolhe um alvo e uma identidade que **nenhuma** das duas versões encerra, a não ser no caso único em que encerrar é o esperado. Assim a troca de versão no meio do teste dá falha e nunca kill indevido.

| Teste | Versão exigida | Alvo e identidade | Se a versão trocar entre a prova e a chamada |
|---|---|---|---|
| `_sessao_valida_encerrada` (atual) | 2 | DIAG descartável, identidade correta (o kill é o esperado) | v1: PLS-00306, sem kill |
| `_alvo_nao_encontrado` (atual) | 2 | `SID_INEXISTENTE` | sem kill em nenhuma versão |
| `_param_invalido` (atual) | 2 | local, não chega ao PKG (F9) | — |
| `_usuario_protegido` (atual, corrigido) | 2 | sessão MUT **aberta** | v1: PLS-00306 |
| T1 | **1** | DIAG descartável aberta, `logon_time` −1 s | v2: ALVO_DIVERGENTE, sem kill |
| T2 | 2 | `SID_INEXISTENTE` | v1: alvo inexistente, sem kill |
| T3 | 2 | DIAG descartável aberta, divergente | v1: PLS-00306 |
| T5a | 2 | DIAG descartável aberta, `program`/`machine` esperado `None` | v1: PLS-00306 |
| T6a, T6b, T6c | 2 | `SID_INEXISTENTE` | v1: PLS-00306 |

## 3. Decisão por T

| T | Forma | Chamada | Esperado (asserções) | Auditoria |
|---|---|---|---|---|
| **T1** Python v2 × PKG v1 | pytest sandbox | `matar_sessao_oracle`, alvo da §2 | `status_banco == "ERRO_ORACLE"`, `codigo_erro == "ORA-06550"`, `resultado_desconhecido is True` (F3); registro do `caplog` no logger do `oracle_dba` com `PLS-00306` (F12; o JSON só leva o código); alvo vivo: linha na GV$SESSION e `SELECT 1 FROM DUAL` na conexão alvo | contagem por (inst, sid, serial) do alvo, antes = depois |
| **T2** bloco v1 × PKG v2 | pytest sandbox | `cursor.execute` do `BLOCO_V1_LITERAL` (F6) pela conexão KILL **da prova**, `p_sid=SID_INEXISTENTE` | `oracledb.DatabaseError` com `ORA-06550` e `PLS-00306`. "Alvo vivo" fica vazio por construção: não há alvo, e isso é declarado | contagem pelo trio inexistente, antes = depois |
| **T3** divergência | pytest sandbox, parametrizado em `program` e `logon_time` | `matar_sessao_oracle`, `{**ident, "program": "T3_PROGRAMA_DIVERGENTE"}` ou `logon_time - 1 s` | `ALVO_DIVERGENTE`, `resultado_desconhecido is False`, `mensagem == MENSAGEM_ALVO_DIVERGENTE`; alvo vivo | 1 linha por `ref`: `status_codigo` ALVO_DIVERGENTE, `campos_divergentes` igual a `PROGRAM` ou `LOGON_TIME` **exatamente**, `alvo_*` iguais aos observados |
| **T4** NLS linguístico | **roteiro SQL do operador** (§7). Fora do pytest por três motivos: a regra "nunca SQL de sessão no Python", o grep F11 e o modo thin, que não lê `NLS_*` | SQL*Plus como STARTUP_KILL | ALVO_DIVERGENTE, com controle positivo de que a sessão está mesmo CI | 1 linha por `ref`, `campos_divergentes = PROGRAM` |
| **T5a** null-safe, esperado NULL × observado não nulo | pytest sandbox, parametrizado em `program` e `machine` | `matar_sessao_oracle` com o campo `None` | pré-condição: o observado não é nulo, senão `pytest.fail` **antes** da chamada; ALVO_DIVERGENTE; alvo vivo | 1 linha por `ref`, `campos_divergentes` = o campo |
| **T5b/T5c** observado NULL | **não provável** em sandbox com o driver thin 26.1.0 (F10). Prova substituta: T5-expr e a estrutura estática | — | — | — |
| **T5-expr** (recomendado) | pytest sandbox, conta DIAG, só `SELECT ... FROM DUAL`, sem PKG | `DECODE(UTL_RAW.CAST_TO_RAW(a), UTL_RAW.CAST_TO_RAW(b), 0, 1)` para NULL/NULL, 'x'/NULL, NULL/'x' e 'x'/'x' | 0, 1, 1, 0: prova no banco real a expressão do F5 | — |
| **T6a** >128 bytes pelo caminho de produção | pytest sandbox, parametrizado em `username`, `program` e `machine` | `matar_sessao_oracle` com `"é"*128` (passa no limite local, F4), alvo inexistente | pré-condição na conexão da prova, `SELECT LENGTHB(:v) FROM DUAL` > 128, senão `pytest.fail("PREMISSA_CHARSET ...")`, porque a premissa do K3 seria falsa (I3); PARAM_INVALIDO, `resultado_desconhecido is False` | 1 linha por `ref`: PARAM_INVALIDO, `alvo_*` e `campos_divergentes` nulos |
| **T6b** fronteira | pytest sandbox | `"é"*64` em `program` (pré-condição `LENGTHB == 128`), alvo inexistente | ALVO_NAO_ENCONTRADO: prova que é `>` e não `>=` | 1 linha por `ref`, ALVO_NAO_ENCONTRADO |
| **T6c** `ref` maiúscula | pytest sandbox, bloco direto de 9 formais na conexão da prova | `ref = ("f" + uuid4().hex[1:]).upper()`, sempre com letra; alvo inexistente | `p_status == "PARAM_INVALIDO"` | 1 linha pela `ref` maiúscula |

Outras decisões:
- **Corrigir o teste do usuário protegido (F8):** a chamada vai para dentro do `try` da conexão MUT. A asserção aperta para `== "USUARIO_PROTEGIDO"`, porque PROPRIA_SESSAO é impossível com chamador KILL e alvo MUT. É reforço, e vai declarado na lista de alterações.
- **Teste do PARAM_INVALIDO local (F9):** fica como está. Só o docstring muda, para "validação local; não chega ao PKG". O T6 passa a provar o PKG.
- **Sem dado de identidade na saída (L57):** o `program` observado é o `sys.executable`, e o caminho dele traz o usuário do Windows. Toda comparação com identidade ou linha de auditoria vai para uma variável booleana antes do `assert`, com mensagem só com nome de campo ou código. A saída do ensaio é versionada.

## 4. Gates e prova da versão

1. **G0:** `@pytest.mark.sandbox_only` (F1).
2. **G1:** o 1º comando é `_exigir_pkg_kill_v2()`, sem mudança, em **todos** os testes que chamam o PKG, inclusive o T1. No sandbox, o significado da variável fica assim: o operador autoriza chamar o PKG nesta rodada. A versão quem diz é o banco. Não entra variável nova, nem `monkeypatch` de `OPS_KILL_PKG_VERSAO` em teste sandbox. O T1 usa a variável igual a 2 do operador, que o gate de produção também exige (F3).
3. **G2, prova da versão pela conta KILL:**
   - Helper puro `_versao_pkg_kill_instalada(conn) -> int`:
     ```sql
     SELECT position, argument_name, in_out, overload, defaulted FROM all_arguments
      WHERE owner = 'OPS_OWNER' AND package_name = 'PKG_OPS_KILL'
        AND object_name = 'KILL_SESSION' AND data_level = 0
      ORDER BY overload NULLS FIRST, position
     ```
   - Devolve 1 só com a tupla exata v1 `(1,P_INST_ID,IN) … (4,P_STATUS,OUT)` e 2 só com a tupla exata v2 de `parte2.sql:31-39`. Nos dois casos, `overload` nulo e `defaulted = 'N'` em todas as linhas.
   - Qualquer outro resultado dá `pytest.fail("PKG_OPS_KILL não reconhecido")`, **nunca skip**: 0 linhas (I1 falso), contagem certa com nome errado, sobrecarga, DEFAULT ou IN/OUT trocado.
   - `_exigir_versao_pkg_kill(conn, versao)`: a outra versão conhecida dá `pytest.skip("PKG_OPS_KILL instalado é vN; este teste exige vM")`, como manda a decisão 5 da `implantacao.md:233`.
   - Nos testes de bloco direto (T2 e T6c), a prova e o `execute` usam a **mesma** conexão KILL, um logo depois do outro.
   - Nos testes por `matar_sessao_oracle`, a prova abre a própria conexão KILL, em `try/finally`, logo antes da chamada. A janela restante fica neutralizada pela §2.
4. **G3:** o alvo da §2.

A ordem das chamadas na rodada dá **falha fechada**:
- erro na prova: erro de teste, sem chamada;
- versão desconhecida: falha, sem chamada;
- versão trocada no meio: falha, sem kill.

**Não falha fechada:** `ORACLE_SANDBOX=1` com o `ORACLE_DSN` apontando para fora do MODELO. Esse residual já existia, e o §2 limita o dano: só morre a sessão DIAG do próprio teste. Ficariam linhas de auditoria nesse banco.

## 5. Conta de leitura da auditoria

- **Decisão:** a MUT, que é `startupadmin` e DBA (`implantacao.md:416-428`). É a única da lista fechada (`conftest.py:34-47`) que lê `OPS_OWNER.OPS_KILL_AUDIT` sem grant novo. A DIAG tem só `SELECT_CATALOG_ROLE` (dicionário). A READ tem privilégios pendentes (`implantacao.md:242`).
- **Uso:** só em dois helpers de leitura:
  - `_auditoria_por_ref(ref)`;
  - `_contar_auditoria_alvo(inst, sid, serial)`.
- **Por que filtrar por `ref` ou por trio, e não por contagem total:** as duas formas resistem a concorrência (CLI, Web ou outro operador no MODELO) e a linhas antigas com o mesmo trio. A linha aparece já no retorno da chamada, pela transação autônoma com COMMIT (F5).
- **Cobertura:** a decisão 4 aceitou o risco de a MUT ser DBA, "exclusivamente MODELO, para validações e simulações". A leitura automatizada no pytest é um uso novo dentro desse escopo e precisa da confirmação P1 da §9.
- **Alternativa, se o responsável recusar:** o teste não lê a auditoria. O roteiro manda o operador consultar por `dt_evento >= <início da rodada>` e comparar com as `ref` e os trios.

## 6. Os 4 sandbox atuais com o PKG v1

**Hoje**, com `OPS_KILL_PKG_VERSAO=2` e o PKG v1:
- `_sessao_valida_encerrada`, `_alvo_nao_encontrado` e `_usuario_protegido` recebem ERRO_ORACLE e **falham**. Não matam nada: o bloco de 9 não compila (`implantacao.md:90`; é o esperado pela documentação de PL/SQL);
- `_param_invalido` **passa**, mas vazio (F9).

Sem a variável, os 4 pulam no G1.

**Depois do K:** com o v1, os 4 pulam com o motivo de versão do G2, e o T1 passa. Com o v2, o T1 pula e os demais passam. O caso do usuário protegido só passa com a correção do F8.

## 7. T4: roteiro do operador e mudanças no roteiro do ensaio

**T4**, num novo `docs/entregas/1.11/sqlv2/roteiro_t4_nls.sql` (arquivo previsto no plano). O `ALTER SESSION` fica no SQL do operador, nunca no Python.
1. **Janela A**, STARTUP_DIAG: ler o próprio inst, sid e serial e a identidade na GV$SESSION, com `logon_time` em `TO_CHAR(..,'YYYY-MM-DD HH24:MI:SS')`.
2. **Janela B**, STARTUP_KILL:
   - `ALTER SESSION SET NLS_COMP=LINGUISTIC` e `NLS_SORT=BINARY_CI`;
   - conferir `NLS_SESSION_PARAMETERS`;
   - **controle positivo** `SELECT CASE WHEN 'abc' = 'ABC' THEN 'CI_ATIVO' ELSE 'BINARIO' END FROM dual`. Se der `BINARIO`, parar: o T4 não provaria nada.
3. **Janela B:** a mesma consulta de `ALL_ARGUMENTS` da §4, com 9 linhas exatas, senão parar.
4. **Janela B:** bloco de 9 formais com o `program` observado com as maiúsculas trocadas (o operador confere que ele tem letra) e os demais campos iguais. `ref` = `LOWER(RAWTOHEX(SYS_GUID()))`. Imprimir `p_status`: o esperado é `ALVO_DIVERGENTE`.
5. **Janela A:** `SELECT 1 FROM dual` responde, o que mostra a sessão viva.
6. **Conferência da auditoria,** pelo STARTUPADMIN: a linha da `ref` com `campos_divergentes = 'PROGRAM'`, e só isso. Isso prova que os outros campos bateram.

Se a comparação estiver errada, quem morre é a janela A, que é descartável.

**Ensaio** (`roteiro_ensaio_4_1.md`):
- **Novo passo 2b**, depois do 2 e antes da parte 2, com o PKG v1 e o Python v2 (`main`), `ORACLE_SANDBOX=1` e `OPS_KILL_PKG_VERSAO=2`:
  - T1 **passed**;
  - os testes que exigem v2 **skipped** pelo motivo de versão;
  - os de privilégio e o T5-expr **passed**.

  Assim a prova da versão passa pelo banco real (I1) **antes** de qualquer chamada do T2.
- **Passo 4:** a lista nova; o T1 skipped por versão.
- **Novo passo 5b**, depois do rollback, com o Python v2: o T1 **passed**. Prova que rollback com Python v2 em produção falha fechado.
- **Passo 4, coluna "Conferir":** sai "PROPRIA_SESSAO/USUARIO_PROTEGIDO" e entra só USUARIO_PROTEGIDO.
- **Contagens:** a lista exata de passed e skipped de cada passo, com os nomes reais, sai depois do K.
- **Shell:** o shell do ensaio não roda o app. No 2b, com a variável em 2 e o PKG v1, todo kill do app terminaria em ERRO_ORACLE desconhecido. Falha fechado, mas faz barulho.

## 8. Testes sem conexão (estilo K5) e mutantes

**Testes:**
- **S0, completude:** toda função `sandbox_only` do arquivo que chama `matar_sessao_oracle` ou tem constante com `PKG_OPS_KILL` está em `NOMES_SANDBOX_KILL`, e esse dicionário traz a versão exigida: T1 → 1, demais → 2.
- **S1:** o K5 do gate, `test_oracle_kill.py:1768-1784`, estendido aos nomes novos.
- **S2:** há exatamente uma `_exigir_versao_pkg_kill(<Name>, <int literal>)`; o literal é igual a `NOMES_SANDBOX_KILL[nome]`; a linha dela vem antes de toda `matar_sessao_oracle(` e de todo `.execute(` de bloco com `PKG_OPS_KILL`.
- **S3:** os helpers do G2 com cursor fake.
  - Resultados: v1 → 1; v2 → 2. Dão `Failed`: 0 linhas, 9 linhas com um nome trocado, `overload='1'`, v1 e v2 juntos, `defaulted='Y'`, `P_STATUS` IN.
  - `_exigir…(conn, 2)` com v1 → `Skipped`; com desconhecida → `Failed`, e não `Skipped`.
  - O SQL capturado traz os três filtros e `data_level = 0`.
- **S4, alvo à prova de versão:** nos `execute` de bloco direto e nos T6a e T6b, `p_sid`/`sid` é o `Name` `SID_INEXISTENTE`, com valor 999999. No T1, `identidade_esperada=` é a chamada de `_com_logon_divergente(...)`.
- **S5, alvo aberto:** em `_encerrada`, `_usuario_protegido`, T1, T3 e T5a, toda `matar_sessao_oracle` fica no `body` do `try` que segue o `connect` do alvo. **Controle negativo:** falha no código atual, em `_usuario_protegido` (F8).
- **S6:** nas funções `sandbox_only`, fora as 2 de privilégio negativo: nenhuma constante com `ALTER`, `NLS_`, `DBMS_SESSION` ou `SET_NLS`; nenhum parâmetro `monkeypatch`; nenhum `setenv` ou `os.environ[...] =`.
- **S7:** só `_usuario_protegido` e os dois helpers de auditoria citam `ORACLE_USER_MUT`. Nos helpers, todo SQL começa com `SELECT`, cita `OPS_OWNER.OPS_KILL_AUDIT` e não tem `FOR UPDATE`; não há `.commit(`.
- **S8:** as associações `\w+\s*=>` do `BLOCO_V1_LITERAL` são exatamente as 4 do F6, e as do bloco v2 direto são exatamente as 9 de `oracle_dba.py:1166-1174`.

**Mutantes** (`tools/controle_mutacao.py`; m0 passa e cada um morre):

| Mutante | Morto por |
|---|---|
| `M_SB1_SEM_PROVA_VERSAO` | S2 |
| `M_SB2_T2_EXIGE_V1` | S2 |
| `M_SB3_T1_EXIGE_V2` | S2 |
| `M_SB4_PROVA_DEPOIS_DA_CHAMADA` | S2 |
| `M_SB5_VERSAO_SO_CONTAGEM` | S3 |
| `M_SB6_IGNORA_OVERLOAD` | S3 |
| `M_SB6B_IGNORA_DEFAULTED` | S3 |
| `M_SB7_DESCONHECIDA_VIRA_SKIP` | S3 |
| `M_SB8_SEM_FILTRO_OWNER` | S3 |
| `M_SB9_BLOCO_DIRETO_ALVO_REAL` | S4 |
| `M_SB10_T1_IDENTIDADE_REAL` | S4 |
| `M_SB11_CHAMADA_FORA_DO_TRY` (é o código atual) | S5 |
| `M_SB12_ALTER_SESSION_NO_TESTE` | S6 |
| `M_SB13_MUT_ESCREVE` | S7 |
| `M_SB14_BLOCO_V1_COM_5_ARGS` | S8 |
| `M_SB15_T3_SEM_GATE` | S1 |
| `M_SB16_SANDBOX_NOVO_FORA_DA_LISTA` | S0 |

**O que o K não prova:** o corpo sandbox só se prova no ensaio. Os testes `sandbox_only` novos aumentam o skipped da suíte sem conexão: o baseline passa de 16 para 16 + N. Registrar o N exato no commit e no GOVERNANCA_LOG antes do próximo aceite, para a regra do 01:27 não disparar com o número errado.

## 9. PENDENTE APROVAÇÃO (do responsável; não decidi por ele)

| # | Pendência | Recomendação |
|---|---|---|
| P1 | Usar a conta MUT (DBA) **só para SELECT** em `OPS_KILL_AUDIT` dentro do pytest sandbox, no escopo MODELO da decisão 4 | aceitar, com o S7. A alternativa está na §5 |
| P2 | Aceitar como **não provável** em sandbox o observado NULL (T5b/T5c), com o T5-expr e a estrutura como prova substituta | aceitar. Residual: o caminho NULL × NULL → ENCERRADA do body instalado não é exercitado |
| P3 | T4 como roteiro do operador, rodado à mão pelo STARTUPADMIN com a senha da KILL | aceitar |
| P4 | Leitura opcional, antes do ensaio, de `SELECT value FROM nls_database_parameters WHERE parameter = 'NLS_CHARACTERSET'`, com a consulta registrada (L7). Se não for multibyte, o T6a falha de propósito e a premissa do fake K3 cai | pedir a leitura |
| P5 | Conferir no sandbox se o banco é o MODELO (por exemplo, `DB_NAME`). Exigiria chave nova no `conftest.py`, fora do escopo, e o plano voltaria para aprovação | registrar como residual. A §2 limita o dano |

Nada aqui cria grant ou objeto no banco (S2 do plano). Também não toca `oracle_dba.py`, `conftest.py`, `db/` nem `registry/`.

## 10. Residuais

- **TOCTOU entre a prova e a chamada:** existe, mas fica neutralizado pela §2.
- **Resultado desconhecido depois do `execute`:** em todo teste vira falha visível. O alvo é descartável ou inexistente.
- **Interrupção** (Ctrl+C ou fim do processo): sobra no máximo uma sessão DIAG ociosa, que o fim da conexão TCP encerra.
- **`python.envFile` do VS Code:** se carregar `ORACLE_SANDBOX` e `OPS_KILL_PKG_VERSAO` do `.env` (R-F2-2, L5), habilita estes testes como já habilita os atuais. A regra continua: pytest só pelo terminal.
- **Entradas da aplicação:** nada muda em LLM, CLI, Web ou no rerun do Streamlit; a única entrada nova é o pytest do operador.
