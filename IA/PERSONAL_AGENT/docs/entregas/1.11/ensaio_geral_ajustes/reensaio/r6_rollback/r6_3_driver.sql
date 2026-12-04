SET ECHO OFF
WHENEVER OSERROR EXIT FAILURE
WHENEVER SQLERROR EXIT FAILURE ROLLBACK
@C:\app\oracle\conn_startupadmin.sql
SELECT USER AS conta FROM dual;
SPOOL r6_3_rollback.txt
@rollback_ops_kill_v1.sql
SPOOL OFF
EXIT
