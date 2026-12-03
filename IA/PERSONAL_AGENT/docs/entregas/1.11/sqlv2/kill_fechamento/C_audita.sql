-- Kill manual de fechamento da janela, JANELA C (plano 1.11-janela-lacunas, L1). SO LEITURA.
-- Conectar como STARTUPADMIN, na MESMA pasta, depois de B_chama.sql (que gravou ref.sql antes da chamada).
-- Esperado: 1 linha ENCERRADA (campos_divergentes nulo) e a sessao alvo ausente em GV$SESSION.
-- Sentinelas (C7, F1): sem defs.sql ou ref.sql, o @ falha e o cabecalho comum (G1) encerra o SQL*Plus; nada e
-- perguntado (C7 de 1.11-janela-gemini, F5).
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
SET PAGESIZE 100
SET LINESIZE 200
DEFINE ref = NAO_DEFINIDO
DEFINE inst_id = NAO_DEFINIDO
DEFINE sid = NAO_DEFINIDO
DEFINE serial = NAO_DEFINIDO
@defs.sql
@ref.sql
PROMPT Valores usados (ref, inst_id, sid, serial; NAO_DEFINIDO: parar e usar conferencia_r_s3/conferencia_janela.sql):
DEFINE ref
DEFINE inst_id
DEFINE sid
DEFINE serial
PROMPT Auditoria da chamada (esperado: 1 linha, ENCERRADA, campos_divergentes nulo):
SELECT status_codigo, campos_divergentes, alvo_username, TO_CHAR(alvo_logon_time, 'YYYY-MM-DD HH24:MI:SS') AS alvo_logon
  FROM ops_owner.ops_kill_audit
 WHERE ref_aprovacao = '&ref';
PROMPT Sessao alvo em GV$SESSION (esperado: no rows selected):
SELECT inst_id, sid, serial#, status FROM gv$session
 WHERE inst_id = &inst_id AND sid = &sid AND serial# = &serial;
