-- Kill manual de fechamento da janela, JANELA A (plano 1.11-janela-lacunas, L1; A2 do ensaio 4.1).
-- Usar SO se o pytest do passo 7 do roteiro_janela.md nao puder rodar.
-- Conectar como STARTUP_DIAG. Esta sessao e o ALVO DESCARTAVEL: deixar aberta ate o fim.
-- Abrir as janelas A, B e C do SQL*Plus na MESMA pasta: o defs.sql gerado aqui e lido por B e C.
-- SO LEITURA: le a propria linha em GV$SESSION e grava os 7 DEFINE em defs.sql, sem digitacao (P1-a).
-- Valor com aspas simples ou duplas, & (CHR(38)) ou quebra de linha (CHR(10), CHR(13)) nao e suportado, e a conta
-- tem de ser STARTUP_DIAG (G3 do plano 1.11-janela-gemini, decisao 3): fora disso a consulta nao devolve linha, o
-- defs.sql sai vazio e a janela B para na trava de conta (-20005).
-- Cabecalho comum da janela (plano 1.11-janela-gemini, G1): erro de SO (SPOOL ou @ que falha) ou de SQL encerra o
-- SQL*Plus; substituicao sempre com & e sem caractere de escape, qualquer que seja o login.sql ou a sessao anterior.
-- Tela ligada e sem eco (R3 do C7 de 1.11-janela-gemini): um login.sql com SET TERMOUT OFF
-- esconderia os valores e o ponto de parada.
WHENEVER OSERROR EXIT FAILURE
WHENEVER SQLERROR EXIT FAILURE ROLLBACK
SET DEFINE ON
SET ESCAPE OFF
SET TERMOUT ON
SET ECHO OFF
SET VERIFY OFF
SET HEADING OFF
SET FEEDBACK OFF
SET PAGESIZE 0
SET LINESIZE 1000
SET TRIMSPOOL ON
SPOOL defs.sql
SELECT 'DEFINE inst_id = ' || inst_id || CHR(10)
    || 'DEFINE sid = ' || sid || CHR(10)
    || 'DEFINE serial = ' || serial# || CHR(10)
    || 'DEFINE username = "' || username || '"' || CHR(10)
    || 'DEFINE program = "' || program || '"' || CHR(10)
    || 'DEFINE machine = "' || machine || '"' || CHR(10)
    || 'DEFINE logon_time = "' || TO_CHAR(logon_time, 'YYYY-MM-DD HH24:MI:SS') || '"'
  FROM gv$session
 WHERE inst_id = SYS_CONTEXT('USERENV', 'INSTANCE')
   AND sid = SYS_CONTEXT('USERENV', 'SID')
   AND INSTR(username || program || machine, '"') = 0
   AND INSTR(username || program || machine, '''') = 0
   AND INSTR(username || program || machine, CHR(38)) = 0
   AND INSTR(username || program || machine, CHR(10)) = 0
   AND INSTR(username || program || machine, CHR(13)) = 0
   AND username = 'STARTUP_DIAG';
SPOOL OFF
SET HEADING ON
SET FEEDBACK ON
SET PAGESIZE 100
PROMPT defs.sql gerado. Conferir o conteudo abaixo e deixar ESTA janela aberta (ela e o alvo).
HOST type defs.sql
