-- PROPOSTA (tarefa 1.11, item 6) - PENDENTE APROVACAO. NAO EXECUTAR.
-- Migracao v1 -> v2, PARTE 1 de 2: pre-condicoes, backup e colunas novas.
-- Executar como STARTUPADMIN, primeiro no MODELO. Ver implantacao.md.
-- Esta parte NAO altera o pacote: o kill v1 continua disponivel.
-- Ao fim, o operador avalia as saidas. So entao, e so se tudo estiver como esperado,
-- executa a PARTE 2 (arquivo separado de proposito: a troca da spec nao roda
-- junto se uma pre-condicao falhar).

WHENEVER SQLERROR EXIT FAILURE ROLLBACK
SET ECHO ON

-- ============================================================================
-- PASSO 0 - Pre-condicoes (so leitura). Qualquer resultado inesperado: PARAR.
-- ============================================================================
-- 0.1 Nenhum outro objeto depende do pacote (esperado: so PACKAGE BODY OPS_OWNER.PKG_OPS_KILL)
SELECT owner, name, type FROM dba_dependencies
 WHERE referenced_owner = 'OPS_OWNER' AND referenced_name = 'PKG_OPS_KILL';
-- 0.2a So STARTUP_KILL tem EXECUTE no pacote (esperado: 1 linha, STARTUP_KILL / EXECUTE)
SELECT grantee, privilege FROM dba_tab_privs
 WHERE owner = 'OPS_OWNER' AND table_name = 'PKG_OPS_KILL';
-- 0.2b Quem pode executar qualquer procedure (documentar; esperado: so contas DBA conhecidas)
SELECT grantee FROM dba_sys_privs WHERE privilege = 'EXECUTE ANY PROCEDURE' ORDER BY grantee;
-- 0.2c (= leitura 2, implantacao.md 7.3) Contas com EXECUTE ANY PROCEDURE EFETIVO, direto ou
--      herdado por papel (inclusive aninhado). 0.2b usa DBA_SYS_PRIVS e so mostra concessoes diretas.
--      Esperado: nenhuma conta de aplicacao (STARTUP_DIAG, STARTUP_KILL, contas READ/MUT).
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
-- 0.2d Privilegios de sistema e papeis DIRETOS das contas do fluxo de kill. So concessoes diretas:
--      o conjunto efetivo de STARTUP_KILL e confirmado pela leitura 1 (session_privs/session_roles,
--      conectado como STARTUP_KILL; implantacao.md 7.3), fora deste script.
SELECT grantee, privilege FROM dba_sys_privs
 WHERE grantee IN ('STARTUP_DIAG', 'STARTUP_KILL', 'OPS_OWNER') ORDER BY grantee, privilege;
SELECT grantee, granted_role FROM dba_role_privs
 WHERE grantee IN ('STARTUP_DIAG', 'STARTUP_KILL', 'OPS_OWNER') ORDER BY grantee, granted_role;
-- 0.3 Nenhum job ou programa chama o pacote (esperado: 0 linhas em cada)
SELECT owner, job_name FROM dba_scheduler_jobs
 WHERE UPPER(job_action) LIKE '%PKG_OPS_KILL%';
SELECT owner, program_name FROM dba_scheduler_programs
 WHERE UPPER(program_action) LIKE '%PKG_OPS_KILL%';
SELECT job, log_user FROM dba_jobs
 WHERE UPPER(what) LIKE '%PKG_OPS_KILL%';
-- 0.4 Chamadas recentes por outros usuarios, em todas as instancias (esperado: 0 linhas).
--     So INDICIO: gv$sql ve apenas cursores ainda no shared pool.
SELECT DISTINCT inst_id, parsing_schema_name FROM gv$sql
 WHERE UPPER(sql_text) LIKE '%PKG_OPS_KILL%'
   AND parsing_schema_name NOT IN ('STARTUP_KILL', 'STARTUPADMIN');
-- 0.5 Privilegios de sistema do OPS_OWNER (documentar; ALTER SYSTEM nao esta em db/ops_kill.sql)
SELECT privilege FROM dba_sys_privs WHERE grantee = 'OPS_OWNER';
-- 0.6 UTL_RAW executavel pelo OPS_OWNER (a v2 usa UTL_RAW.CAST_TO_RAW; esperado: PUBLIC ou OPS_OWNER)
SELECT grantee, privilege FROM dba_tab_privs
 WHERE owner = 'SYS' AND table_name = 'UTL_RAW' AND grantee IN ('PUBLIC', 'OPS_OWNER');

-- ============================================================================
-- PASSO 1 - Backup do que esta IMPLANTADO (salvar a saida fora do banco)
-- ============================================================================
SET LONG 200000 PAGESIZE 0 LINESIZE 32767
SELECT DBMS_METADATA.GET_DDL('PACKAGE_SPEC', 'PKG_OPS_KILL', 'OPS_OWNER') FROM dual;
SELECT DBMS_METADATA.GET_DDL('PACKAGE_BODY', 'PKG_OPS_KILL', 'OPS_OWNER') FROM dual;
SELECT DBMS_METADATA.GET_DDL('TABLE', 'OPS_KILL_AUDIT', 'OPS_OWNER') FROM dual;
SELECT DBMS_METADATA.GET_DEPENDENT_DDL('OBJECT_GRANT', 'PKG_OPS_KILL', 'OPS_OWNER') FROM dual;
-- Comparar spec/body com rollback_ops_kill_v1.sql por lexemas (S2): gravar a saida deste PASSO 1 num
-- spool proprio e, na raiz do projeto, rodar
--   python -I tools/comparar_sql_tokens.py --blocos-pkg --metadata <spool do PASSO 1> docs/entregas/1.11/item6/rollback_ops_kill_v1.sql
-- Esperado: IGUAIS (codigo 0). DIFERENTES (1) ou ERRO (2): PARAR.
SET PAGESIZE 100 LINESIZE 200

-- ============================================================================
-- PASSO 2 - Colunas novas (aditivas, anulaveis). O kill v1 continua funcionando.
-- ============================================================================
ALTER TABLE ops_owner.ops_kill_audit ADD (
  alvo_logon_time     DATE,
  ref_aprovacao       VARCHAR2(64),
  campos_divergentes  VARCHAR2(64)
);
-- (PACKAGE VALID; PACKAGE BODY VALID). Se o BODY ficou INVALID:
--   ALTER PACKAGE ops_owner.pkg_ops_kill COMPILE BODY;
SELECT object_type, status FROM dba_objects
 WHERE owner = 'OPS_OWNER' AND object_name = 'PKG_OPS_KILL';

-- FIM DA PARTE 1. Avaliar as saidas acima antes de executar a PARTE 2.
