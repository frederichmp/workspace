-- Kill manual de fechamento da janela, JANELA A (plano 1.11-janela-lacunas, L1; A2 do ensaio 4.1).
-- Usar SO se o pytest do passo 7 do roteiro_janela.md nao puder rodar.
-- Conectar como STARTUP_DIAG. Esta sessao e o ALVO DESCARTAVEL: deixar aberta ate o fim.
-- Abrir as janelas A, B e C do SQL*Plus na MESMA pasta: o defs.sql gerado aqui e lido por B e C.
-- SO LEITURA: le a propria linha em GV$SESSION e grava os 7 DEFINE em defs.sql, sem digitacao (P1-a).
-- Valor com aspas simples ou duplas nao e suportado: nesse caso a consulta nao devolve linha, o defs.sql
-- sai vazio e a janela B para nas sentinelas (o bloco nao compila).
-- Cabecalho comum da janela (plano 1.11-janela-gemini, G1): erro de SO (SPOOL ou @ que falha) ou de SQL encerra o
-- SQL*Plus; substituicao sempre com & e sem caractere de escape, qualquer que seja o login.sql ou a sessao anterior.
WHENEVER OSERROR EXIT FAILURE
WHENEVER SQLERROR EXIT FAILURE ROLLBACK
SET DEFINE ON
SET ESCAPE OFF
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
   AND INSTR(username || program || machine, '''') = 0;
SPOOL OFF
SET HEADING ON
SET FEEDBACK ON
SET PAGESIZE 100
PROMPT defs.sql gerado. Conferir o conteudo abaixo e deixar ESTA janela aberta (ela e o alvo).
HOST type defs.sql
