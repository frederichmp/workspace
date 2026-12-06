-- B6 (plano 1.11-pendentes-9b): controle do padrao da 0.4 sobre frases de teste no dual, SO LEITURA.
-- As frases sao montadas por concatenacao, para que o cursor desta consulta nao traga a chamada.
SET ECHO OFF
WHENEVER SQLERROR EXIT FAILURE ROLLBACK
WHENEVER OSERROR EXIT FAILURE ROLLBACK
@C:\app\oracle\conn_startup_diag.sql
SET PAGESIZE 100 LINESIZE 200 TRIMSPOOL ON FEEDBACK ON
COLUMN caso FORMAT A40
COLUMN resultado FORMAT A10
SPOOL b6_controle_padrao.txt
SELECT USER AS conta, TO_CHAR(SYSTIMESTAMP, 'YYYY-MM-DD HH24:MI:SS') AS hora FROM dual;
WITH frases AS (
  SELECT 'chamada com dono' AS caso, 'BEGIN ops_owner.pkg_ops' || '_kill.kill' || '_session(1, 2, 3, 4); END;' AS texto, 'CASA' AS esperado FROM dual UNION ALL
  SELECT 'chamada com quebra antes do ponto', 'BEGIN PKG_OPS' || '_KILL' || CHR(10) || '  .KILL' || '_SESSION(:a, :b, :c, :d); END;', 'CASA' FROM dual UNION ALL
  SELECT 'chamada com tab e espaco', 'begin pkg_ops' || '_kill .' || CHR(9) || 'kill' || '_session(1,2,3,4); end;', 'CASA' FROM dual UNION ALL
  SELECT '0.1 da pre-checagem', 'SELECT owner, name, type FROM dba_dependencies WHERE referenced_name = ''PKG_OPS' || '_KILL''', 'NAO CASA' FROM dual UNION ALL
  SELECT 'S1 da pre-checagem', 'SELECT COUNT(*) FROM SYS.DBA_ARGUMENTS WHERE PACKAGE_NAME = ''PKG_OPS' || '_KILL'' AND OBJECT_NAME = ''KILL' || '_SESSION''', 'NAO CASA' FROM dual UNION ALL
  SELECT 'texto da propria 0.4', 'WHERE x LIKE ''%PKG'' || ''\_OPS\_KILL.KILL\_SESSION%'' ESCAPE ''\''', 'NAO CASA' FROM dual UNION ALL
  SELECT 'outro pacote parecido', 'BEGIN pkg_ops' || '_killer.kill' || '_session(1); END;', 'NAO CASA' FROM dual
)
SELECT caso,
       CASE WHEN UPPER(TRANSLATE(texto, 'x' || CHR(9) || CHR(10) || CHR(13) || ' ', 'x'))
                 LIKE '%PKG' || '\_OPS\_KILL.KILL\_SESSION%' ESCAPE '\' THEN 'CASA' ELSE 'NAO CASA' END AS resultado,
       esperado
  FROM frases;
SPOOL OFF
EXIT
