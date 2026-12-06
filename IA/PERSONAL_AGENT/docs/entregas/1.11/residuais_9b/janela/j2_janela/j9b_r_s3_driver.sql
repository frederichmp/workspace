SET ECHO OFF
WHENEVER OSERROR EXIT FAILURE
WHENEVER SQLERROR EXIT FAILURE ROLLBACK
@C:\app\oracle\conn_startupadmin.sql
SET LINESIZE 250 PAGESIZE 100
SPOOL j9b_conferencia_r_s3.txt
SELECT USER AS conta, SYSTIMESTAMP AS hora FROM dual;
@"C:\Users\<usuario>\OneDrive - <organizacao>\Workspace\IA\PERSONAL_AGENT\docs\entregas\1.11\sqlv2\conferencia_r_s3\conferencia_r_s3.sql"
SPOOL OFF
EXIT
