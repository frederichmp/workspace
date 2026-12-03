-- Conferencia do resultado desconhecido NA JANELA (plano 1.11-janela-lacunas, correcao do C7, F3). SO LEITURA.
-- Quando usar: o pytest do passo 7 ou o B_chama.sql (fechamento manual A2) deu resultado desconhecido, ERRO_ORACLE
-- ou erro durante a chamada. Nesses casos nao ha linha no kill_approval.log (a chamada nao passa pelo fluxo HITL),
-- entao o gerador do R-S3 nao serve. Sem digitacao: lista TODA tentativa registrada em OPS_KILL_AUDIT desde o t0 da
-- rodada (t0.sql na pasta atual, gravado pelo t0_janela.sql) ou, sem ele, desde a instalacao atual do pacote
-- (LAST_DDL_TIME de PKG_OPS_KILL), e cruza cada uma com GV$SESSION pelo trio completo.
-- Conectar como STARTUPADMIN, na pasta da rodada.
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
SET PAGESIZE 100
SET LINESIZE 400
-- t0 da rodada (plano 1.11-janela-gemini, G6): sem t0.sql na pasta, o @ falha; o erro de SO e ignorado SO nessa linha
-- (a linha seguinte rearma o encerramento) e vale a ancora LAST_DDL_TIME. A coluna referencia diz qual valeu.
DEFINE t0 = NAO_DEFINIDO
WHENEVER OSERROR CONTINUE
@t0.sql
WHENEVER OSERROR EXIT FAILURE
-- Larguras (G6, J-02): uma tentativa por linha, com a mensagem e o status da sessao legiveis na evidencia salva.
COLUMN referencia FORMAT A34
COLUMN solicitante FORMAT A16
COLUMN status_codigo FORMAT A22
COLUMN campos_divergentes FORMAT A24
COLUMN ref_aprovacao FORMAT A32
COLUMN status_sessao FORMAT A13
COLUMN conclusao FORMAT A72 WORD_WRAPPED
COLUMN mensagem FORMAT A60 WORD_WRAPPED
PROMPT Instalacao atual do pacote:
SELECT object_type, status, TO_CHAR(last_ddl_time, 'YYYY-MM-DD HH24:MI:SS') AS last_ddl_time
  FROM sys.dba_objects WHERE owner = 'OPS_OWNER' AND object_name = 'PKG_OPS_KILL';
-- Inicio da lista (G6; ancora do plano 1.11-janela-ajustes, J3): a mesma expressao do filtro, exibida antes da lista e
-- em cada linha.
PROMPT Inicio da lista: o t0 da rodada (t0.sql) quando existe; sem ele, a ancora (MAX de LAST_DDL_TIME de PKG_OPS_KILL).
PROMPT Sem t0, DDL no pacote (permissoes, recompilacao manual ou automatica) ou rollback DEPOIS da tentativa movem a
PROMPT ancora e a tentativa some da lista (roteiro_janela.md).
SELECT CASE WHEN '&t0' = 'NAO_DEFINIDO' THEN 'ANCORA LAST_DDL_TIME (sem t0.sql)' ELSE 'T0 (t0.sql)' END AS referencia,
       TO_CHAR(NVL(TO_TIMESTAMP(NULLIF('&t0', 'NAO_DEFINIDO'), 'YYYY-MM-DD HH24:MI:SS.FF6'), (SELECT MAX(o.last_ddl_time) FROM sys.dba_objects o WHERE o.owner = 'OPS_OWNER' AND o.object_name = 'PKG_OPS_KILL')), 'YYYY-MM-DD HH24:MI:SS.FF6') AS inicio_da_lista,
       TO_CHAR((SELECT MAX(o.last_ddl_time) FROM sys.dba_objects o WHERE o.owner = 'OPS_OWNER' AND o.object_name = 'PKG_OPS_KILL'), 'YYYY-MM-DD HH24:MI:SS') AS ancora
  FROM dual;
PROMPT Tentativas desde o inicio da lista, com a conclusao de cada uma (nenhuma linha: o pacote nao registrou a chamada):
SELECT TO_CHAR(NVL(TO_TIMESTAMP(NULLIF('&t0', 'NAO_DEFINIDO'), 'YYYY-MM-DD HH24:MI:SS.FF6'), (SELECT MAX(o.last_ddl_time) FROM sys.dba_objects o WHERE o.owner = 'OPS_OWNER' AND o.object_name = 'PKG_OPS_KILL')), 'YYYY-MM-DD HH24:MI:SS.FF6') AS inicio_da_lista,
       TO_CHAR(a.dt_evento, 'YYYY-MM-DD HH24:MI:SS.FF6') AS dt_evento, a.solicitante, a.inst_id, a.sid, a.serial_no,
       a.status_codigo, a.campos_divergentes, a.ref_aprovacao,
       CASE WHEN s.sid IS NULL THEN 0 ELSE 1 END AS sessao_presente, s.status AS status_sessao,
       CASE
         WHEN a.status_codigo IN ('ENCERRADA', 'MARCADA_PARA_KILL') AND s.sid IS NULL THEN 'ENCERRADA'
         WHEN a.status_codigo IN ('ENCERRADA', 'MARCADA_PARA_KILL') AND s.status = 'KILLED' THEN 'MARCADA, AINDA PRESENTE (KILLED): repetir em 1 minuto'
         WHEN a.status_codigo IN ('ENCERRADA', 'MARCADA_PARA_KILL') THEN 'MARCADA, AINDA PRESENTE (NAO KILLED): repetir em 1 minuto'
         WHEN a.status_codigo = 'ERRO_ORACLE' THEN 'ERRO_ORACLE: ler a mensagem; decisao do operador'
         WHEN s.sid IS NOT NULL THEN 'NAO ENCERRADA (recusa do pacote, sessao viva)'
         ELSE 'NAO ENCERRADA PELO PACOTE (recusa); sessao ja ausente por outro caminho'
       END AS conclusao,
       a.mensagem
  FROM ops_owner.ops_kill_audit a
  LEFT JOIN gv$session s
    ON s.inst_id = a.inst_id AND s.sid = a.sid AND s.serial# = a.serial_no
 WHERE a.dt_evento >= NVL(TO_TIMESTAMP(NULLIF('&t0', 'NAO_DEFINIDO'), 'YYYY-MM-DD HH24:MI:SS.FF6'),
                          (SELECT MAX(o.last_ddl_time) FROM sys.dba_objects o
                            WHERE o.owner = 'OPS_OWNER' AND o.object_name = 'PKG_OPS_KILL'))
 ORDER BY a.dt_evento;
PROMPT Leitura: a tentativa do passo 7 (ou do B_chama.sql) e a ultima, com solicitante STARTUP_KILL.
PROMPT Nenhuma linha depois de um resultado desconhecido: tratar como NAO ENCERRADA, conferir a sessao e decidir.
