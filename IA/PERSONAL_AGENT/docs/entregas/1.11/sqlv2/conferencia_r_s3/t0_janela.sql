-- t0 da janela (plano 1.11-janela-gemini, G6; backlog B3). SO LEITURA no banco: grava t0.sql na pasta atual com
-- DEFINE t0 = <SYSTIMESTAMP do servidor, com microssegundos>. A conferencia_janela.sql, rodada na mesma pasta, le esse
-- t0.sql e lista as tentativas desde ele: DDL, recompilacao ou rollback do pacote movem a ancora LAST_DDL_TIME, nao o t0.
-- Quando: na pasta da rodada, como STARTUPADMIN, no inicio da janela (roteiro_janela.md, passo de inicio), ANTES de
-- qualquer SPOOL de evidencia (este script usa SPOOL).
-- SPOOL t0.sql CREATE recusa sobrescrever um t0.sql que ja exista: o t0 de uma rodada nao e regravado depois da tentativa.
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
SET FEEDBACK OFF
SET HEADING OFF
SET PAGESIZE 0
SET TRIMSPOOL ON
SPOOL t0.sql CREATE
SELECT 'DEFINE t0 = "' || TO_CHAR(SYSTIMESTAMP, 'YYYY-MM-DD HH24:MI:SS.FF6') || '"' FROM dual;
SPOOL OFF
SET PAGESIZE 100
SET HEADING ON
SET FEEDBACK ON
PROMPT t0.sql gravado na pasta atual. Anotar o valor abaixo no j_veredito.md:
@t0.sql
DEFINE t0
