# Roteiro do ensaio 4.1 (parte B do plano `1.11-sqlv2-parte2`)

- **Quem executa:** o STARTUPADMIN, em **sandbox autorizado**. `ORACLE_SANDBOX=1` é definida **só por ele**, no shell da sessão autorizada.
  - **Ensaio de 2026-11-30 e 01/12:** a sessão principal não conectou ao banco.
  - **A partir de 2026-12-01:** pela autorização do responsável (plano `1.11-sqlv2-revisao-parte-c` §7), a sessão principal pode rodar no MODELO consultas só de leitura. O que altera o banco exige um "pode" do responsável. O `ORACLE_SANDBOX=1` continua sendo só do operador.
- **Banco:** o MODELO, a base de teste do ambiente controlado do responsável (informado em 2026-11-26), acessível só com a VPN ligada. Não é produção.
- **Ensaio e janela rodam na mesma base:** o ensaio termina com o rollback e a v1 restaurada. A janela (`roteiro_janela.md`) repete a parte 2 depois da aprovação do texto.
- **Antes de começar:** confirmar que a VPN está ligada e que o DSN da sessão aponta para o MODELO.
- **Base:** `docs/entregas/1.11/item6/implantacao.md` §4.1 e §5; scripts em `docs/entregas/1.11/item6/`.
- **Saídas brutas:** em `docs/entregas/1.11/sqlv2/ensaio/`, um arquivo por passo, com o nome indicado abaixo.
- **Antes de trazer as saídas:** tirar credenciais, nome de usuário do Windows, organização e e-mail (L57). Senha nunca vai para arquivo.
- **Regra de parada:** qualquer resultado fora do esperado → **parar**, não seguir para o passo seguinte, trazer a saída.

## Testes sandbox do ensaio (plano `1.11-sandbox-transicao`)

A pendência registrada antes (testes da §5 sem código) foi resolvida pela tarefa própria, decidida pelo responsável em 2026-11-26. Os testes estão em `tests/test_oracle_kill.py`. Cada teste que chama o PKG prova antes a versão instalada, lendo `ALL_ARGUMENTS` pela conta KILL. Se a versão instalada for a outra versão conhecida, o teste **pula**. Se não for reconhecida, o teste **falha**, sem chamar o PKG.

| Teste | Exige | Prova |
|---|---|---|
| `test_sandbox_kill_t1_python_v2_contra_pkg_v1` | v1 | Python v2 × PKG v1: ERRO_ORACLE com ORA-06550 (PLS-00306 no log), resultado desconhecido, alvo vivo, auditoria inalterada |
| `test_sandbox_kill_t2_bloco_v1_contra_pkg_v2` | v2 | bloco v1 literal (4 argumentos): ORA-06550 com PLS-00306, sem auditoria |
| `test_sandbox_kill_t3_divergencia_de_identidade` (×2) | v2 | `program` ou `logon_time` errado: ALVO_DIVERGENTE, alvo vivo, `campos_divergentes` exato |
| `test_sandbox_kill_t5a_esperado_nulo_contra_observado` (×2) | v2 | null-safe: esperado nulo × observado não nulo dá ALVO_DIVERGENTE |
| `test_sandbox_t5_expressao_null_safe_no_banco` | — | a expressão `DECODE(UTL_RAW.CAST_TO_RAW(..))` do PKG é null-safe (só `SELECT FROM DUAL`) |
| `test_sandbox_kill_t6a_mais_de_128_bytes_no_pkg` (×3) | v2 | chamada direta, 129 bytes: PARAM_INVALIDO do PKG |
| `test_sandbox_kill_t6b_128_bytes_no_pkg` (×3) | v2 | chamada direta, 128 bytes: ALVO_NAO_ENCONTRADO (a regra é `>` e não `>=`) |
| `test_sandbox_kill_t6c_ref_maiuscula_no_pkg` | v2 | `ref` maiúscula: PARAM_INVALIDO do PKG |
| `test_sandbox_kill_t6d_128_caracteres_pelo_caminho_de_producao` (×2) | v2 | WE8MSWIN1252: 128 caracteres = 128 bytes, dentro e fora do cp1252 |
| os 4 atuais (`_sessao_valida_encerrada`, `_alvo_nao_encontrado`, `_param_invalido`, `_propria_sessao_ou_usuario_protegido`) | v2 | ENCERRADA; ALVO_NAO_ENCONTRADO; PARAM_INVALIDO local; USUARIO_PROTEGIDO com a sessão alvo aberta |
| os 2 de privilégio negativo | — | ORA-01031 para comando direto nas contas DIAG e KILL |

- **Fora do pytest:** o T4 (NLS linguístico) é o roteiro do operador `roteiro_t4_nls.sql` (P3). O caso de observado nulo do T5 não é provável com o driver thin (P2).
- **Auditoria:** a conta MUT só lê `OPS_KILL_AUDIT`, por `ref` ou pelo trio do alvo (P1).
- **Shell do ensaio:** não rodar a aplicação nele. Com `OPS_KILL_PKG_VERSAO=2` e o PKG v1 (passos 2b e 5b), todo kill da aplicação terminaria em ERRO_ORACLE com resultado desconhecido. Isso falha fechado, mas suja o registro.

## Passos

| # | O que fazer | Conferir | Arquivo de saída |
|---|---|---|---|
| 1 | **Linha de base v1.** PKG v1 instalado. Rodar os testes sandbox numa cópia de trabalho do commit `ede7525`, a última com o Python v1 (`git worktree add <pasta> ede7525`, fora do diretório de trabalho atual), com as credenciais da sessão autorizada de costume: `ORACLE_SANDBOX=1 python -m pytest -q -rs -p no:cacheprovider -m sandbox_only tests/test_oracle_kill.py` | testes de kill sandbox **passed**, nenhum skipped por falta de sandbox | `p1_linha_base_v1.txt` |
| 2 | **Parte 1, só passos 0 e 1.** O passo 2 (`ALTER TABLE ... ADD`) já foi aplicado no MODELO em 2026-11-17 (`implantacao.md` §7.6); rodá-lo de novo dá ORA-01430. Com `SPOOL <saída>`, executar as consultas dos passos 0 e 1 do `ops_kill_v2_migracao_parte1.sql` (até a linha `SET PAGESIZE 100 LINESIZE 200`) e a conferência das colunas abaixo | pré-condições como o script pede; backup igual a `rollback_ops_kill_v1.sql` (se divergir, **parar**). A partir do plano `1.11-sqlv2-revisao-parte-c` (S2), a comparação é feita com `tools/comparar_sql_tokens.py --blocos-pkg --metadata`, que tem de dar IGUAIS (código 0). No ensaio de 2026-11-30 ela foi feita por um script do scratchpad (`p2_comparacao_backup_rollback.txt`); as 3 colunas presentes, anuláveis; spec e body **VALID** | `p2_parte1.txt` e `p2_backup_dbms_metadata.sql` |
| 2b | **Transição com o PKG v1:** na cópia de trabalho da `main` (Python v2), `ORACLE_SANDBOX=1 OPS_KILL_PKG_VERSAO=2 python -m pytest -q -rs -p no:cacheprovider -m sandbox_only tests/test_oracle_kill.py` | **4 passed** (T1, T5-expr e os 2 de privilégio); **18 skipped**, todos com o motivo "PKG_OPS_KILL instalado é v1; este teste exige v2"; nenhum failed | `p2b_transicao_pkg_v1.txt` |
| — | **Parada humana:** avaliar os passos 2 e 2b antes da parte 2 | | |
| 3 | **Parte 2:** `SPOOL <saída>` e depois `@ops_kill_v2_migracao_parte2.sql` | `inicio_janela` impresso; `DBA_ERRORS` **vazio**; spec e body **VALID**; `DBA_ARGUMENTS` com **9** linhas, sem sobrecarga e sem DEFAULT; grant EXECUTE para STARTUP_KILL; `DBA_SOURCE` com **2** linhas (`ALVO_AUSENTE_NO_KILL` 1 e `ERRO_PRE_KILL` 1) e **4** linhas com `v_pode_encerrar` | `p3_parte2.txt` |
| 4 | **Testes v2:** na cópia de trabalho da `main` (Python v2), `ORACLE_SANDBOX=1 OPS_KILL_PKG_VERSAO=2 python -m pytest -q -rs -p no:cacheprovider -m sandbox_only tests/test_oracle_kill.py`. Depois, o T4 à mão: `roteiro_t4_nls.sql` | **21 passed** (os 4 atuais, com USUARIO_PROTEGIDO, e T2, T3, T5a, T5-expr, T6a a T6d e os 2 de privilégio); **1 skipped**: o T1, com o motivo "PKG_OPS_KILL instalado é v2; este teste exige v1"; nenhum failed. T4: `CI_ATIVO`, 9 linhas em `ALL_ARGUMENTS`, ALVO_DIVERGENTE, sessão viva e `campos_divergentes = PROGRAM` | `p4_testes_v2.txt` e `p4_t4_nls.txt` |
| 5 | **Rollback:** `SPOOL <saída>` e depois `@rollback_ops_kill_v1.sql`. Conferir à mão em seguida (consultas abaixo) | `DBA_ERRORS` **vazio**; spec e body **VALID**; `DBA_ARGUMENTS` com **4** linhas (`P_INST_ID`, `P_SID`, `P_SERIAL`, `P_STATUS`), sem sobrecarga; grant EXECUTE para STARTUP_KILL | `p5_rollback.txt` |
| 5b | **Transição depois do rollback:** repetir o passo 2b (Python v2, PKG v1 restaurado) | o mesmo do 2b: **4 passed** e **18 skipped** por versão. O T1 prova que o Python v2 contra o PKG restaurado falha fechado | `p5b_transicao_pkg_v1.txt` |
| 6 | **Depois do rollback:** repetir o passo 1 na cópia `ede7525` | o mesmo resultado do passo 1; as colunas v2 continuam na tabela e não atrapalham | `p6_v1_restaurada.txt` |
| 7 | **Registro:** veredito do operador (limpo ou não, e o que divergiu) | só com os passos 3 e 5 limpos a janela pode ser marcada | `p7_veredito.md` |

Conferência das colunas do passo 2 (só leitura; esperado: `ALVO_LOGON_TIME` DATE, `CAMPOS_DIVERGENTES` VARCHAR2(64), `REF_APROVACAO` VARCHAR2(64), todas `NULLABLE = Y`):

```sql
SELECT column_name, data_type, data_length, nullable FROM dba_tab_columns
 WHERE owner = 'OPS_OWNER' AND table_name = 'OPS_KILL_AUDIT'
   AND column_name IN ('ALVO_LOGON_TIME', 'REF_APROVACAO', 'CAMPOS_DIVERGENTES')
 ORDER BY column_name;
```

Consultas de conferência do passo 5 (só leitura):

```sql
SELECT name, type, line, text FROM dba_errors WHERE owner = 'OPS_OWNER' AND name = 'PKG_OPS_KILL';
SELECT object_type, status FROM dba_objects WHERE owner = 'OPS_OWNER' AND object_name = 'PKG_OPS_KILL';
SELECT argument_name, position, overload FROM dba_arguments
 WHERE owner = 'OPS_OWNER' AND package_name = 'PKG_OPS_KILL' AND object_name = 'KILL_SESSION' ORDER BY position;
SELECT grantee, privilege FROM dba_tab_privs WHERE owner = 'OPS_OWNER' AND table_name = 'PKG_OPS_KILL';
```

## O que a sessão principal faz com as saídas

- Confere cada arquivo contra a coluna "Conferir" e grava o parecer em `docs/entregas/1.11/sqlv2/ensaio/conferencia.md`.
- Registra no GOVERNANCA_LOG.
- Com o ensaio limpo, o responsável decide a parte C (aprovação do texto, pendência 1). Só então o v2 vai para `db/ops_kill.sql`, em commit próprio.
