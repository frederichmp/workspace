-- Conferencia do resultado desconhecido NA JANELA (plano 1.11-janela-lacunas, correcao do C7, F3). SO LEITURA.
-- Quando usar: o pytest do passo 7 ou o B_chama.sql (fechamento manual A2) deu resultado desconhecido, ERRO_ORACLE
-- ou erro durante a chamada. Nesses casos nao ha linha no kill_approval.log (a chamada nao passa pelo fluxo HITL),
-- entao o gerador do R-S3 nao serve. Sem digitacao: lista TODA tentativa registrada em OPS_KILL_AUDIT desde a
-- instalacao atual do pacote (LAST_DDL_TIME de PKG_OPS_KILL) e cruza cada uma com GV$SESSION pelo trio completo.
-- Conectar como STARTUPADMIN.
-- Cabecalho comum da janela (plano 1.11-janela-gemini, G1): erro de SO (SPOOL ou @ que falha) ou de SQL encerra o
-- SQL*Plus; substituicao sempre com & e sem caractere de escape, qualquer que seja o login.sql ou a sessao anterior.
WHENEVER OSERROR EXIT FAILURE
WHENEVER SQLERROR EXIT FAILURE ROLLBACK
SET DEFINE ON
SET ESCAPE OFF
SET PAGESIZE 100
SET LINESIZE 250
PROMPT Instalacao atual do pacote (as tentativas listadas sao as registradas depois dela):
SELECT object_type, status, TO_CHAR(last_ddl_time, 'YYYY-MM-DD HH24:MI:SS') AS last_ddl_time
  FROM sys.dba_objects WHERE owner = 'OPS_OWNER' AND object_name = 'PKG_OPS_KILL';
-- Ancora (plano 1.11-janela-ajustes, J3): a mesma expressao do filtro da lista, exibida antes dela e em cada linha.
PROMPT Ancora usada no filtro (MAX de LAST_DDL_TIME de PKG_OPS_KILL). DDL no pacote (permissoes, recompilacao manual
PROMPT ou automatica) ou rollback DEPOIS da tentativa movem a ancora e a tentativa some da lista (roteiro_janela.md).
SELECT TO_CHAR((SELECT MAX(o.last_ddl_time) FROM sys.dba_objects o WHERE o.owner = 'OPS_OWNER' AND o.object_name = 'PKG_OPS_KILL'), 'YYYY-MM-DD HH24:MI:SS') AS ancora
  FROM dual;
PROMPT Tentativas desde a ancora, com a conclusao de cada uma (nenhuma linha: o pacote nao registrou a chamada):
SELECT TO_CHAR((SELECT MAX(o.last_ddl_time) FROM sys.dba_objects o WHERE o.owner = 'OPS_OWNER' AND o.object_name = 'PKG_OPS_KILL'), 'YYYY-MM-DD HH24:MI:SS') AS ancora,
       TO_CHAR(a.dt_evento, 'YYYY-MM-DD HH24:MI:SS') AS dt_evento, a.solicitante, a.inst_id, a.sid, a.serial_no,
       a.status_codigo, a.campos_divergentes, a.ref_aprovacao,
       CASE WHEN s.sid IS NULL THEN 0 ELSE 1 END AS sessao_presente,
       CASE
         WHEN a.status_codigo IN ('ENCERRADA', 'MARCADA_PARA_KILL') AND s.sid IS NULL THEN 'ENCERRADA'
         WHEN a.status_codigo IN ('ENCERRADA', 'MARCADA_PARA_KILL') THEN 'MARCADA, AINDA PRESENTE: repetir em 1 minuto'
         WHEN a.status_codigo = 'ERRO_ORACLE' THEN 'ERRO_ORACLE: ler a mensagem; decisao do operador'
         WHEN s.sid IS NOT NULL THEN 'NAO ENCERRADA (recusa do pacote, sessao viva)'
         ELSE 'NAO ENCERRADA PELO PACOTE (recusa); sessao ja ausente por outro caminho'
       END AS conclusao
  FROM ops_owner.ops_kill_audit a
  LEFT JOIN gv$session s
    ON s.inst_id = a.inst_id AND s.sid = a.sid AND s.serial# = a.serial_no
 WHERE a.dt_evento >= (SELECT MAX(o.last_ddl_time) FROM sys.dba_objects o
                        WHERE o.owner = 'OPS_OWNER' AND o.object_name = 'PKG_OPS_KILL')
 ORDER BY a.dt_evento;
PROMPT Leitura: a tentativa do passo 7 (ou do B_chama.sql) e a ultima, com solicitante STARTUP_KILL.
PROMPT Nenhuma linha depois de um resultado desconhecido: tratar como NAO ENCERRADA, conferir a sessao e decidir.
