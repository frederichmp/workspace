SET ECHO OFF
WHENEVER OSERROR EXIT FAILURE
WHENEVER SQLERROR EXIT FAILURE ROLLBACK
@C:\app\oracle\conn_startupadmin.sql
SET LINESIZE 400 PAGESIZE 200
SPOOL jrb_4_conferencia_janela_depois.txt
SELECT USER AS conta, SYSTIMESTAMP AS hora FROM dual;
@conferencia_janela.sql
SPOOL OFF
SET FEEDBACK OFF
SPOOL jrb_5_estado.txt
SELECT object_type, status, TO_CHAR(last_ddl_time,'YYYY-MM-DD HH24:MI:SS') last_ddl FROM dba_objects WHERE owner='OPS_OWNER' AND object_name='PKG_OPS_KILL' ORDER BY 1;
SELECT COUNT(*) AS argumentos_kill_session FROM dba_arguments WHERE owner='OPS_OWNER' AND package_name='PKG_OPS_KILL' AND object_name='KILL_SESSION' AND data_level=0;
SELECT COUNT(*) AS dba_errors FROM dba_errors WHERE owner='OPS_OWNER' AND name='PKG_OPS_KILL';
SELECT grantee, privilege FROM dba_tab_privs WHERE owner='OPS_OWNER' AND table_name='PKG_OPS_KILL';
SELECT COUNT(*) AS sessoes_startup_diag FROM gv$session WHERE username='STARTUP_DIAG';
SPOOL OFF
EXIT
