-- A2 com a emenda E1 (REPLACE encadeado; plano 1.11-pos-revisao-9b, P4): controle do padrao da 0.4 sobre frases de teste no dual, SO LEITURA.
-- Copia do b6_controle_padrao.sql (plano 1.11-pendentes-9b) com o TRANSLATE novo (CHR(34)) e 2 casos novos.
-- As frases sao montadas por concatenacao, para que o cursor desta consulta nao traga a chamada.
-- A coluna como_sql_text aplica o padrao aos 1000 primeiros caracteres (o que o sql_text guarda).
SET ECHO OFF
WHENEVER SQLERROR EXIT FAILURE ROLLBACK
WHENEVER OSERROR EXIT FAILURE ROLLBACK
@C:\app\oracle\conn_startup_diag.sql
SET PAGESIZE 100 LINESIZE 200 TRIMSPOOL ON FEEDBACK ON
COLUMN caso FORMAT A40
COLUMN resultado FORMAT A10
COLUMN esperado FORMAT A10
COLUMN como_sql_text FORMAT A13
COLUMN esperado_sql_text FORMAT A17
SPOOL a2e1_controle_padrao.txt
SELECT USER AS conta, TO_CHAR(SYSTIMESTAMP, 'YYYY-MM-DD HH24:MI:SS') AS hora FROM dual;
WITH frases AS (
  SELECT 'chamada com dono' AS caso, 'BEGIN ops_owner.pkg_ops' || '_kill.kill' || '_session(1, 2, 3, 4); END;' AS texto, 'CASA' AS esperado, 'CASA' AS esperado_sql_text FROM dual UNION ALL
  SELECT 'chamada com quebra antes do ponto', 'BEGIN PKG_OPS' || '_KILL' || CHR(10) || '  .KILL' || '_SESSION(:a, :b, :c, :d); END;', 'CASA', 'CASA' FROM dual UNION ALL
  SELECT 'chamada com tab e espaco', 'begin pkg_ops' || '_kill .' || CHR(9) || 'kill' || '_session(1,2,3,4); end;', 'CASA', 'CASA' FROM dual UNION ALL
  SELECT '0.1 da pre-checagem', 'SELECT owner, name, type FROM dba_dependencies WHERE referenced_name = ''PKG_OPS' || '_KILL''', 'NAO CASA', 'NAO CASA' FROM dual UNION ALL
  SELECT 'S1 da pre-checagem', 'SELECT COUNT(*) FROM SYS.DBA_ARGUMENTS WHERE PACKAGE_NAME = ''PKG_OPS' || '_KILL'' AND OBJECT_NAME = ''KILL' || '_SESSION''', 'NAO CASA', 'NAO CASA' FROM dual UNION ALL
  SELECT 'texto da propria 0.4', 'WHERE x LIKE ''%PKG'' || ''\_OPS\_KILL.KILL\_SESSION%'' ESCAPE ''\''', 'NAO CASA', 'NAO CASA' FROM dual UNION ALL
  SELECT 'outro pacote parecido', 'BEGIN pkg_ops' || '_killer.kill' || '_session(1); END;', 'NAO CASA', 'NAO CASA' FROM dual UNION ALL
  SELECT 'A2: identificadores entre aspas', 'BEGIN ' || CHR(34) || 'OPS_OWNER' || CHR(34) || '.' || CHR(34) || 'PKG_OPS' || '_KILL' || CHR(34) || '.' || CHR(34) || 'KILL' || '_SESSION' || CHR(34) || '(1, 2, 3, 4); END;', 'CASA', 'CASA' FROM dual UNION ALL
  SELECT 'A2: chamada depois do caractere 1000', RPAD('x', 1200, 'x') || ' BEGIN pkg_ops' || '_kill.kill' || '_session(1, 2, 3, 4); END;', 'CASA', 'NAO CASA' FROM dual
)
SELECT caso,
       CASE WHEN UPPER(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(TO_CLOB(texto), CHR(9)), CHR(10)), CHR(13)), ' '), CHR(34)))
                 LIKE '%PKG' || '\_OPS\_KILL.KILL\_SESSION%' ESCAPE '\' THEN 'CASA' ELSE 'NAO CASA' END AS resultado,
       esperado,
       CASE WHEN UPPER(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(SUBSTR(texto, 1, 1000), CHR(9)), CHR(10)), CHR(13)), ' '), CHR(34)))
                 LIKE '%PKG' || '\_OPS\_KILL.KILL\_SESSION%' ESCAPE '\' THEN 'CASA' ELSE 'NAO CASA' END AS como_sql_text,
       esperado_sql_text
  FROM frases;
SPOOL OFF
EXIT
