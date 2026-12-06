-- A2 (plano 1.11-pos-revisao-9b, P4): investigacao, SO LEITURA, de qual forma da 0.4 aceita CLOB acima de 4000.
-- O texto de teste tem 5200+ caracteres com a chamada no fim, entre aspas; montado por concatenacao.
SET ECHO OFF
WHENEVER OSERROR EXIT FAILURE ROLLBACK
@C:\app\oracle\conn_startup_diag.sql
SET PAGESIZE 100 LINESIZE 200 TRIMSPOOL ON FEEDBACK ON
WHENEVER SQLERROR CONTINUE
SPOOL a2_clob_investigacao.txt
SELECT USER AS conta, TO_CHAR(SYSTIMESTAMP, 'YYYY-MM-DD HH24:MI:SS') AS hora FROM dual;
PROMPT == C1: UPPER(TRANSLATE(clob, ..., 'x')) LIKE (forma aprovada)
SELECT CASE WHEN UPPER(TRANSLATE(c, 'x' || CHR(9) || CHR(10) || CHR(13) || ' ' || CHR(34), 'x'))
                 LIKE '%PKG' || '\_OPS\_KILL.KILL\_SESSION%' ESCAPE '\' THEN 'CASA' ELSE 'NAO CASA' END AS c1
  FROM (SELECT TO_CLOB(RPAD('x', 4000, 'x')) || TO_CLOB(RPAD('x', 1200, 'x')) || TO_CLOB(' BEGIN ' || CHR(34) || 'PKG_OPS' || '_KILL' || CHR(34) || ' . ' || CHR(34) || 'KILL' || '_SESSION' || CHR(34) || '(1); END;') AS c FROM dual);
PROMPT == C2: UPPER(REPLACE encadeado (tab, LF, CR, espaco, aspa)) LIKE
SELECT CASE WHEN UPPER(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(c, CHR(9)), CHR(10)), CHR(13)), ' '), CHR(34)))
                 LIKE '%PKG' || '\_OPS\_KILL.KILL\_SESSION%' ESCAPE '\' THEN 'CASA' ELSE 'NAO CASA' END AS c2
  FROM (SELECT TO_CLOB(RPAD('x', 4000, 'x')) || TO_CLOB(RPAD('x', 1200, 'x')) || TO_CLOB(' BEGIN ' || CHR(34) || 'PKG_OPS' || '_KILL' || CHR(34) || ' . ' || CHR(34) || 'KILL' || '_SESSION' || CHR(34) || '(1); END;') AS c FROM dual);
PROMPT == C2b: a mesma forma C2, chamada no inicio (controle de que casa em texto curto)
SELECT CASE WHEN UPPER(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(c, CHR(9)), CHR(10)), CHR(13)), ' '), CHR(34)))
                 LIKE '%PKG' || '\_OPS\_KILL.KILL\_SESSION%' ESCAPE '\' THEN 'CASA' ELSE 'NAO CASA' END AS c2b
  FROM (SELECT TO_CLOB('begin pkg_ops' || '_kill .' || CHR(9) || 'kill' || '_session(1); end;') AS c FROM dual);
PROMPT == C2c: a mesma forma C2, outro pacote parecido (esperado NAO CASA)
SELECT CASE WHEN UPPER(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(c, CHR(9)), CHR(10)), CHR(13)), ' '), CHR(34)))
                 LIKE '%PKG' || '\_OPS\_KILL.KILL\_SESSION%' ESCAPE '\' THEN 'CASA' ELSE 'NAO CASA' END AS c2c
  FROM (SELECT TO_CLOB(RPAD('x', 5000, 'x')) || TO_CLOB(' BEGIN pkg_ops' || '_killer.kill' || '_session(1); END;') AS c FROM dual);
PROMPT == C3: a forma C2 sobre o gv$sql inteiro, com o tempo (esperado: no rows; so leitura)
SET TIMING ON
SELECT DISTINCT inst_id, parsing_schema_name FROM gv$sql
 WHERE UPPER(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(sql_fulltext, CHR(9)), CHR(10)), CHR(13)), ' '), CHR(34)))
       LIKE '%PKG' || '\_OPS\_KILL.KILL\_SESSION%' ESCAPE '\'
   AND parsing_schema_name NOT IN ('STARTUP_KILL', 'STARTUPADMIN');
SET TIMING OFF
SPOOL OFF
EXIT
