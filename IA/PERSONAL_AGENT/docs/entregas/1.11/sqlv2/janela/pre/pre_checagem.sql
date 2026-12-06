-- J3 (plano 1.11-v2-db-e-janela): pre-checagem da janela, SO LEITURA, no MODELO.
-- Passos 0 e 1 copiados de ops_kill_v2_migracao_parte1.sql (linhas 9-60 e 64-68);
-- bloco S1 copiado de rollback_ops_kill_v1.sql. Nenhum ALTER, GRANT, DDL ou kill.
SET ECHO OFF
WHENEVER SQLERROR EXIT FAILURE ROLLBACK
WHENEVER OSERROR EXIT FAILURE ROLLBACK
@C:\app\oracle\conn_startup_diag.sql
SET PAGESIZE 100 LINESIZE 200 TRIMSPOOL ON
SPOOL pre_parte1.txt
SET ECHO ON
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
--     B6 (plano 1.11-pendentes-9b): procura a CHAMADA (PKG_OPS_KILL.KILL_SESSION, sem espaco, tab ou quebra
--     de linha), nao qualquer mencao ao pacote. O padrao e montado por concatenacao para nao casar com o texto
--     desta consulta; as demais consultas desta pre-checagem e o SQL recursivo delas (DS_SVC, KU$) nunca trazem
--     a chamada. Nenhuma conta e excluida alem de STARTUP_KILL e STARTUPADMIN: STARTUP_DIAG nunca chama o pacote.
--     A2 (plano 1.11-pos-revisao-9b, emenda E1): a coluna e o sql_fulltext, porque o sql_text guarda so os 1000
--     primeiros caracteres; os brancos e a aspa dupla (CHR(34), identificadores entre aspas) saem por REPLACE
--     encadeado, porque o TRANSLATE converte o CLOB em VARCHAR2 e da ORA-22835 acima de 4000 caracteres.
--     Em producao, a 0.4 e so indicio: o gv$sql ve apenas o que ainda esta no shared pool.
SELECT DISTINCT inst_id, parsing_schema_name FROM gv$sql
 WHERE UPPER(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(sql_fulltext, CHR(9)), CHR(10)), CHR(13)), ' '), CHR(34)))
       LIKE '%PKG' || '\_OPS\_KILL.KILL\_SESSION%' ESCAPE '\'
   AND parsing_schema_name NOT IN ('STARTUP_KILL', 'STARTUPADMIN');
-- 0.5 Privilegios de sistema do OPS_OWNER (documentar; ALTER SYSTEM nao esta em db/ops_kill.sql)
SELECT privilege FROM dba_sys_privs WHERE grantee = 'OPS_OWNER';
-- 0.6 UTL_RAW executavel pelo OPS_OWNER (a v2 usa UTL_RAW.CAST_TO_RAW; esperado: PUBLIC ou OPS_OWNER)
SELECT grantee, privilege FROM dba_tab_privs
 WHERE owner = 'SYS' AND table_name = 'UTL_RAW' AND grantee IN ('PUBLIC', 'OPS_OWNER');

-- Colunas v2 (esperado: ALVO_LOGON_TIME DATE, CAMPOS_DIVERGENTES VARCHAR2(64), REF_APROVACAO VARCHAR2(64), NULLABLE = Y)
SELECT column_name, data_type, data_length, nullable FROM dba_tab_columns
 WHERE owner = 'OPS_OWNER' AND table_name = 'OPS_KILL_AUDIT'
   AND column_name IN ('ALVO_LOGON_TIME', 'REF_APROVACAO', 'CAMPOS_DIVERGENTES') ORDER BY column_name;
-- Estado do pacote: S1 do rollback (esperado: passa; v1 VALID com 4 argumentos)
SET SERVEROUTPUT ON
DECLARE
  v_validos PLS_INTEGER;
  v_args    PLS_INTEGER;
  v_args_ok PLS_INTEGER;
BEGIN
  SELECT COUNT(*) INTO v_validos FROM sys.dba_objects
   WHERE owner = 'OPS_OWNER' AND object_name = 'PKG_OPS_KILL'
     AND object_type IN ('PACKAGE', 'PACKAGE BODY') AND status = 'VALID';
  SELECT COUNT(*), COUNT(CASE WHEN overload IS NULL AND defaulted = 'N' THEN 1 END)
    INTO v_args, v_args_ok FROM sys.dba_arguments
   WHERE owner = 'OPS_OWNER' AND package_name = 'PKG_OPS_KILL' AND object_name = 'KILL_SESSION'
     AND data_level = 0;
  IF v_validos <> 2 OR v_args <> 4 OR v_args_ok <> 4 THEN
    RAISE_APPLICATION_ERROR(-20001, 'PKG_OPS_KILL: esperado spec e body VALID e KILL_SESSION com 4 argumentos. PARAR.');
  END IF;
END;
/
PROMPT PRE_S1_V1_OK
SPOOL OFF
SET ECHO OFF
SET FEEDBACK OFF
SPOOL pre_backup_dbms_metadata.sql
SET LONG 200000 PAGESIZE 0 LINESIZE 32767
SELECT DBMS_METADATA.GET_DDL('PACKAGE_SPEC', 'PKG_OPS_KILL', 'OPS_OWNER') FROM dual;
SELECT DBMS_METADATA.GET_DDL('PACKAGE_BODY', 'PKG_OPS_KILL', 'OPS_OWNER') FROM dual;
SELECT DBMS_METADATA.GET_DDL('TABLE', 'OPS_KILL_AUDIT', 'OPS_OWNER') FROM dual;
SELECT DBMS_METADATA.GET_DEPENDENT_DDL('OBJECT_GRANT', 'PKG_OPS_KILL', 'OPS_OWNER') FROM dual;
SPOOL OFF
EXIT
