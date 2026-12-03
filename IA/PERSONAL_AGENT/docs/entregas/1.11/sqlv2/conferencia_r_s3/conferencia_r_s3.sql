-- Conferencia manual do R-S3 (plano 1.11-janela-lacunas, L2; P2-a), passo 2. SO LEITURA.
-- Quando usar: o agente (CLI ou Web) mostrou "resultado desconhecido: conferir sessao" (p_status fora das
-- listas, ERRO_ORACLE, ou excecao a partir da chamada). Nunca tratar esse resultado como "nao encerrada".
-- Antes: na mesma pasta, rodar gera_defs_r_s3.ps1 (le o kill_approval.log e grava r_s3_defs.sql).
-- Sem o log: escrever r_s3_defs.sql a mao com 4 linhas: DEFINE ref = <id_intervencao>, DEFINE inst_id = ...,
-- DEFINE sid = ..., DEFINE serial = ... (valores da linha RESULTADO ou INTENCAO da intervencao).
-- Conectar como STARTUPADMIN (le OPS_KILL_AUDIT e GV$SESSION).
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
SET LINESIZE 220
DEFINE ref = NAO_DEFINIDO
DEFINE inst_id = NAO_DEFINIDO
DEFINE sid = NAO_DEFINIDO
DEFINE serial = NAO_DEFINIDO
@r_s3_defs.sql
-- Ponto de conferencia: os 4 valores tem de bater com a linha do kill_approval.log (NAO_DEFINIDO: parar).
PROMPT Valores conferidos (ref, inst_id, sid, serial):
DEFINE ref
DEFINE inst_id
DEFINE sid
DEFINE serial

PROMPT 1) Linha(s) de auditoria da intervencao:
SELECT TO_CHAR(dt_evento, 'YYYY-MM-DD HH24:MI:SS') AS dt_evento, status_codigo, campos_divergentes,
       SUBSTR(mensagem, 1, 120) AS mensagem
  FROM ops_owner.ops_kill_audit
 WHERE ref_aprovacao = '&ref'
 ORDER BY dt_evento;

PROMPT 2) Sessao alvo em GV$SESSION (mesmo inst_id, sid e serial#):
SELECT inst_id, sid, serial#, status, username FROM gv$session
 WHERE inst_id = &inst_id AND sid = &sid AND serial# = &serial;

PROMPT 3) Conclusao (tabela do plano 1.11-janela-lacunas, L2):
-- status_sessao (G8 do plano 1.11-janela-gemini, J-09): KILLED ou outro, so exibido; a conclusao nao muda.
COLUMN status_sessao FORMAT A13
SELECT a.linhas AS linhas_auditoria, a.status AS status_auditoria, s.presente AS sessao_presente,
       s.status AS status_sessao,
       CASE
         WHEN a.linhas > 1 THEN 'MAIS DE UMA LINHA PARA A REF: investigar'
         WHEN a.linhas = 0 AND s.presente = 1 THEN 'SEM REGISTRO, SESSAO VIVA: tratar como NAO ENCERRADA e investigar'
         WHEN a.linhas = 0 AND s.presente = 0 THEN 'SEM REGISTRO, SESSAO AUSENTE: investigar (saiu por outro caminho?)'
         WHEN a.status IN ('ENCERRADA', 'MARCADA_PARA_KILL') AND s.presente = 0 THEN 'ENCERRADA'
         WHEN a.status IN ('ENCERRADA', 'MARCADA_PARA_KILL') AND s.presente = 1 THEN 'MARCADA, AINDA PRESENTE: repetir em 1 minuto'
         WHEN a.status = 'ERRO_ORACLE' THEN 'ERRO_ORACLE: ler a mensagem da auditoria; decisao do operador'
         WHEN s.presente = 1 THEN 'NAO ENCERRADA (recusa do pacote, sessao viva)'
         ELSE 'NAO ENCERRADA PELO PACOTE (recusa); sessao ja ausente por outro caminho'
       END AS conclusao
  FROM (SELECT COUNT(*) AS linhas, MAX(status_codigo) AS status
          FROM ops_owner.ops_kill_audit WHERE ref_aprovacao = '&ref') a,
       (SELECT COUNT(*) AS presente, MAX(status) AS status FROM gv$session
         WHERE inst_id = &inst_id AND sid = &sid AND serial# = &serial) s;
