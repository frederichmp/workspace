-- Kill manual de fechamento da janela, JANELA C (plano 1.11-janela-lacunas, L1). SO LEITURA.
-- Conectar como STARTUPADMIN, na MESMA pasta, depois de B_chama.sql (que gravou ref.sql).
-- Esperado: 1 linha ENCERRADA (campos_divergentes nulo) e a sessao alvo ausente em GV$SESSION.
SET VERIFY OFF
SET PAGESIZE 100
SET LINESIZE 200
@defs.sql
@ref.sql
PROMPT Auditoria da chamada (esperado: 1 linha, ENCERRADA, campos_divergentes nulo):
SELECT status_codigo, campos_divergentes, alvo_username, TO_CHAR(alvo_logon_time, 'YYYY-MM-DD HH24:MI:SS') AS alvo_logon
  FROM ops_owner.ops_kill_audit
 WHERE ref_aprovacao = '&ref';
PROMPT Sessao alvo em GV$SESSION (esperado: no rows selected):
SELECT inst_id, sid, serial#, status FROM gv$session
 WHERE inst_id = &inst_id AND sid = &sid AND serial# = &serial;
