SET ECHO OFF
WHENEVER OSERROR EXIT FAILURE
WHENEVER SQLERROR EXIT FAILURE ROLLBACK
@C:\app\oracle\conn_startupadmin.sql
SELECT USER AS conta FROM dual;
@t0_janela.sql
SPOOL j4_parte2.txt
@ops_kill_v2_migracao_parte2.sql
SPOOL OFF
EXIT
