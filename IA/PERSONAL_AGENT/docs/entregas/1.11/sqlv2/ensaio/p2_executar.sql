-- Ensaio 4.1, passo 2 (roteiro_ensaio_4_1.md). SO LEITURA. Executar no SQL*Plus como STARTUPADMIN, no MODELO.
-- Gerado pela sessao principal (claude-opus-5-5) em 2026-11-30: linhas 9 a 70 copiadas literalmente de
-- docs/entregas/1.11/item6/ops_kill_v2_migracao_parte1.sql (passos 0 e 1). O passo 2 (ALTER TABLE) NAO entra:
-- ja aplicado em 2026-11-17. Mais a conferencia das colunas e o status do pacote.

SPOOL "<WORKSPACE>\IA\PERSONAL_AGENT\docs\entregas\1.11\sqlv2\ensaio\p2_parte1.txt"
WHENEVER SQLERROR EXIT FAILURE ROLLBACK
SET ECHO ON

-- ============================================================================
-- PASSO 0 — Pré-condições (só leitura). Qualquer resultado inesperado: PARAR.
-- ============================================================================
-- 0.1 Nenhum outro objeto depende do pacote (esperado: só PACKAGE BODY OPS_OWNER.PKG_OPS_KILL)
SELECT owner, name, type FROM dba_dependencies
 WHERE referenced_owner = 'OPS_OWNER' AND referenced_name = 'PKG_OPS_KILL';
-- 0.2a Só STARTUP_KILL tem EXECUTE no pacote (esperado: 1 linha, STARTUP_KILL / EXECUTE)
SELECT grantee, privilege FROM dba_tab_privs
 WHERE owner = 'OPS_OWNER' AND table_name = 'PKG_OPS_KILL';
-- 0.2b Quem pode executar qualquer procedure (documentar; esperado: só contas DBA conhecidas)
SELECT grantee FROM dba_sys_privs WHERE privilege = 'EXECUTE ANY PROCEDURE' ORDER BY grantee;
-- 0.2c (= leitura 2, implantacao.md 7.3) Contas com EXECUTE ANY PROCEDURE EFETIVO, direto ou
--      herdado por papel (inclusive aninhado). 0.2b usa DBA_SYS_PRIVS e só mostra concessões diretas.
--      Esperado: nenhuma conta de aplicação (STARTUP_DIAG, STARTUP_KILL, contas READ/MUT).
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
-- 0.2d Privilégios de sistema e papéis DIRETOS das contas do fluxo de kill. Só concessões diretas:
--      o conjunto efetivo de STARTUP_KILL é confirmado pela leitura 1 (session_privs/session_roles,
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
-- 0.4 Chamadas recentes por outros usuários, em todas as instâncias (esperado: 0 linhas).
--     Só INDÍCIO: gv$sql vê apenas cursores ainda no shared pool.
SELECT DISTINCT inst_id, parsing_schema_name FROM gv$sql
 WHERE UPPER(sql_text) LIKE '%PKG_OPS_KILL%'
   AND parsing_schema_name NOT IN ('STARTUP_KILL', 'STARTUPADMIN');
-- 0.5 Privilégios de sistema do OPS_OWNER (documentar; ALTER SYSTEM não está em db/ops_kill.sql)
SELECT privilege FROM dba_sys_privs WHERE grantee = 'OPS_OWNER';
-- 0.6 UTL_RAW executável pelo OPS_OWNER (a v2 usa UTL_RAW.CAST_TO_RAW; esperado: PUBLIC ou OPS_OWNER)
SELECT grantee, privilege FROM dba_tab_privs
 WHERE owner = 'SYS' AND table_name = 'UTL_RAW' AND grantee IN ('PUBLIC', 'OPS_OWNER');

-- Conferencia das colunas (esperado: ALVO_LOGON_TIME DATE, CAMPOS_DIVERGENTES VARCHAR2(64),
-- REF_APROVACAO VARCHAR2(64), todas NULLABLE = Y)
SET PAGESIZE 100 LINESIZE 200
SELECT column_name, data_type, data_length, nullable FROM dba_tab_columns
 WHERE owner = 'OPS_OWNER' AND table_name = 'OPS_KILL_AUDIT'
   AND column_name IN ('ALVO_LOGON_TIME', 'REF_APROVACAO', 'CAMPOS_DIVERGENTES')
 ORDER BY column_name;
-- Status do pacote (esperado: PACKAGE e PACKAGE BODY VALID) e argumentos (esperado v1: 4 linhas)
SELECT object_type, status FROM dba_objects WHERE owner = 'OPS_OWNER' AND object_name = 'PKG_OPS_KILL';
SELECT argument_name, position, overload FROM dba_arguments
 WHERE owner = 'OPS_OWNER' AND package_name = 'PKG_OPS_KILL' AND object_name = 'KILL_SESSION' ORDER BY position;
SPOOL OFF

SET ECHO OFF
SPOOL "<WORKSPACE>\IA\PERSONAL_AGENT\docs\entregas\1.11\sqlv2\ensaio\p2_backup_dbms_metadata.sql"
-- ============================================================================
-- PASSO 1 — Backup do que está IMPLANTADO (salvar a saída fora do banco)
-- ============================================================================
SET LONG 200000 PAGESIZE 0 LINESIZE 32767
SELECT DBMS_METADATA.GET_DDL('PACKAGE_SPEC', 'PKG_OPS_KILL', 'OPS_OWNER') FROM dual;
SELECT DBMS_METADATA.GET_DDL('PACKAGE_BODY', 'PKG_OPS_KILL', 'OPS_OWNER') FROM dual;
SELECT DBMS_METADATA.GET_DDL('TABLE', 'OPS_KILL_AUDIT', 'OPS_OWNER') FROM dual;
SELECT DBMS_METADATA.GET_DEPENDENT_DDL('OBJECT_GRANT', 'PKG_OPS_KILL', 'OPS_OWNER') FROM dual;
-- Comparar spec/body com rollback_ops_kill_v1.sql (ignorando espaços). Se divergir: PARAR.
SET PAGESIZE 100 LINESIZE 200
SPOOL OFF
SET ECHO ON
PROMPT Passo 2 concluido. Trazer p2_parte1.txt e p2_backup_dbms_metadata.sql.
