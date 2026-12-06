SET ECHO OFF
WHENEVER SQLERROR EXIT FAILURE ROLLBACK
WHENEVER OSERROR EXIT FAILURE ROLLBACK
@C:\app\oracle\conn_startup_diag.sql
SET PAGESIZE 50 LINESIZE 200 FEEDBACK ON
SELECT inst_id, sid, serial#, username, status, TO_CHAR(logon_time,'YYYY-MM-DD HH24:MI:SS') logon FROM gv$session WHERE inst_id = 1 AND sid = 307 AND serial# = 932;
EXIT
