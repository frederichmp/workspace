# Item 6 — Identidade no PKG: proposta para aprovação

**Status: PENDENTE APROVAÇÃO. Nada aqui foi executado no banco nem implementado no Python.**

Arquivos desta pasta:

| Arquivo | Conteúdo |
|---|---|
| `ops_kill.sql` | Texto proposto do novo `db/ops_kill.sql` (instalação completa v2) |
| `ops_kill_v2_migracao_parte1.sql` | Migração, parte 1 (passos 0–2): pré-condições, backup e `ALTER TABLE`. **Não toca no pacote**; o kill v1 continua disponível |
| `ops_kill_v2_migracao_parte2.sql` | Migração, parte 2 (passos 3–4): spec e body v2 (cópia literal de `ops_kill.sql`) e conferências. É um arquivo separado para obrigar uma parada humana depois da parte 1 |
| `rollback_ops_kill_v1.sql` | Spec e body v1 (cópia literal do `db/ops_kill.sql` atual) e conferências |

Os três `.sql` executáveis começam com `WHENEVER SQLERROR EXIT FAILURE ROLLBACK`. Eles foram gerados a partir das fontes por script, e a geração confere que a spec e o body copiados são idênticos à v2 proposta e à v1 do repositório.

Quem executa: **STARTUPADMIN**, com `ALTER SESSION SET CURRENT_SCHEMA = OPS_OWNER`. O `OPS_OWNER` é conta bloqueada e não faz login; ele é só o dono dos objetos.

## 1. O que muda no banco

- `KILL_SESSION` passa de 4 para 9 parâmetros:
  - continuam `p_inst_id`, `p_sid`, `p_serial` e `p_status OUT`;
  - novos: `p_username_esperado`, `p_program_esperado`, `p_machine_esperado`, `p_logon_time_esperado` (`DATE`) e `p_ref_aprovacao` (`id_intervencao` do item 1, 32 caracteres hex).
- **Sem sobrecarga e sem DEFAULT.**
- Ordem das checagens dentro do PKG:
  1. **PARAM_INVALIDO**: ids nulos ou ≤ 0, `username` ou `logon_time` esperado nulo, textos esperados acima de 128 bytes (o tamanho das colunas da `GV$SESSION`), ou `ref` fora de `^[0-9a-f]{32}$`. Esse padrão é aplicado com `REGEXP_LIKE(..., 'c')`, sensível a maiúsculas qualquer que seja o `NLS_SORT`.
  2. **PROPRIA_SESSAO.**
  3. **Um único SELECT** na `GV$SESSION`, que lê o alvo e já calcula os campos divergentes (`DECODE`, comparação null-safe). Os textos são comparados como RAW (`UTL_RAW.CAST_TO_RAW`), então o resultado não depende de `NLS_COMP`/`NLS_SORT` da sessão que chama. Sem linha: ALVO_NAO_ENCONTRADO.
  4. **ALVO_DIVERGENTE**, se houver campo divergente.
  5. **NAO_USUARIO**, inclusive com `TYPE` nulo (null-safe; A1 de `docs/entregas/1.11/sqlv2/decisao_c1.md`).
  6. **USUARIO_PROTEGIDO.**
  - Erro em qualquer etapa de 1 a 6: **ERRO_PRE_KILL**, com auditoria (`SQLERRM` em `mensagem`) e sem `ALTER SYSTEM`; o kill exige a flag `v_pode_encerrar`.
  7. `ALTER SYSTEM KILL SESSION`.
- `OPS_KILL_AUDIT` ganha três colunas anuláveis: `alvo_logon_time`, `ref_aprovacao` e `campos_divergentes`. Os valores observados vão nas colunas `alvo_*`; os esperados divergentes vão em `mensagem`.
- Micro-janela entre o SELECT e o `ALTER SYSTEM`: aceita.
  - O comando é endereçado por `sid` + `serial#`.
  - Se a sessão não existir mais (inclusive SID reutilizado, com `serial#` novo), o banco devolve ORA-00030, com código próprio **ALVO_AUSENTE_NO_KILL** (nenhuma sessão encerrada por esta chamada; NÃO executado, risco P2).
  - O Oracle não oferece "comparar e matar" atômico.

### 1.1 `p_ref_aprovacao`: origem e uso (é só registro)

| Pergunta | Resposta |
|---|---|
| Quem gera | A aplicação. `registrar_decisao_kill` (item 1) cria `id_intervencao = uuid4().hex`, com 32 caracteres hex minúsculos, no momento em que grava a linha **INTENCAO** em `kill_approval.log`. A linha **RESULTADO** usa o mesmo valor |
| Como chega ao banco | `registrar_decisao_kill` → `executar_kill_verificado(..., id_intervencao)` → `matar_sessao_oracle(..., ref_aprovacao=id_intervencao)` → bind `:p_ref_aprovacao`. O LLM não fornece nem vê esse valor |
| Quem valida | **A aplicação**, antes de conectar: formato `^[0-9a-f]{32}$`; fora disso, PARAM_INVALIDO local. **O pacote**: NOT NULL e o mesmo formato com `'c'`; fora disso, PARAM_INVALIDO, sem kill e com linha de auditoria |
| O que o banco faz | Só grava em `OPS_KILL_AUDIT.ref_aprovacao`, para ligar a linha de auditoria do banco às linhas INTENCAO/RESULTADO do log da aplicação |
| O que o banco **não** faz | Não verifica se a aprovação existe, quem aprovou ou se ainda está no prazo. O banco não lê o log da aplicação. **Não é autorização.** A autorização continua sendo o fluxo HITL da aplicação (itens 1 e 7) mais o grant EXECUTE restrito a STARTUP_KILL |

O texto da spec em `ops_kill.sql` traz o mesmo esclarecimento no comentário de `kill_session`.

## 2. Por que a versão antiga do banco REJEITA os parâmetros novos (e não os ignora)

A afirmação "falha de forma segura em qualquer ordem" só vale se as quatro condições abaixo forem verdadeiras ao mesmo tempo. Cada uma tem um lugar no código e um teste.

**(a) O Python chama por associação NOMEADA, num único bloco anônimo.** Hoje ([oracle_dba.py:728-746](../../../../src/tools/oracle_dba.py#L728-L746)):
```python
cursor.execute(
    """
    BEGIN
        OPS_OWNER.PKG_OPS_KILL.KILL_SESSION(
            p_inst_id => :p_inst_id,
            p_sid     => :p_sid,
            p_serial  => :p_serial,
            p_status  => :p_status
        );
    END;
    """, ...)
```
Proposta v2 (único ponto de chamada; os 9 formais por nome):
```python
"""
BEGIN
    OPS_OWNER.PKG_OPS_KILL.KILL_SESSION(
        p_inst_id             => :p_inst_id,
        p_sid                 => :p_sid,
        p_serial              => :p_serial,
        p_username_esperado   => :p_username_esperado,
        p_program_esperado    => :p_program_esperado,
        p_machine_esperado    => :p_machine_esperado,
        p_logon_time_esperado => :p_logon_time_esperado,
        p_ref_aprovacao       => :p_ref_aprovacao,
        p_status              => :p_status
    );
END;
"""
```

**(b) O banco v1 não tem esses formais.** O bloco anônimo é compilado no servidor durante o `cursor.execute`. Na compilação, o PL/SQL resolve cada `nome =>` contra a spec do pacote.
- Contra a spec v1 ([db/ops_kill.sql:26-31](../../../../db/ops_kill.sql#L26-L31)), `p_username_esperado` não existe. O resultado é `ORA-06550 ... PLS-00306: wrong number or types of arguments in call to 'KILL_SESSION'`.
- PL/SQL não tem argumentos variáveis e não descarta parâmetro desconhecido. O erro é de compilação, então **nada do bloco executa**: não há kill nem linha em `OPS_KILL_AUDIT`.
- O inverso também falha: o Python v1, com 4 argumentos, contra a spec v2 deixa sem valor formais obrigatórios. Também dá PLS-00306.

**(c) A spec v2 não tem DEFAULT nem sobrecarga.** Ver `ops_kill.sql`, `CREATE OR REPLACE PACKAGE pkg_ops_kill`.
- Se algum parâmetro novo tivesse DEFAULT, a chamada v1 **compilaria**, e a proteção passaria a depender só das checagens do body. Com este body, `username` nulo ainda daria PARAM_INVALIDO, mas um DEFAULT em `program`/`machine` desativaria a comparação desses campos sem nenhum erro. É exatamente o caminho silencioso que a decisão de identidade obrigatória quer evitar.
- A migração confere isso em `DBA_ARGUMENTS`: 9 linhas, `OVERLOAD` nulo, nenhum `DEFAULTED = 'Y'`.

**(d) Erro de banco nunca vira "executado" nem tem fallback** (sem números de linha, L9).
- Exceção **antes** do `execute` da conta KILL: `ERRO_ORACLE` com `resultado_desconhecido False`.
- A partir do `execute`: `ERRO_ORACLE` com `resultado_desconhecido` **True** (não se sabe se o PKG chegou ao kill).
- `executado` só para `RESULTADOS_KILL_EXECUTADO` com `resultado_desconhecido False` (`registrar_decisao_kill`).
- Não existe, e a proposta não cria, nenhum `except` que tente a assinatura antiga.

**(e) Conexão por chamada.** `matar_sessao_oracle` abre a conexão a cada chamada ([oracle_dba.py:721](../../../../src/tools/oracle_dba.py#L721)) e a fecha no `finally` ([:792-800](../../../../src/tools/oracle_dba.py#L792-L800)).
- Por isso nenhum estado de pacote passa de uma chamada para outra, e o bloco é sempre compilado contra a spec vigente.
- Python v1 × spec v2 dá sempre PLS-00306; ORA-04068 não se aplica ao Python atual.
- Se um dia houver pool ou conexão persistente, a primeira chamada depois da recompilação poderá receber ORA-04068. Seria seguro (vira ERRO_ORACLE, sem nova tentativa), mas o pedido do operador falharia e teria de ser repetido.

**Limite desta evidência:** (b) é a semântica de compilação do PL/SQL, mas **não foi executada contra um banco** nesta tarefa. Ela só fica provada pelos testes sandbox da seção 5, que rodam apenas com `ORACLE_SANDBOX=1` numa sessão autorizada.

## 3. Ordem de implantação (primeiro o banco, depois o Python)

### 3.1 Por que não dá para compilar o body v2 mantendo a spec v1

A ordem "compilar o body v2 com a spec v1 mantida e trocar a spec depois" **não funciona no Oracle**:

1. **O body tem de implementar o que a spec declara.**
   - A spec v1 declara `kill_session(p_inst_id, p_sid, p_serial, p_status)`.
   - O body v2 só implementa a versão de 9 parâmetros. Para o compilador, ela seria uma sobrecarga privada.
   - A compilação falha com `PLS-00323: subprogram or cursor 'KILL_SESSION' is declared in a package specification and must be defined in the package body`.
   - O body fica **INVALID**. A partir daí, toda chamada (inclusive a do Python v1) recebe `ORA-04063: package body has errors`.
   - Ou seja: a indisponibilidade começaria **antes**, já na compilação do body, e não depois.
2. **O `CREATE OR REPLACE` da spec invalida o body de qualquer forma.**
   - Mesmo que o body v2 tivesse compilado, a troca posterior da spec o deixaria INVALID, e ele teria de ser recompilado.
   - O Oracle exige que a spec venha primeiro e o body depois.
3. **Manter as duas versões ao mesmo tempo** (o body implementa a de 4 e a de 9 parâmetros, e a spec v1 declara só a de 4) não ajuda:
   - a de 9 parâmetros seria privada, e o Python não conseguiria chamá-la;
   - para torná-la pública, a spec teria de declarar as duas. Isso é a sobrecarga que a decisão de identidade obrigatória exclui, porque deixa vivo o caminho de kill sem identidade.

Portanto a ordem possível é **spec v2 e logo em seguida body v2, no mesmo script** (`ops_kill_v2_migracao_parte2.sql`), e só depois o Python v2. A janela de indisponibilidade é inevitável **sem sobrecarga**; o que se controla é a duração dela.

### 3.2 Sequência com a janela explícita

| Passo | Ação | Kill disponível? |
|---|---|---|
| P | **Pré-requisito, antes de marcar a janela:** ensaio de banco em sandbox (seção 4.1) concluído, com `DBA_ERRORS` vazio para a v2 **e** para a v1 restaurada, e saídas registradas. Sem isso, a janela não é marcada | sim (v1) |
| 0 | **Parte 1.** Pré-condições: dependências, grants, `EXECUTE ANY PROCEDURE`, jobs (scheduler, programas, `DBA_JOBS`), `GV$SQL` (só indício), privilégios do OPS_OWNER, `UTL_RAW`. **Responsável confirma que não há outros chamadores.** | sim (v1) |
| 1 | **Parte 1.** Backup via `DBMS_METADATA` (spec, body, tabela, grants). Comparar com `rollback_ops_kill_v1.sql` por lexemas: `python -I tools/comparar_sql_tokens.py --blocos-pkg --metadata <spool do PASSO 1> docs/entregas/1.11/item6/rollback_ops_kill_v1.sql`, esperado IGUAIS (código 0). DIFERENTES ou ERRO: **parar** (S2, plano `1.11-sqlv2-revisao-parte-c`) | sim (v1) |
| 2 | **Parte 1.** `ALTER TABLE ... ADD` (aditivo); conferir que o body continua VALID | sim (v1) |
| — | **Parada humana:** avaliar as saídas da parte 1. Sem isso, não executar a parte 2 | sim (v1) |
| 3 | **Antes da janela:** a aplicação já roda a `main` integrada (Python v2) com o gate **desligado** (`OPS_KILL_PKG_VERSAO` ausente). Conferir que nenhuma subida mostra o aviso "HABILITADO". Durante a janela o kill dá `KILL_DESABILITADO`, sem chamar o PKG | **não** (gate desligado) |
| **▶ INÍCIO DA JANELA** | **Parte 2:** o script grava `SELECT SYSTIMESTAMP AS inicio_janela` imediatamente antes do `CREATE OR REPLACE` da spec v2 | **não** |
| 4 | **Parte 2.** Spec v2 e, em seguida, body v2 | **não** |
| 5 | **Parte 2.** Conferências: `DBA_ERRORS` vazio; spec e body VALID; `DBA_ARGUMENTS` com 9 linhas, sem sobrecarga e sem DEFAULT; grant presente; `DBA_SOURCE` com 1 linha de `ERRO_PRE_KILL`, 1 de `ALVO_AUSENTE_NO_KILL` e 4 com `v_pode_encerrar` (o body instalado é o aprovado). Falhou alguma? Rollback (seção 4), e o gate continua desligado | **não** |
| 6 | Só a sessão do operador sobe com `OPS_KILL_PKG_VERSAO=2` no shell e mostra o aviso "HABILITADO". É reinício, não implantação | **não** (até o passo 7) |
| 7 | Primeiro teste sandbox v2 com identidade correta → ENCERRADA (seção 5) | **sim (v2)** |
| **■ FIM DA JANELA** | Hora do teste do passo 7 com ENCERRADA. Registrar `inicio_janela` e fim no GOVERNANCA_LOG | sim (v2) |
| 8 | Demais testes sandbox v2 (divergência, null-safe, protegido etc.) | sim (v2) |

- **Início da janela:** o `SYSTIMESTAMP` gravado pela parte 2 imediatamente antes da troca da spec.
- **Fim da janela:** o primeiro kill sandbox v2 com ENCERRADA (passo 7).
- **Duração esperada:** a parte 2 leva segundos; o passo 6 é só reiniciar a sessão do operador com o gate ligado.
- **Durante toda a janela,** o gate está desligado: o kill dá `KILL_DESABILITADO` sem chamar o PKG. Nenhuma sessão é encerrada.
- **Quando fazer:** marcar a janela para quando nenhuma intervenção for necessária.

**Alternativa sem janela (não recomendada):**
- Criar um pacote novo, `PKG_OPS_KILL_V2`, ao lado do atual, conceder EXECUTE, implantar o Python v2 e depois revogar e remover o v1.
- Elimina a indisponibilidade, mas mantém um caminho de kill **sem identidade** (o v1) acessível até ser removido. Exige decisão explícita do responsável.

**Gate ligado com o PKG v1 (erro de operação)** (Python v2 com `OPS_KILL_PKG_VERSAO=2` antes da parte 2), cada APROVADO:
- grava INTENCAO, reconsulta, confere o hash e chama o PKG, que recebe PLS-00306;
- grava RESULTADO com `resultado_banco = ERRO_ORACLE` e `resultado_desconhecido True`;
- o e-mail e a tela dizem "resultado desconhecido: conferir a sessão".

Nenhuma sessão é encerrada e nada vai a `OPS_KILL_AUDIT`, porque o PKG não chega a rodar. Testes sem conexão: `test_pls00306_no_execute_e_resultado_desconhecido` e T6 (`tests/test_item1_intencao.py`). Com o gate desligado, o PKG nem é chamado.

## 4. Rollback

1. **Desligar o gate:** parar a CLI e a Web e subir sem `OPS_KILL_PKG_VERSAO` (sem o aviso "HABILITADO").
2. Executar `rollback_ops_kill_v1.sql`. As colunas novas ficam, porque o body v1 usa INSERT com lista de colunas. Conferir VALID e o grant.
3. **Sem `git revert`:** o Python v2 com o gate desligado não chama o PKG, e o kill fica indisponível até nova decisão.

A ordem 1 e 2 evita PLS-00306, que daria resultado desconhecido.

**Atualização de 2026-12-01 (O3 do C7 do plano `1.11-v2-db-e-janela`): o rollback FOI ensaiado no banco, no ensaio 4.1, passo 5.** Ele saiu limpo (`docs/entregas/1.11/sqlv2/ensaio/p5_rollback.txt` e `conferencia.md`): VALID, 4 argumentos, grant mantido, e o kill v1 voltou a passar no passo 6. O bloco S1 do rollback também rodou no MODELO (`pos_ensaio/k3b_modelo_rollback.txt`). O parágrafo abaixo registra a situação anterior ao ensaio.

**Antes do ensaio 4.1: o rollback foi ensaiado SÓ COMO ARQUIVO. Ele NÃO foi ensaiado no banco.** Até aqui, nada prova que a spec e o body v1 restaurados compilam, que o grant se mantém ou que o kill v1 volta a funcionar. **O ensaio no banco (seção 4.1) é pré-requisito da janela de implantação** (passo P da seção 3.2).

O que o ensaio como arquivo prova (`docs/entregas/1.11/verif_item9_ensaio_rollback.md`, parte B):
- Num clone descartável, aplicou-se a v2 em `db/ops_kill.sql` e depois restauraram-se a spec e o body a partir de `rollback_ops_kill_v1.sql`. O texto ficou **idêntico** ao da v1 do repositório (sha `4823ecca4cfd8b21`), com as colunas v2 mantidas.
- `tests/test_oracle_kill.py` no clone deu 33 passed e 6 skipped. Esses testes exercitam o Python. O único que lê o arquivo SQL é `test_lista_protegida_alinhada_ao_pacote` (`c_protegidos`), e ele **não compila nada**.
- Os testes sandbox de kill **não foram executados**, porque exigem Oracle.

### 4.1 Ensaio de banco em sandbox (pré-requisito da janela)

Executado só em **sandbox autorizado**: banco de teste, com `ORACLE_SANDBOX=1` definida apenas na sessão de execução autorizada. Quem executa é o STARTUPADMIN. Todas as saídas vão para `docs/entregas/<tarefa>/` e para o GOVERNANCA_LOG.

1. **Estado inicial:** v1 instalada, Python v1. Rodar os `test_sandbox_kill_*` atuais e registrar que passam (linha de base).
2. **Parte 1** no sandbox (pré-condições, backup, `ALTER TABLE`).
3. **Parte 2** no sandbox. Conferências da v2: `DBA_ERRORS` **vazio**; spec e body VALID; `DBA_ARGUMENTS` com 9 linhas, sem sobrecarga e sem DEFAULT; grant presente; `DBA_SOURCE` com 1 linha de `ERRO_PRE_KILL`, 1 de `ALVO_AUSENTE_NO_KILL` e 4 com `v_pode_encerrar`.
4. **Testes sandbox de transição:** antes da parte 2, com o PKG v1, o Python v2 dá PLS-00306 (T1); depois dela, o bloco v1 contra o PKG v2 dá PLS-00306, com o alvo vivo e sem auditoria (T2), e os demais testes sandbox v2 da seção 5 passam. A ordem e as contagens estão em `docs/entregas/1.11/sqlv2/roteiro_ensaio_4_1.md` (passos 2b, 4 e 5b).
5. **Rollback:** `rollback_ops_kill_v1.sql` no sandbox. Conferências que **provam que a v1 restaurada compila**:
   - `DBA_ERRORS` **vazio** para `OPS_OWNER.PKG_OPS_KILL`;
   - spec e body **VALID** em `DBA_OBJECTS`;
   - `DBA_ARGUMENTS` com **4** linhas (`P_INST_ID`, `P_SID`, `P_SERIAL`, `P_STATUS`), sem sobrecarga;
   - grant EXECUTE para STARTUP_KILL presente.
6. **Depois do rollback**, com o Python v1: os `test_sandbox_kill_*` atuais passam de novo, como na linha de base do passo 1. As colunas v2 continuam na tabela e não atrapalham.
7. **Registro:** saídas brutas de cada passo e veredito. Só com os passos 3 e 5 limpos a janela de produção pode ser marcada.

O clone de arquivo **não substitui** nenhum desses passos. A checagem de `DBA_ERRORS` só tem valor no banco.

## 5. Testes que provam cada parte

**Sem conexão** (suíte padrão; provam o lado Python):
- `test_kill_chamada_nomeada_nove_formais`: o fake da conta KILL captura o SQL e exige as 9 associações `nome => :nome`, sem argumento posicional, e binds iguais à reconsulta.
- `test_kill_ponto_unico_de_chamada` — **teste de Python com fake**:
  - O fake da conta KILL (`_CursorFake.execute`) registra cada `execute`.
  - O teste conduz o fluxo completo (`conduzir_kill_hitl` com APROVADO) em três cenários: o PKG devolve ENCERRADA; o PKG devolve ALVO_DIVERGENTE; o `execute` levanta erro.
  - Em cada cenário exige **exatamente 1** `execute` na conta KILL e **exatamente 1** conexão KILL. Esse único `execute` tem o SQL `OPS_OWNER.PKG_OPS_KILL.KILL_SESSION` com os 9 binds nomeados.
  - Prova pelo comportamento, não por busca no código-fonte, que não existe segunda chamada nem chamada alternativa de 4 parâmetros em nenhum dos caminhos.
- `test_pls00306_no_execute_e_resultado_desconhecido` e T6 (`tests/test_item1_intencao.py`) — **testes de Python com fake; não provam nada sobre o banco**:
  - o fake da conta KILL levanta `oracledb.DatabaseError("ORA-06550 ... PLS-00306 ...")` no `execute`;
  - provam só o lado Python: 1 `execute` e nenhuma nova tentativa; `resultado_banco = ERRO_ORACLE`, `resultado_desconhecido True` e `executado False`; o e-mail diz "resultado desconhecido", nunca "Aprovada"; o RESULTADO é gravado;
  - que o banco v1 **de fato** devolve PLS-00306 para a chamada v2 só fica provado pelo teste sandbox "Python v2 × PKG v1" (abaixo e seção 4.1).
- `test_identidade_obrigatoria_param_invalido`: identidade vazia ou incompleta, ou `ref` inválida, dá PARAM_INVALIDO antes de qualquer `getenv` ou `connect`.

**Sandbox** (`ORACLE_SANDBOX=1`, só em sessão autorizada; provam o lado banco). Testes em `tests/test_oracle_kill.py`, plano `1.11-sandbox-transicao`. Cada teste que chama o PKG prova antes a versão instalada por `ALL_ARGUMENTS`: se for a outra versão, pula; se for desconhecida, falha. O alvo é escolhido para que nenhuma versão o encerre, salvo no teste em que encerrar é o esperado:
- **Python v2 × PKG v1** (`test_sandbox_kill_t1_python_v2_contra_pkg_v1`): ERRO_ORACLE com `ORA-06550` (PLS-00306 no log local); resultado desconhecido; sessão alvo viva; auditoria do alvo inalterada.
- **Bloco v1 literal (4 argumentos) × PKG v2** (`test_sandbox_kill_t2_bloco_v1_contra_pkg_v2`): PLS-00306, contra alvo inexistente; sem linha de auditoria.
- **v2 com identidade correta** (`test_sandbox_kill_sessao_valida_encerrada`): ENCERRADA.
- **v2 com `program` ou `logon_time` errado** (`test_sandbox_kill_t3_divergencia_de_identidade`): ALVO_DIVERGENTE, com 1 linha em `OPS_KILL_AUDIT` (`campos_divergentes` exatamente o campo) e sessão viva.
- **v2 com `program` diferente só em maiúsculas e a sessão chamadora em comparação linguística:** ALVO_DIVERGENTE. Prova que a comparação é binária. **Roteiro do operador** `docs/entregas/1.11/sqlv2/roteiro_t4_nls.sql` (fora do pytest: o Python não emite SQL de sessão).
- **Comparação null-safe:** esperado NULL contra observado não nulo → ALVO_DIVERGENTE (`test_sandbox_kill_t5a_esperado_nulo_contra_observado`); a expressão do PKG no banco real (`test_sandbox_t5_expressao_null_safe_no_banco`). **Observado NULL não é provável** com o driver thin (decisão P2 do responsável); residual: o caminho NULL × NULL → ENCERRADA do body instalado não é exercitado.
- **Esperado com mais de 128 bytes ou `ref` em hexadecimal maiúsculo:** PARAM_INVALIDO do PKG, com linha de auditoria, pela chamada direta (`test_sandbox_kill_t6a_mais_de_128_bytes_no_pkg`, `test_sandbox_kill_t6c_ref_maiuscula_no_pkg`); a fronteira de 128 bytes passa (`test_sandbox_kill_t6b_128_bytes_no_pkg`). No MODELO (WE8MSWIN1252) a recusa por tamanho é inalcançável pelo caminho de produção (decisão P7); `test_sandbox_kill_t6d_128_caracteres_pelo_caminho_de_producao` prova que 128 caracteres medem 128 bytes.
- **Usuário protegido com a conexão alvo aberta** (`test_sandbox_kill_propria_sessao_ou_usuario_protegido`): USUARIO_PROTEGIDO (corrige o achado 6.5).
- **ERRO_PRE_KILL e ALVO_AUSENTE_NO_KILL não têm teste sandbox** (não são provocáveis de forma determinística). Prova: testes estáticos do C1 do SQL v2 (`test_c1_pkg_estrutura_do_kill_session`, `test_c1_parte2_e_copia_literal`) e a conferência `DBA_SOURCE` da parte 2.

## 6. Decisões do responsável neste item

**Aprovadas pelo responsável (2026-11-17):**

| # | Decisão | Status |
|---|---|---|
| 2 | `p_ref_aprovacao` obrigatório | **aprovado** |
| 3 | `program` e `machine` podem ser NULL (comparação null-safe); `username` e `logon_time`, não | **aprovado** |
| 5 | Variável `OPS_KILL_PKG_VERSAO=1\|2`, definida pelo operador; testes sandbox de transição com skip quando a versão não bate | **aprovado** |
| 6 | Janela de implantação da seção 3.2: início no `inicio_janela` da parte 2, antes da spec v2; fim no primeiro kill sandbox v2 com ENCERRADA. A alternativa sem janela foi **rejeitada** | **aprovado** |

**Pendentes:**

| # | Pendência | Depende de |
|---|---|---|
| 1 | Aprovar o texto do SQL v2, da migração e do rollback | Ensaio de banco em sandbox (seção 4.1), que é pré-requisito: **feito**, limpo em 2026-12-01 (`docs/entregas/1.11/sqlv2/ensaio/conferencia.md`). Os textos foram revisados antes da aprovação pelo plano `1.11-sqlv2-revisao-parte-c` (A4/D8, S1, S2, R1, R2). Os sha256 estão no §7 desse plano. **APROVADA pelo responsável em 2026-12-01 pelos sha256** (`ops_kill.sql` 886e0253…, parte 1 9ee0c171…, parte 2 1f6a1679…, rollback 0cc6b9ff…; registro `3b1f8b3`). O v2 foi para `db/ops_kill.sql` como cópia byte a byte (`a9e9667`, plano `1.11-v2-db-e-janela`) |
| I1 | **Backlog** (pedido do coordenador em 2026-12-01; plano `1.11-v2-db-e-janela`, P1-a e P2-a). Pontos do script de instalação completa `db/ops_kill.sql`, que é igual ao `item6/ops_kill.sql`:<br>(a) falta `WHENEVER SQLERROR EXIT FAILURE ROLLBACK` no início;<br>(b) falta o bloco S1 depois do `SHOW ERRORS`, com 9 argumentos, igual ao da parte 2;<br>(c) o cabeçalho ainda diz "PROPOSTA ... PENDENTE APROVACAO. NAO EXECUTAR" e "Substituiria db/ops_kill.sql";<br>(d) no `rollback_ops_kill_v1.sql`, a frase "copia literal de db/ops_kill.sql (v1, commit atual)" ficou desatualizada. **A referência do v1 é o `db/ops_kill.sql` do commit `7883693`** (sha256 93a989f18f7c880569c563ac86bd769044b411f959d4969188b27ace08c42836), igual em lexemas aos blocos do rollback.<br>(e) O mesmo cabeçalho "PROPOSTA ... NAO EXECUTAR" está nas partes 1 e 2 aprovadas (achado do J3). Até a correção, o `roteiro_janela.md` avisa o operador e manda conferir o sha256 antes do `@`.<br>Os cinco pontos mudam texto aprovado: pedem nova aprovação pelos sha256 e um ensaio do script de instalação. O script cria a tabela, então ensaiar no MODELO já instalado dá erro de objeto existente; o ensaio precisa de esquema de teste vazio ou só da prova estática mais o bloco S1 isolado (como na P6). Tarefa própria: código do §2 (só Opus), commit "PENDENTE APROVAÇÃO" | Decisão do responsável; não bloqueia a janela, que usa a parte 2 e o rollback |
| 4 | Quem pode chamar o pacote (redação do responsável, 2026-11-17). **EXECUTE explícito**: só `STARTUP_KILL`. **EXECUTE efetivo**: também as contas administrativas `STARTUPADMIN`, `SYS` e `SYSTEM`, por herança de `DBA`/`DV_REALM_OWNER`/`EXP_FULL_DATABASE`/`IMP_FULL_DATABASE`, mais `OUTLN` e `WMSYS`, por concessão direta (EXPIRED & LOCKED). A conta MUT do executor (`startupadmin`) é DBA, e isso dá EXECUTE efetivo a conta de aplicação. **Decisão 4: ACEITA COM RISCO, pelo responsável, em 2026-11-17.** Escopo: exclusivamente MODELO, para validações e simulações. Texto literal da aceitação na seção 7.6 | **Aceita com risco** (7.6). Leituras de chamadores 0.1, 0.3 e 0.4 feitas (7.5) |
| 7.1 | Contas READ/MUT do executor: nomes **informados** em 2026-11-17 (seção 7.6). **Pendentes:** verificar os privilégios de `STARTUP_READ` (teste de privilégio em sandbox); decidir o mínimo privilégio do executor, porque a conta MUT é a conta DBA (achado da 7.6) | Teste em sandbox; decisão do responsável |
| 7.2 | Database Vault: **encerrada** (DV inativo). Residual **encerrado**: `DV_REALM_OWNER` só chega a contas administrativas (7.3) | — |
| 7.3 | Leituras 1 e 2: **ENCERRADA** em 2026-11-17 (seção 7.3). Não altera a janela nem a decisão 1 | — |
| S4 | **Backlog**, ligado à 7.1 (PENDENTE APROVAÇÃO 2, mínimo privilégio do executor). Lista de usuários protegidos tirada de `DBA_USERS.ORACLE_MAINTAINED = 'Y'`, no lugar da constante `c_protegidos`. Hoje a constante cobre `SYS`, `SYSTEM`, `DBSNMP`, `SYSMAN`, `OUTLN`, `STARTUPADMIN` e `OPS_OWNER`, e uma conta mantida pelo Oracle fora dela não é protegida pelo PKG. Será tarefa própria: código do §2 (só Opus), commit "PENDENTE APROVAÇÃO" e mudança do texto do PKG (nova aprovação e novo ensaio). O teste `tests/test_oracle_kill.py:395` amarra `USUARIOS_PROTEGIDOS` do Python a `c_protegidos` e muda junto. Origem: plano `1.11-sqlv2-revisao-parte-c`, item 6 do pedido do coordenador (2026-12-01) | Decisão do responsável junto com a 7.1 |
| R-S3 | **Residual** (P5 do plano `1.11-sqlv2-revisao-parte-c`, 2026-12-01). Depois de um "resultado desconhecido" (`p_status` fora das listas ou exceção a partir da chamada), o Python não reconsulta o alvo pela conta DIAG automaticamente; a mensagem manda conferir `GV$SESSION` e `OPS_KILL_AUDIT` à mão (`src/tools/oracle_dba.py:1207-1213`, `:1229-1274`, `:1815-1816`). O rótulo "resultado desconhecido: conferir sessão" vale como o INDETERMINADO, e nunca vira "não encerrada". **Conferência manual pronta** (plano `1.11-janela-lacunas`, L2): `docs/entregas/1.11/sqlv2/conferencia_r_s3/`. O `gera_defs_r_s3.ps1` lê a `ref` e o trio do `kill_approval.log`, e o `conferencia_r_s3.sql` (só leitura) cruza `OPS_KILL_AUDIT` com `GV$SESSION` e dá a conclusão. Procedimento em `roteiro_janela.md`, seção "Resultado desconhecido (R-S3)" | Nova decisão do responsável, se quiser a reconsulta automática (tarefa própria, código do §2) |
| B1 | **Backlog** (plano `1.11-janela-ajustes`, J4). Saída de pytest com **nome único por rodada** nos roteiros do ensaio e da janela, por exemplo com a hora no nome. Hoje uma rodada repetida sobrescreve o arquivo: em 2026-12-01, a 1ª execução do passo 6 (12:40) foi sobrescrita pela 2ª (12:47) em `ensaio/p6_v1_restaurada.txt`, e a atribuição dependeu da auditoria, do histórico do terminal e da declaração do responsável. Muda só roteiros (`roteiro_janela.md` passos 7 e 8, `roteiro_ensaio_4_1.md`) e testes estáticos; não muda SQL aprovado | Decisão do responsável; pode entrar antes da janela |
| B2 | **Backlog** (plano `1.11-janela-ajustes`, J4). **Colunas de chamador na `OPS_KILL_AUDIT`:** OSUSER, MACHINE, PROGRAM e MODULE da **sessão chamadora** (`SYS_CONTEXT('USERENV', ...)`). Hoje só há `solicitante`, a conta (`db/ops_kill.sql:24-40`); `alvo_program` e `alvo_machine` são do alvo. Sem essas colunas, uma tentativa não se atribui a uma estação ou programa sem fonte externa, como foi o caso das 12:40. **Muda a tabela e o PKG** (`registra` e a chamada): exige nova aprovação do texto pelos sha256, nova parte de migração (colunas aditivas e anuláveis) e ensaio. Ligado ao I1 (script de instalação completa) | Decisão do responsável; tarefa própria, código do §2 (só Opus), commit "PENDENTE APROVAÇÃO" |
| B3 | **Opção** (P1 do plano `1.11-janela-ajustes`, não implementada; segue a recomendação (a)). **t0 gerado no início da janela:** um `t0_janela.sql` só leitura, rodado logo antes do ▶, grava `t0.sql` com `DEFINE t0 = <SYSTIMESTAMP>`; a `conferencia_janela.sql` usaria `t0` quando existir e a âncora `LAST_DDL_TIME` quando não. Ganho: a lista fica imune a DDL no pacote. Custo: mais um arquivo de rodada (mesmo residual já aceito) e mais um passo antes do ▶. Hoje o risco é coberto pela proibição de DDL durante a janela e pela âncora exibida (`roteiro_janela.md`, "Critérios de rollback"; `conferencia_janela.sql`) | **Implementada** no G6 do plano `1.11-janela-gemini` (P1: t0 quando existe, âncora quando não, com a origem exibida; roteiro, passo ▶) |
| B4 | **Backlog** (J-10 da revisão adversarial do Gemini; plano `1.11-janela-gemini`, G10). Fragilidades da `conferencia_janela.sql` e do relógio da janela que ficaram depois do G6:<br>(a) a âncora `MAX(o.last_ddl_time)` não filtra `object_type IN ('PACKAGE', 'PACKAGE BODY')` e não trata o `NULL` se o pacote sumir (o `NVL` cai num `NULL` e a lista sai vazia). Com o t0 (B3) a âncora só vale sem `t0.sql`, e uma recompilação automática durante a janela ainda a desloca para depois de tentativas anteriores;<br>(b) `ORDER BY a.dt_evento` sem `a.id`: eventos no mesmo instante não têm ordem garantida (o G6 já exibe `dt_evento` com FF6);<br>(c) os 30 minutos da janela comparam o `inicio_janela` (`SYSTIMESTAMP` do banco) com a hora da estação no passo 7, sem normalização de relógio nem de fuso.<br>A 1ª consulta (`DBA_OBJECTS`, M_J10) já tem teste exato desde o G6. Muda só a conferência, o roteiro e testes estáticos; não muda SQL aprovado | Decisão do responsável; pode entrar antes da janela |
| B5 | **Backlog** (J-01 da revisão adversarial do Gemini; plano `1.11-janela-gemini`, G4 e G10). **Gate técnico no código:** hoje a ordem "passo 7 conferido antes de a CLI e a Web subirem com `OPS_KILL_PKG_VERSAO=2`" é só procedural (roteiro, passos 6 a 9). Um bloqueio no código, por exemplo a CLI e a Web recusarem o kill v2 sem um registro local da conferência ENCERRADA do passo 7, fecharia o caminho de subir antes da hora | Decisão do responsável; tarefa própria, código do §2 (só Opus) |
| B6 | **Backlog** (DJ1 da janela de 2026-12-06; plano `1.11-residuais-9b`, passo 4). A checagem 0.4 da `pre_checagem.sql` (`docs/entregas/1.11/sqlv2/janela/pre/`), que procura `PKG_OPS_KILL` no `GV$SQL` fora de STARTUP_KILL e STARTUPADMIN, casa com as próprias consultas da pré-checagem quando roda como STARTUP_DIAG: na janela, deu `1 STARTUP_DIAG`, e os 15 cursores eram as consultas da própria pré-checagem, de 10:44 (`docs/entregas/1.11/residuais_9b/janela/j1_pre/j1_04_investigacao.txt`). Pela regra "resultado inesperado: PARAR", esse falso positivo pára a janela. O re-ensaio de 2026-12-04, com o mesmo script e a mesma conta, deu "no rows"; a diferença não foi explicada. Correção sugerida, só na `pre_checagem.sql` (na parte 1, a 0.4 roda como STARTUPADMIN, que o filtro já exclui): marcar as consultas do passo 0 com um comentário próprio e excluí-lo na 0.4 (`sql_text NOT LIKE '%<marcador>%'`), sem excluir a conta STARTUP_DIAG, que nunca deve chamar o pacote | **Feito** no plano `1.11-pendentes-9b`, passo 4, com a emenda E1 (commit "fix(janela): checagem 0.4 da pre_checagem sem casar com o proprio texto (B6)"). O marcador sugerido não servia, porque o SQL recursivo do Oracle (`DS_SVC`, `KU$`) não copia comentários. A 0.4 agora procura a chamada `PKG_OPS_KILL.KILL_SESSION`, sem brancos, com o padrão montado por concatenação e `ESCAPE`, e mantém o mesmo filtro de contas. Prova no MODELO: duas execuções seguidas com "no rows" e o controle do padrão com 7 de 7 (`docs/entregas/1.11/pendentes_9b/b6/`). **Revisto** no plano `1.11-pos-revisao-9b`, P4 (A2, com a emenda E1; commit "fix(janela): 0.4 da pre_checagem com aspas e sql_fulltext (A2)"). A 0.4 passou a ler o `sql_fulltext`, porque o `sql_text` só guarda 1000 caracteres, e a tirar também a aspa dupla. A limpeza é por `REPLACE` encadeado, porque o `TRANSLATE` dá ORA-22835 em CLOB acima de 4000 caracteres. Prova: controle 9 de 9 e duas execuções com "no rows" em 0,53 s (`docs/entregas/1.11/pos_revisao_9b/p4/`) |
| R5-02 | **Risco aceito** (revisão do Gemini no plano `1.11-residuais-9b`, parte técnica do R5-02; decisão no plano `1.11-pendentes-9b`). A Web aceita encerrar qualquer `USER` fora dos usuários protegidos; não há trava técnica que restrinja o kill de prova à conta STARTUP_DIAG, como o `ORA-20005` do `B_chama.sql`. **Sem trava nova no código:** o produto precisa encerrar sessões de aplicação, e uma trava só para STARTUP_DIAG quebraria o uso real. **Mitigação:** no 9b e em qualquer kill de prova, a conferência humana dos 7 campos e da instância do cartão HITL contra o `defs.sql`, antes do ✅ (`roteiro_janela.md`, linha 9b, travada por `test_r5_alvo_dedicado_conferido_antes_do_aprovar`). Uma trava ligada só num modo de prova seria código do §2, em tarefa própria | Decisão do responsável em 2026-12-06 ("Todos aprovado", pela regra de aceitar a recomendação) |
| B7 | **Feito no plano `1.11-b7`** (2026-12-09): token por processo gerado pelo lançador `tools/preparar_entrada_web.ps1` e entrada pelo arquivo `%LOCALAPPDATA%\AgentDBA\run\web_entrada.url`; checagem do `k` e da Origin exata a cada rerun, antes da carga do `.env` e do primeiro widget (o (c) entrou no P2', emenda E1); roteiro e `docs/OPERACAO.md` §4 (P4). Risco residual aceito: A7 (URL com o token no histórico do navegador); demais residuais no plano, §9.5. Histórico: **Backlog** (residual R1 do C3, plano `1.11-residuais-9b`, `residuais_9b/p1/conferencia_p1.md` §5; decisão no plano `1.11-pendentes-9b`). Uma página servida pela própria estação numa origem local (`localhost`, `127.0.0.1` ou `0.0.0.0` em qualquer porta, ou o IP da estação) abre o WebSocket com Host `127.0.0.1:8501`, passa pelo `allowedHosts` e age como o operador na Web, inclusive no painel HITL. O Streamlit 1.67 não oferece configuração que feche isso. **Saída:** segredo por sessão no app ou proxy na frente da Web, decidido antes de uso fora do MODELO. **Até lá, risco aceito:** a estação do operador não serve páginas de terceiros em loopback. Os residuais R2 (rebinding pelo HTTP sem WebSocket), R3 (`config.toml` na pasta de início) e R4 (consulta à AWS com Origin estranha) também foram **aceitos**, como recomendado na conferência **Análise** (plano `1.11-aj13-b7`, P3): `docs/entregas/1.11/aj13_b7/b7_analise.md`. Recomendação da sessão, revisada pelo coordenador (C002): segredo por sessão no app, na variante com o token em arquivo dedicado e `st.query_params.clear()` depois de validar, condicionada a o servidor não gravar a URL com a query string; a Origin exata no app como segunda camada, se a prova passar; o proxy sozinho não fecha o R1. **Decisão do responsável pendente**. | Decisão do responsável em 2026-12-06 ("Todos aprovado"); tarefa própria, código do §2 (só Opus) |
| B8 | **Backlog** (coordenador, C001, BKL1; registrado no plano `1.11-aj13-b7`, P3; prioridade baixa, só MODELO). Depois de conectar no fluxo do DJ4, conferir `v$database.name` e o `dbid` contra o valor do MODELO gravado antes; se divergir, encerrar sem abrir o alvo. Fecha o residual R1 do C7 do P2 do `1.11-pos-revisao-9b`, aceito como risco: a conferência do service compara o alias, não o banco a que ele resolve | Registro pedido pelo coordenador (C001, ACAO1); decisão do responsável pendente |
| B9 | **Backlog** (coordenador, C001, BKL2; registrado no plano `1.11-aj13-b7`, P3; prioridade média). No C8, o `verificador` roda em primeiro plano, com timeout explícito, ou o C8 é feito por outro agente independente; resultado só da sessão principal não fecha o C8. Origem: o C8 do `1.11-pos-revisao-9b` voltou NÃO VERIFICADO (L47) e foi conferido pela própria sessão. Adotado como regra de execução no P4 do `1.11-aj13-b7` | Feito no plano `1.11-c8-timeout` (duas delegações) |
| B10 | **Backlog** (coordenador, C001, BKL3; registrado no plano `1.11-aj13-b7`, P3; prioridade baixa). Na varredura L100, ignorar só a linha trailer exata `Co-Authored-By: Claude <modelo> <noreply@anthropic.com>` da mensagem de commit, nunca no conteúdo de arquivo. Origem: 7 falsos positivos por commit na L100 do `1.11-pos-revisao-9b` | Registro pedido pelo coordenador (C001, ACAO1); decisão do responsável pendente |
| B13 | **Refutado no plano `1.11-b13-b15-b16`** (P2, `9f14379`, 2026-12-09): nenhuma configuração do Streamlit 1.67 recusa a Origin de outra porta da loopback mantendo o operador (`docs/entregas/1.11/b13_b15_b16/p2/prova.md`; L125). O P4 não entrou (C018, DEC3); os residuais 2 a 4 do B7 seguem aceitos; segue como B17 | — |
| B14 | **Feito no plano `1.11-b14-b18`** (P1, `bae39b2`, 2026-12-10; aprovado no C027 DEC2; prova, 6 de 6 mutantes e C7 CONFORME em `docs/entregas/1.11/b14_b18/p1/`). Origem: C012, BKL1 (`docs/plans/1.11-b7.md:390`), e os residuais 5 e 6 do §9.5 do `1.11-b7`, aceitos como risco no C015: (5) na Web, a carga parcial do `.env` sai antes do `pop` e deixa um `AGENTDBA_WEB_TOKEN` vindo do `.env` no ambiente; (6) a CLI põe no próprio ambiente um `AGENTDBA_WEB_TOKEN` vindo do `.env`, sem usá-lo. Decisão (C026, DEC1 e DEC2, "OPC_A (Recomendado)"): marcador vazio antes do `# >>> carga-env` e `pop` depois do `# <<< carga-env`, nas duas entradas, sem tocar o bloco; a CLI tira também o valor herdado do pai | — |
| B15 | **Feito no plano `1.11-b13-b15-b16`** (P1, `666d6d2`, 2026-12-09): a suíte completa, fora do script do §5, só pela sessão principal, em segundo plano, com sentinela `.rc` gravado depois do pytest e leitura separada (`docs/PROCESSO.md` §3, "Suíte completa"); o `mecanico` roda só arquivos de teste explícitos | — |
| B16 | **Feito** (fechado pelo B20, plano `1.11-b20`, 2026-12-11: a leitura do C8 passou ao `verificador_leitura`, que não roda interpretador). Histórico: feito em parte no plano `1.11-b13-b15-b16` (P3, `09bb2ae`, 2026-12-09): R6 do `tools/guarda_agentes.py` por perfil (`verificador` sem pytest direto; `seguranca` sem o `verificacao_padrao` e com pytest só na forma fechada; `mecanico` com a forma fechada; `PYTEST_*` posto pelo comando barrado nos três). Sem R6c: o papel (disparo ou leitura) não foi provado no stdin do hook; residual: o script rodado no papel de leitura com outro rótulo. O B18 deu [H] no plano `1.11-b14-b18` (P3, `9a829d9`): o residual segue aceito (C030, DEC1) e a forma de fechá-lo foi para o B20 | — |
| B17 | **Backlog** (C018, DEC3; plano `1.11-b13-b15-b16`, P2). Aguardar versão do Streamlit que compare a porta da Origin. Até lá, a checagem E2' do B7 é a única camada contra a página hostil da loopback | Versão nova do Streamlit |
| B18 | **Feito com [H] no plano `1.11-b14-b18`** (P3, `9a829d9`, 2026-12-10; `docs/entregas/1.11/b14_b18/p3/prova.md`). No stdin do `PreToolUse` do subagente, o `agent_id` e o `agent_type` o identificam, mas o `transcript_path` e o `session_id` são os da sessão principal e iguais entre as delegações; a 1ª mensagem do pedido não é alcançável por campo do stdin. Sem R6c (C030, DEC1, "OPC_A (Recomendado)"); o residual do B16 segue; alternativa (i) no B20 | — |
| B19 | **Backlog** (C022, DEC2 e AJ1; plano `1.11-b13-b15-b16`, P3). Sintaxes de evasão deliberada das classes F1, G1 e G2 do R6, LIVRES hoje (`docs/entregas/1.11/b13_b15_b16/p3/sonda_b19.txt`): `echo "$(python tools/verificacao_padrao.py)"`, `Write-Output "$(...)"` e crase; `cat <(...)`; `rg --pre`; `LESSOPEN`; `New-Item -Name PYTEST_* -Path Env:`, o nome em variável e o registro `HKCU:\Environment`; glob e crase do PowerShell no nome do script; `echo "$(python -m pytest -q)"` no `verificador`. Classificação "deliberado" (A1 a A5 e FORA, `p3/conferencia_p3_reconf2.md` §4) conferida pelo COORD no C024. Sugestão da 2ª reconferência, como forma para quando o B19 virar plano: barrar palavra com `$(`, crase, `<(` ou `>(`, o `rg --pre` e o prefixo `LESSOPEN`/`LESSCLOSE`; para o A4, um segundo ramo `-Name ... env:` (L126) | Decisão do responsável |
| B20 | **Feito no plano `1.11-b20`** (P1 `bd72646`, P2 `d96317d`, P3 `fffc58d`, C8 no P4, 2026-12-11). Perfil `verificador_leitura` no guarda (R6L) e agente próprio para a leitura do C8; o `verificador` só dispara. Prova de carga e 1º C8 real sem bloqueio (`docs/entregas/1.11/b20/`). Residuais no plano, §9. Origem: C030, BKL1 | — |
| B21 | **Feito no plano `1.11-b21`** (P1 `8848a8b`, C8 no P2, 2026-12-11). O R1 barra, nos 4 perfis, a variável de ambiente que faz o git executar programa, gravar ou ler fora do repositório (lista fechada por nome, medida sem rede), `--remote`/`--exec` no `archive` e `--git-dir`/`--work-tree`. Os `-c` do BKL1 já eram barrados. Residuais no plano, §9.1. Origem: C042, BKL1 | — |
| B22 | **Feito no plano `1.11-b22-b23`** (P1 `20aad56`, C8 no P2, 2026-12-11). O `-o`/`--output` do `git archive` é destino de gravação do R4/R5 (`-C` literal muda a pasta; não literal ou com `~`, falha fechada); o `--output` sai da barra em bloco do R1 só no `archive`. PROCESSO §5 item 4 com caminho temporário por extenso, nome único e remoção. Residuais no plano, §9.1. Origem: C051, DEC5 | — |
| B23 | **Feito no plano `1.11-b22-b23`** (P1 `20aad56`, C8 no P2, 2026-12-11). `help` saiu da `GIT_LEITURA`; `--help`, o prefixo a partir de `--h` e o `-h` global seguido de comando (achado da C7) são barrados; livres o `-h` depois do subcomando, `git -h` sozinho e `git help -a`/`-g`. Padrão html não medido (abriria o navegador). Origem: C051, DEC5 | — |
| B24 | **Feito no plano `1.11-b24`** (P1 `0fd39ca`, C8 no P2, 2026-12-12). `--add-file` na `OPCOES_PERIGOSAS` (abreviações a partir de `--add-f`); `--add-virtual-file` e `--worktree-attributes` livres. Achado da C7: o `blame` saiu da `GIT_LEITURA` (`--contents`, `-S`, `--ignore-revs-file` imprimem arquivo do disco; DEC3 OPC_B, C062). Residuais no plano, §9.1. Origem: C057, DEC8 | — |
| B25 | **Backlog** (C059, DEC10; varredura L57 do D059). 12 arquivos versionados de `docs/entregas` (11 em `isolamento_env/`, 1 em `1.11/aj13_b7/p1/`) trazem caminho local com o nome do usuário; redigir em plano próprio. `tests/test_guarda_agentes.py:81` fica, porque o caminho 8.3 é o caso testado. O histórico remoto segue com o texto (pendências de segurança do histórico) | Decisão do responsável (`/plan`) |
| B26 | **Backlog, primeiro item depois do B24** (C063, DEC4 OPC_B; varredura da OBS2 do C062, `docs/entregas/1.11/b24/p1/varredura_obs2.txt` e `sonda_diff.txt`). **Risco conhecido:** o `git diff` com um caminho fora do working tree (`../`, absoluto, `~`), ou rodado fora de repositório (`-C`/`cd` numa pasta que não é repositório), vira `--no-index` implícito e imprime o arquivo; com glob (`.en?`) o R2 não vê o nome. Livre hoje nos 4 perfis; o vazamento do `.env` exige glob ou nome escondido mais o caminho fora. No `/plan`: passo 1, caminho fora no texto; passo 2, `-C`/`cd` com o rastreio do R4 (C063 OBS2); L43 sobre os 313 `git diff` reais. Código do §2 (só Opus) | Decisão do responsável (`/plan`) |

## 7. Resultados das leituras autorizadas (MODELO, STARTUPADMIN, somente leitura)

Informados pelo responsável em 2026-11-17. **Não executado:** partes 1 e 2, rollback, nenhum ALTER, GRANT ou KILL.

| Checagem | Resultado | Avaliação |
|---|---|---|
| Estado | `PACKAGE` e `PACKAGE BODY` `PKG_OPS_KILL` VALID; `DBA_ARGUMENTS` de `KILL_SESSION` = 4 | Linha de base v1 confirmada. É a mesma assinatura de `rollback_ops_kill_v1.sql` |
| 0.2a | EXECUTE em `OPS_OWNER.PKG_OPS_KILL` concedido **só** a `STARTUP_KILL` | Conforme o esperado |
| 0.2b | `EXECUTE ANY PROCEDURE` concedido a `DBA`, `DV_REALM_OWNER`, `EXP_FULL_DATABASE`, `IMP_FULL_DATABASE`, `OUTLN`, `SYS`, `WMSYS` | **Alcance da consulta (correção de 2026-11-17):** usou `DBA_SYS_PRIVS`, que mostra **só concessões diretas**. Ela não cobre `EXECUTE ANY PROCEDURE` herdado por papel; isso é a leitura 2 (seção 7.3). `DBA`, `DV_REALM_OWNER`, `EXP_FULL_DATABASE` e `IMP_FULL_DATABASE` são **papéis**: todo usuário que os tenha, inclusive por papel aninhado, pode chamar `KILL_SESSION` sem passar pelo grant restrito. **Correção:** a versão anterior desta linha os chamava de "fornecidos pelo Oracle" como se isso tivesse sido verificado. Não tinha sido. A verificação está na seção 7.1, e `DV_REALM_OWNER` continua não verificado (7.2) |
| 0.6 | EXECUTE em `SYS.UTL_RAW` concedido a `PUBLIC` | A compilação da v2 não é bloqueada por esta checagem (definer-rights aceita grant a PUBLIC) |

**Leitura do risco de 0.2b:**
- Quem tem `EXECUTE ANY PROCEDURE` por um papel DBA normalmente também tem `ALTER SYSTEM` e pode encerrar sessões diretamente. Para essas contas, o pacote não é a barreira, e isso vale para a v1 e para a v2.
- A v2 não piora esse quadro: quem a chama por esse caminho ainda precisa passar a identidade correta, senão recebe ALVO_DIVERGENTE.
- O risco que importa é uma **conta de aplicação** do projeto ter um desses papéis: `STARTUP_DIAG`, `STARTUP_KILL` ou as contas READ/MUT do executor, cujos nomes estão no `.env`, que esta sessão não lê.
- As consultas 0.2c e 0.2d, acrescentadas à parte 1, respondem a isso. O responsável deve incluir na conferência os nomes das contas READ/MUT.

### 7.1 Fechamento da pendência 0.2b (2026-11-17, leitura autorizada, MODELO)

Informado pelo responsável:
- Os papéis `EXP_FULL_DATABASE` e `IMP_FULL_DATABASE` estão concedidos **somente** a `DATAPUMP_EXP_FULL_DATABASE`, `DATAPUMP_IMP_FULL_DATABASE`, `DBA` e `SYS`.
- **Nenhuma conta de aplicação** (`STARTUP_KILL`, `STARTUP_DIAG`) recebeu esses papéis. `STARTUPADMIN` também está fora dessa lista.
- `WMSYS` e `OUTLN` estão **EXPIRED & LOCKED**: não fazem login, então não usam o privilégio.

O que isso fecha e o que não fecha:
- **Fecha:** o caminho por `EXP_FULL_DATABASE`/`IMP_FULL_DATABASE` não alcança contas de aplicação; `WMSYS` e `OUTLN` estão inativas.
- **Não muda:** o papel `DBA` dá `EXECUTE ANY PROCEDURE` a quem o tem. Essas contas também podem encerrar sessões diretamente com `ALTER SYSTEM`, e o pacote não é a barreira para elas, nem na v1 nem na v2. É risco aceito e documentado; não é uma regressão da v2.
- **Contas que herdam esse risco** (leitura 2, 7.3): `STARTUPADMIN`, `SYS` e `SYSTEM` (contas de administração), por herança de `DBA`/`DV_REALM_OWNER`/`EXP_FULL_DATABASE`/`IMP_FULL_DATABASE`. Também `OUTLN` e `WMSYS`, por concessão direta, mas EXPIRED & LOCKED, sem execução enquanto bloqueadas. Nenhuma conta de aplicação; `PUBLIC` sem papéis concedidos.
- **Correção do registro de 7.1 (2026-11-17):** o 0.2b usou `DBA_SYS_PRIVS`, só concessões diretas. O fechamento acima vale para o caminho `EXP_FULL_DATABASE`/`IMP_FULL_DATABASE` relatado. Ele **não** encerra a questão do `EXECUTE ANY PROCEDURE` herdado por papel, que é a leitura 2.
- **Fora do relato:** as contas READ/MUT do executor (nomes no `.env`, que esta sessão não lê) não foram citadas na leitura. Se fizerem parte da conferência do responsável, registrar aqui.

### 7.2 Pendência reaberta: Database Vault (não bloqueia a janela)

`DV_REALM_OWNER` aparece em 0.2b como detentor de `EXECUTE ANY PROCEDURE`. Ele **é um papel** do Database Vault, não uma conta. Por isso não aparece em `DBA_USERS`, e a ausência ali não diz nada sobre ele. Consultas de leitura para identificar o que existe:

```sql
-- O papel existe? (esperado: 1 linha se o Database Vault estiver instalado no catálogo)
SELECT role FROM dba_roles WHERE role LIKE 'DV\_%' ESCAPE '\' ORDER BY role;
-- Quem tem o papel (direta ou indiretamente)
SELECT DISTINCT grantee FROM dba_role_privs
 START WITH granted_role = 'DV_REALM_OWNER'
 CONNECT BY PRIOR grantee = granted_role
 ORDER BY grantee;
-- O Database Vault está habilitado? (12c+: dba_dv_status; alternativa: v$option)
SELECT name, status FROM dba_dv_status;
SELECT parameter, value FROM v$option WHERE parameter = 'Oracle Database Vault';
-- Contas típicas de DV (o nome real é definido na configuração do DV)
SELECT username, account_status FROM dba_users
 WHERE username IN (SELECT grantee FROM dba_role_privs WHERE granted_role IN ('DV_OWNER', 'DV_ACCTMGR'))
 ORDER BY username;
```

Critério: nenhuma conta de aplicação do projeto tem `DV_REALM_OWNER`. **Correção:** uma versão anterior deste critério dizia que, com o DV desabilitado, o papel "existe só no catálogo" e a pendência se encerraria. Isso está impreciso. Um papel concedido vale com o DV ativo ou não, e `DV_REALM_OWNER` tem `EXECUTE ANY PROCEDURE` (0.2b). Desabilitar o DV elimina as regras de DV, mas não esse privilégio.

**Resultado (leitura autorizada, MODELO, 2026-11-17), ENCERRADA pelo responsável:**
- `V$OPTION` 'Oracle Database Vault' = FALSE.
- `DBA_DV_STATUS` `DV_CONFIGURE_STATUS` = FALSE.
- 15 papéis `DV_*` presentes no catálogo, sem ativação.
- Conclusão: Database Vault inativo; nenhuma regra de DV bloqueia `ALTER SYSTEM` ou KILL neste banco.

**Checagem residual (não bloqueante, leitura):** quem detém `DV_REALM_OWNER`, direta ou indiretamente. Ela ainda não foi relatada; a leitura de 7.1 cobriu só `EXP_FULL_DATABASE` e `IMP_FULL_DATABASE`. A segunda consulta acima (`START WITH granted_role = 'DV_REALM_OWNER'`) responde a isso. Esperado: nenhuma conta de aplicação.

### 7.3 Pendência: leituras 1 e 2 (somente leitura; nada alterado)

**Correção de registro (2026-11-17):** a afirmação "`STARTUP_KILL` só tem CREATE SESSION" foi confirmada **apenas para privilégios e papéis diretos** (`DBA_SYS_PRIVS` e `DBA_ROLE_PRIVS`, consulta 0.2d). Ela não cobre papéis aninhados nem o que fica efetivo na sessão, e fica **substituída pela leitura 1** quando autorizada.

**Leitura 1 — privilégios e papéis efetivos de `STARTUP_KILL`.** O operador executa conectado **como `STARTUP_KILL`**; a credencial não passa por esta sessão.
```sql
-- Privilégios de sistema efetivos na sessão (diretos + herdados por papéis habilitados)
-- Esperado: só CREATE SESSION
SELECT privilege FROM session_privs ORDER BY privilege;
-- Papéis habilitados na sessão (esperado: nenhum)
SELECT role FROM session_roles ORDER BY role;
-- Papéis concedidos, inclusive os não-default que session_roles não mostra (esperado: nenhum)
SELECT granted_role, default_role FROM user_role_privs ORDER BY granted_role;
```
EXECUTE no pacote é privilégio de objeto e não aparece em `session_privs`; ele já foi confirmado pelo 0.2a.

**Leitura 2 — contas com `EXECUTE ANY PROCEDURE` efetivo**, direto ou herdado por papel (inclusive aninhado). Executar como STARTUPADMIN.
```sql
WITH detentores AS (
  SELECT grantee FROM dba_sys_privs WHERE privilege = 'EXECUTE ANY PROCEDURE'
  UNION
  SELECT grantee FROM dba_role_privs
   START WITH granted_role IN (SELECT grantee FROM dba_sys_privs WHERE privilege = 'EXECUTE ANY PROCEDURE')
   CONNECT BY PRIOR grantee = granted_role
)
SELECT u.username, u.account_status
  FROM dba_users u JOIN detentores d ON d.grantee = u.username
 ORDER BY u.username;
-- Se PUBLIC estiver entre os detentores, TODA conta herda (esperado: 0 linhas)
WITH detentores AS (
  SELECT grantee FROM dba_sys_privs WHERE privilege = 'EXECUTE ANY PROCEDURE'
  UNION
  SELECT grantee FROM dba_role_privs
   START WITH granted_role IN (SELECT grantee FROM dba_sys_privs WHERE privilege = 'EXECUTE ANY PROCEDURE')
   CONNECT BY PRIOR grantee = granted_role
)
SELECT grantee FROM detentores WHERE grantee = 'PUBLIC';
```

Critérios:
- Nenhuma conta de aplicação do projeto (`STARTUP_KILL`, `STARTUP_DIAG` e as contas READ/MUT, cujos nomes o responsável informa) aparece na leitura 2.
- `PUBLIC` não aparece.
- A lista resultante passa a ser, por escrito, o conjunto de contas com **EXECUTE efetivo** no pacote (decisão 4) e o conjunto do risco aceito do DBA (7.1).

**Resultado (2026-11-17, MODELO, só leitura, informado pelo responsável): ENCERRADA.** Não altera a janela nem a decisão 1.

**Correção de registro (2026-11-17):** uma versão anterior desta seção marcava a 7.3 como ENCERRADA. O status correto, informado pelo responsável, é parcialmente fechada.

| Conta / item | `session_privs` | `session_roles` | Avaliação |
|---|---|---|---|
| `STARTUP_KILL` (leitura 1, conectado como a conta) | CREATE SESSION | nenhum | `user_role_privs` **sem linhas**: nenhum papel concedido, habilitado ou não. Privilégio efetivo = CREATE SESSION |
| `STARTUP_DIAG` | CREATE SESSION | `HS_ADMIN_SELECT_ROLE`, `SELECT_CATALOG_ROLE` | Leitura 2 (como STARTUPADMIN): `SELECT_CATALOG_ROLE` concedido **diretamente** (default YES). `HS_ADMIN_SELECT_ROLE` vem **por herança** de `SELECT_CATALOG_ROLE`; não há concessão direta. **Decisão: não revogar** |
| `EXECUTE ANY PROCEDURE` efetivo (leitura 2, como STARTUPADMIN) | — | — | `STARTUPADMIN`, `SYS` e `SYSTEM` (ativas, administração). `OUTLN` e `WMSYS` por concessão direta, EXPIRED & LOCKED (sem execução enquanto bloqueadas). **Nenhuma conta de aplicação** |
| `PUBLIC` | — | — | Sem papéis concedidos |

**Fechamento dos residuais (2026-11-17):**
- **`STARTUP_KILL`:** `user_role_privs` sem linhas, então não há papel concedido, nem habilitado nem não-default. O conjunto efetivo é CREATE SESSION mais o EXECUTE de objeto em `PKG_OPS_KILL` (0.2a).
- **`HS_ADMIN_SELECT_ROLE` em `STARTUP_DIAG`:** é herança de `SELECT_CATALOG_ROLE`, que foi concedido diretamente; não há concessão direta (leitura 2, `DBA_ROLE_PRIVS`). **Decisão do responsável: não revogar, porque a origem é o papel de catálogo.**
  - **Consequência registrada pelo responsável:** `STARTUP_DIAG` tem leitura via Heterogeneous Services, sem escrita nem kill.
  - **Escopo do papel — EXPECTATIVA, não verificação:** pela documentação do Oracle, o papel dá `SELECT` nas visões de dicionário `HS_*` (configuração do Heterogeneous Services) e, sozinho, não dá acesso a dados remotos, que exigiria database link. **Isso não foi verificado neste banco.**
  - **Verificação opcional** (leitura de dicionário, como STARTUPADMIN). Não é condição para a janela nem para a decisão 1; só se o responsável quiser o registro como fato:
    ```sql
    -- Principais: o que o papel contém (privilégios concedidos AO papel)
    SELECT privilege FROM dba_sys_privs WHERE grantee = 'HS_ADMIN_SELECT_ROLE' ORDER BY privilege;
    SELECT owner, table_name, privilege FROM dba_tab_privs WHERE grantee = 'HS_ADMIN_SELECT_ROLE' ORDER BY owner, table_name;
    -- Complemento: papéis aninhados dentro do papel (esperado: nenhum)
    SELECT granted_role FROM dba_role_privs WHERE grantee = 'HS_ADMIN_SELECT_ROLE' ORDER BY granted_role;
    -- Alternativas (mostram só papéis a que a conta conectada tem acesso)
    SELECT privilege FROM role_sys_privs WHERE role = 'HS_ADMIN_SELECT_ROLE';
    SELECT table_name, privilege FROM role_tab_privs WHERE role = 'HS_ADMIN_SELECT_ROLE';
    ```
    Por que as `DBA_*` filtram por `grantee`: a coluna `GRANTEE` de `DBA_SYS_PRIVS` e `DBA_TAB_PRIVS` registra concessões a **usuários e a papéis**. Neste banco, a leitura 0.2b em `DBA_SYS_PRIVS` devolveu os papéis `DBA`, `DV_REALM_OWNER`, `EXP_FULL_DATABASE` e `IMP_FULL_DATABASE` como grantees. `DBA_ROLE_PRIVS` com `grantee = <papel>` lista os **papéis** contidos no papel, não os seus privilégios; `DBA_ROLE_PRIVS` com `granted_role = <papel>` lista **quem recebe** o papel (leitura 2).

    Resultado esperado, se a expectativa se confirmar: nenhum privilégio de sistema, só `SELECT` em visões `HS_*` e nenhum papel aninhado.
- **Consultas efetivamente usadas** (informadas pelo responsável, 2026-11-17):
  - Leitura 1, conectado como `STARTUP_KILL`: `SELECT granted_role FROM user_role_privs ORDER BY granted_role;`, sem filtro de grantee, porque a visão já mostra os papéis da conta conectada. Resultado: `no rows selected`. **Válida.**
  - Leitura 2, como STARTUPADMIN: `DBA_ROLE_PRIVS`, a visão correta para concessões a outras contas. **Válida.**
  - Critério registrado pelo responsável: uma leitura 1 feita com `WHERE grantee` seria **inválida** e teria de ser repetida. `USER_ROLE_PRIVS` não tem coluna `GRANTEE`.
- **Contas READ/MUT do executor:** não constam desta leitura (pendência 7.1).


### 7.4 Leitura 0.1 (2026-11-17, STARTUPADMIN, só leitura)

Informada pelo responsável:
- **Grant direto:** em `dba_tab_privs`, `OPS_OWNER.PKG_OPS_KILL` tem `STARTUP_KILL` / `EXECUTE` / grantable `NO`. É o único grant direto.
- **Herança por papel** a partir de `STARTUP_KILL` (`dba_role_privs`): sem linhas. Nenhum papel concede EXECUTE no pacote.
- **Escopo:** grant explícito e herança por papel. Não cobre `EXECUTE ANY PROCEDURE`, tratado em 0.2b e 0.2c.
- **Conclusão de chamadores:** nenhum além de `STARTUP_KILL` por grant explícito ou papel. As contas com `EXECUTE ANY PROCEDURE` (0.2c, leitura 2 da 7.3) seguem como risco aceito.

**Diferença em relação ao arquivo da parte 1 (registro da sessão principal):**
- No arquivo `ops_kill_v2_migracao_parte1.sql`, a consulta numerada **0.1** é `DBA_DEPENDENCIES` (*"Nenhum outro objeto depende do pacote"*), não a de grants.
- A leitura acima cobre grants e papéis. Ela **não** cobre objetos PL/SQL que dependem do pacote, como uma procedure do próprio `OPS_OWNER`, que chama o pacote sem precisar de grant.
- Por isso a consulta `DBA_DEPENDENCIES` do arquivo continua **sem leitura registrada**.

### 7.5 Situação das leituras de chamadores da parte 1 (registro do responsável, 2026-11-17)

| Consulta | Situação | Observação |
|---|---|---|
| **0.1 do arquivo** (`DBA_DEPENDENCIES`) | **LIDA** (2026-11-17, STARTUPADMIN, só leitura) | **Saída:** `OPS_OWNER.PKG_OPS_KILL` (PACKAGE BODY) → `OPS_OWNER.PKG_OPS_KILL` (PACKAGE). Única linha. **Conclusão:** nenhum objeto PL/SQL compilado depende do pacote a partir de outra conta. **Observação:** como a única linha é a do próprio body, também não há outro objeto do `OPS_OWNER` dependendo do pacote; esse era o caso que a 7.4 não cobria. **Limite:** a visão é estática e não cobre `EXECUTE IMMEDIATE` nem referência em texto. A cobertura dinâmica depende das leituras 0.3 e 0.4, ainda pendentes |
| **7.4** (grants e herança por papel) | Lida | É **outra consulta** e **não substitui** a 0.1 do arquivo |
| **0.3** (jobs: `dba_scheduler_jobs`, `dba_scheduler_programs`, `dba_jobs`) | **LIDA** (2026-11-17, STARTUPADMIN, só leitura) | **Saída:** nenhuma linha para `'%PKG_OPS_KILL%'` em `dba_scheduler_jobs.job_action`, `dba_scheduler_programs.program_action` e `dba_jobs.what`. **Conclusão:** nenhum job agendado ou programa do Scheduler chama o pacote por nome literal. **Limite:** é busca textual. Não pega chamada por sinônimo, por pacote intermediário ou por ação que monte o nome em tempo de execução. A cobertura dinâmica depende também da 0.4. **Observações:** (a) uma chamada **estática** por pacote intermediário apareceria na 0.1, que não mostrou dependentes; fica descoberta só a montagem em tempo de execução. (b) Para sinônimos, leitura opcional, que não é condição: `SELECT owner, synonym_name FROM dba_synonyms WHERE table_owner = 'OPS_OWNER' AND table_name = 'PKG_OPS_KILL';` |
| **0.4** (`GV$SQL`) | **LIDA, com ressalva de origem** (2026-11-17) | Cursores com `PARSING_SCHEMA_NAME = SYS` contendo `'%PKG_OPS_KILL%'`: **5**, todos de leitura de dicionário ou dynamic sampling (`DS_SVC`). **Nenhum cursor contém chamada ao pacote.** **Leitura de `gv$session`** (2026-11-17, STARTUPADMIN, só leitura): 52 linhas, todas processos de background do Oracle (username vazio, program `oracle@gsc-dbora01`); nenhuma sessão SYS ou de usuário ativa. **Conclusão:** os cursores com `PARSING_SCHEMA_NAME` SYS não vêm de sessão ativa; a origem é uma sessão já encerrada, não identificada. **Origem das leituras de dicionário desta sessão: NÃO CONFIRMADA.** Não atribuir a STARTUPADMIN sem confirmação do responsável. **Conclusão sobre chamadas ao pacote: inalterada** (nenhum cursor chama o pacote). **Observação da sessão principal:** uma consulta a `gv$session` sem filtro inclui a própria sessão que a executa (STARTUPADMIN, com username preenchido). Para "nenhuma sessão de usuário ativa" ser verificável, registrar o texto exato da consulta e o filtro usado. **Exclusões da consulta:** `STARTUP_KILL` e `STARTUPADMIN`; a conclusão vale para as demais contas. **Limite:** só o shared pool |

### 7.6 Origem das leituras da 0.4 e contas do executor (registro do responsável, 2026-11-17)

- **Origem das leituras de dicionário** (cursores com `PARSING_SCHEMA_NAME` SYS, 0.4): eram consultas da sessão do responsável. Não são atribuídas a STARTUPADMIN. Confirmada pelo responsável em 2026-11-17.
- **Contas do executor** (nomes informados pelo responsável a partir do `.env`; esta sessão não lê o `.env`):
  - `ORACLE_USER_READ` = `startup_read`
  - `ORACLE_USER_MUT` = `startupadmin`
- **Achado:** a conta MUT do executor é a conta DBA (`STARTUPADMIN` tem o papel `DBA`). Fica como **decisão pendente do responsável** sobre mínimo privilégio do executor. **Não corrigir neste item.**
- **Pendente:** verificar os privilégios de `STARTUP_READ` (teste de privilégio em sandbox).

**Impacto nos registros anteriores (observação da sessão principal; nada reescrito):**
- A decisão 4 (seção 6), a 7.1 e a 7.3 classificam `STARTUPADMIN` como **conta de administração** e concluem que **nenhuma conta de aplicação** tem EXECUTE efetivo no pacote.
- Com `STARTUPADMIN` também como conta MUT do executor, essa conclusão deixa de valer. Pela conta MUT, a aplicação tem `EXECUTE ANY PROCEDURE`, que permite chamar `KILL_SESSION` fora do fluxo HITL, e pelo papel `DBA` pode emitir `ALTER SYSTEM KILL SESSION` diretamente.
- **Decisão 4 reaberta:** a conta MUT do executor é DBA, e isso dá EXECUTE efetivo a conta de aplicação.

**Aceitação da decisão 4 (texto literal do responsável):**

> Decisão 4: ACEITA COM RISCO, pelo responsável, em 2026-11-17.
> - Risco: a conta MUT do executor (startupadmin) tem DBA; EXECUTE efetivo no PKG_OPS_KILL a qualquer chamador do executor, inclusive a aplicação, fora do fluxo de aprovação humana. Qualquer chamada à conta MUT pode encerrar sessão de usuário sem aprovação humana, enquanto a conta tiver DBA.
> - Escopo: exclusivamente MODELO, para validações e simulações.
> - Vigência: indeterminada, até projeto piloto funcional e sem erros.
> - Restrição: nenhum uso em outro ambiente sem revisão, homologação e avaliação de todos os pontos.
> - Revisão: aceitação não vale para outro ambiente. Nova jornada exige nova aceitação.
> - Compromisso do responsável: eliminar fatores que impeçam o escopo de executar tarefas (fora do registro de risco).

**Condição a do ensaio (seção 4.1): tabelas do schema STARTUPADMIN** (registro do responsável, 2026-11-17)
- A consulta de `dba_objects` (2026-11-17) mostrou duas tabelas no schema STARTUPADMIN: `TB_TESTE_EXECUTOR` e `T1`.
- A finalidade de `T1` não pode ser confirmada pelo nome. Antes do ensaio, verificar a origem: data de criação, última análise e número de linhas. Se for o caso, o responsável confirma que é de teste.
- O ensaio não toca nas tabelas. A condição é só que nenhuma delas seja de cliente ou de produção.

Consulta de verificação (só leitura). `CREATED` está em `DBA_OBJECTS`; `LAST_ANALYZED` e `NUM_ROWS` estão em `DBA_TABLES`:
```sql
SELECT o.object_name, o.created, o.last_ddl_time, t.last_analyzed, t.num_rows
  FROM dba_objects o
  JOIN dba_tables t ON t.owner = o.owner AND t.table_name = o.object_name
 WHERE o.owner = 'STARTUPADMIN' AND o.object_type = 'TABLE'
 ORDER BY o.object_name;
```
**Situação:** atendida. O responsável confirma que `T1` é de teste (ver condição 1 abaixo).

**Pré-requisitos do ensaio (registro do responsável, 2026-11-17). A parte 1 e a parte 2 AINDA NÃO foram executadas.**

| # | Condição | Situação |
|---|---|---|
| 1 | **`T1`** (condição a acima): o responsável confirma que `T1` é de teste. O ambiente é de teste, sem processos além dos deste trabalho | **Atendida** (confirmação do responsável) |
| 2 | **Backup:** `DBMS_METADATA` do pacote instalado, comparado com `rollback_ops_kill_v1.sql`. **Idêntico em semântica.** Diferenças cosméticas: `EDITIONABLE` e formatação. Arquivo de destino: `docs/entregas/1.11/item6/backup_instalado_v1.sql` | **Atendida** (commit `e2a7066`). **Arquivo:** evidência do `DBMS_METADATA` da spec e do body instalados (MODELO, 2026-11-17). Única alteração: comentário `Usu??rios` corrigido para `Usuários`; código e terminadores mantidos. **Semântica:** igual a `rollback_ops_kill_v1.sql` (comparação do responsável e conferência do Claude Code). **Hash no repositório:** diferente da saída original, por causa da conversão para LF; não usar esse hash como referência de bytes. **Restauração:** `rollback_ops_kill_v1.sql`, que tem terminadores. Este arquivo **não é script de restauração**. **Não cobre** o DDL da tabela nem os grants |
| 3 | **Dependência:** a parte 1 (três colunas novas em `OPS_KILL_AUDIT`) precede a parte 2. Sem ela, o INSERT da v2 falha. **Precisão:** o `INSERT` do `registra` é SQL estático, então a falha aparece já na **compilação** do body v2 (`ORA-00904`, coluna inexistente). O pacote fica INVALID, e toda chamada recebe `ORA-04063` | Regra registrada. A ordem já é a das partes 1 → 2 (seção 3.2) |
| 4 | **Autorização:** texto literal do responsável, a confirmar pela frase combinada | **Atendida** em 2026-11-17, 19:56. Texto literal: *"Autorizo a execução da parte 1 e da parte 2 de ops_kill_v2_migracao, nesta ordem, em MODELO, com rollback disponível."* **Condição do responsável:** a parte 1 e a parte 2 **só** são executadas depois que `backup_instalado_v1.sql` existir e for conferido (condição 2, **atendida**) |
| 5 | **Escopo do poder de mutação:** só objetos de teste deste ensaio. **Sessões-alvo:** somente sessões descartáveis criadas pelo ensaio. **Não encerrar** sessões de SYS, de background ou de terceiros | Regra registrada |

**Execução da parte 1: CONCLUÍDA (registro do responsável, 2026-11-17, ~20:01). A parte 2 NÃO foi executada.**
- **Quem executou:** STARTUPADMIN, no MODELO, `ops_kill_v2_migracao_parte1.sql`.
- **Estado final confirmado:**
  - `ALTER TABLE` aplicado em `OPS_OWNER.OPS_KILL_AUDIT`: `ALVO_LOGON_TIME` DATE, `REF_APROVACAO` VARCHAR2, `CAMPOS_DIVERGENTES` VARCHAR2, todas NULLABLE Y.
  - `PACKAGE` e `PACKAGE BODY` `PKG_OPS_KILL` VALID.
  - O kill v1 continua disponível.
  - `dba_tab_privs` de `OPS_OWNER.PKG_OPS_KILL` após a execução: `STARTUP_KILL` / `EXECUTE`.
- **Origem do grant de `STARTUP_KILL`: NÃO CONFIRMADA.** Pode ter sido executado nesta rodada ou ser o grant pré-existente. Será registrada conforme a resposta do responsável, que ainda não veio. Nota da sessão principal: `DBMS_METADATA.GET_DEPENDENT_DDL('OBJECT_GRANT', ...)` (passo 1) devolve o **texto** do GRANT existente, sem executá-lo. Se ele tiver sido executado, o efeito é nulo, porque o grant já existia (0.2a).
- **Log sequencial da parte 1: não gerado** (a transcrição saiu misturada). Fica registrado **apenas o estado final**. As saídas das pré-condições do passo 0 nesta execução não foram registradas por esse arquivo; as leituras equivalentes estão nas seções 7, 7.1 a 7.5.

**Bloqueio da parte 2 (registro do responsável, 2026-11-17)**
- **Python atual (v1), conferido no código sem alteração** (`src/tools/oracle_dba.py:730-745`, último commit do arquivo `ed75f0f`): um único `cursor.execute` com o bloco `BEGIN OPS_OWNER.PKG_OPS_KILL.KILL_SESSION(...); END;` e **4 associações `=>`**: `p_inst_id => :p_inst_id`, `p_sid => :p_sid`, `p_serial => :p_serial`, `p_status => :p_status`. Os binds são `p_inst_id=inst_id_int`, `p_sid=sid_int`, `p_serial=serial_int`, `p_status=status_var`.
- **Python v2 não está implementado.** A chamada com 9 associações (seção 2a) existe só como proposta.
- **A parte 2 está BLOQUEADA** até o item 6 do plano 1.11 ser **implementado, testado e revisado**. Antes disso, executá-la deixaria o kill indisponível: o Python v1, com 4 argumentos, contra a spec v2 dá PLS-00306.
- **Estado atual em MODELO:** parte 1 aplicada (colunas aditivas), spec e body v1 VALID, Python v1 compatível. O kill v1 continua disponível.
