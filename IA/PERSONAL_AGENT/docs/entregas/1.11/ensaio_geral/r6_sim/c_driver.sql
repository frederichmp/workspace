SET ECHO OFF
@C:\app\oracle\conn_startupadmin.sql
SELECT USER AS conta FROM dual;
SET LINESIZE 250
SPOOL c_audita.txt
@C_audita.sql
SPOOL OFF
EXIT
