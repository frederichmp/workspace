SET ECHO OFF
WHENEVER SQLERROR EXIT FAILURE ROLLBACK
WHENEVER OSERROR EXIT FAILURE ROLLBACK
@C:\app\oracle\conn_startup_diag.sql
SET PAGESIZE 100 LINESIZE 250 TRIMSPOOL ON
COLUMN texto FORMAT A110
COLUMN first_load_time FORMAT A19
COLUMN last_active FORMAT A19
SPOOL j1_04_investigacao.txt
SELECT /* j1_investigacao */ s.inst_id, s.parsing_schema_name, s.first_load_time,
       TO_CHAR(s.last_active_time,'YYYY-MM-DD HH24:MI:SS') AS last_active, s.executions,
       SUBSTR(REPLACE(s.sql_text, CHR(10), ' '), 1, 110) AS texto
  FROM gv$sql s
 WHERE UPPER(s.sql_text) LIKE '%PKG_OPS' || '_KILL%'
   AND s.parsing_schema_name NOT IN ('STARTUP_KILL', 'STARTUPADMIN')
 ORDER BY s.last_active_time;
SPOOL OFF
EXIT
