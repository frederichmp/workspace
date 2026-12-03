-- Kill manual de fechamento da janela, JANELA B (plano 1.11-janela-lacunas, L1; A2 do ensaio 4.1).
-- Conectar como STARTUP_KILL, na MESMA pasta da janela A, depois de rodar A_gera_defs.sql la.
-- Ordem: sentinelas -> defs.sql -> conta-alvo STARTUP_DIAG -> prova da versao (9 argumentos) -> PONTO DE PARADA (digitar SIM) ->
-- ref.sql para a janela C -> releitura do ref.sql -> chamada (esperado ENCERRADA). Erro antes da chamada encerra o SQL*Plus sem chamar o pacote.
-- Usar uma pasta NOVA e vazia por rodada: defs.sql e ref.sql de rodada anterior nao podem estar la.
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
SET SERVEROUTPUT ON
SET VERIFY OFF

-- Sentinelas: se o defs.sql nao redefinir algum valor, o bloco de chamada nao compila (nao chama o pacote).
DEFINE inst_id = NAO_DEFINIDO
DEFINE sid = NAO_DEFINIDO
DEFINE serial = NAO_DEFINIDO
DEFINE username = NAO_DEFINIDO
DEFINE program = NAO_DEFINIDO
DEFINE machine = NAO_DEFINIDO
DEFINE logon_time = NAO_DEFINIDO
DEFINE ref = NAO_DEFINIDO
@defs.sql

-- Conta-alvo (G3 do plano 1.11-janela-gemini, decisao 3): a sessao alvo e sempre STARTUP_DIAG. defs.sql de outra
-- conta, vazio ou editado a mao: PARAR antes da prova da versao, do ponto de parada e da chamada.
BEGIN
  IF NVL('&username', '-') <> 'STARTUP_DIAG' THEN
    RAISE_APPLICATION_ERROR(-20005, 'A sessao alvo nao e STARTUP_DIAG. PARAR: o pacote nao foi chamado.');
  END IF;
END;
/

-- Prova da versao instalada: KILL_SESSION com 9 argumentos (v2), sem sobrecarga e sem DEFAULT.
-- Qualquer outra coisa: ORA-20002 e o SQL*Plus encerra antes do ponto de parada e da chamada.
DECLARE
  v_args    PLS_INTEGER;
  v_args_ok PLS_INTEGER;
BEGIN
  SELECT COUNT(*), COUNT(CASE WHEN overload IS NULL AND defaulted = 'N' THEN 1 END)
    INTO v_args, v_args_ok FROM all_arguments
   WHERE owner = 'OPS_OWNER' AND package_name = 'PKG_OPS_KILL' AND object_name = 'KILL_SESSION'
     AND data_level = 0;
  IF v_args <> 9 OR v_args_ok <> 9 THEN
    RAISE_APPLICATION_ERROR(-20002, 'PKG_OPS_KILL nao e o v2 (9 argumentos). PARAR: o pacote nao foi chamado.');
  END IF;
END;
/

-- PONTO DE PARADA: conferir os 7 valores contra a janela A. Qualquer resposta diferente de SIM encerra sem chamar.
PROMPT Valores que vao para KILL_SESSION (conferir contra a janela A):
DEFINE inst_id
DEFINE sid
DEFINE serial
DEFINE username
DEFINE program
DEFINE machine
DEFINE logon_time
-- G2 (plano 1.11-janela-gemini, J-06): nenhum valor anterior de confirma sobrevive ate o ACCEPT.
UNDEFINE confirma
ACCEPT confirma CHAR PROMPT 'Os 7 valores batem com a janela A (sessao alvo descartavel)? Digite SIM para chamar: '
BEGIN
  IF NVL('&confirma', '-') <> 'SIM' THEN
    RAISE_APPLICATION_ERROR(-20003, 'Ponto de parada nao confirmado. PARAR: o pacote nao foi chamado.');
  END IF;
END;
/

-- ref gerada e gravada em ref.sql ANTES da chamada (C7, F1): se a chamada der erro, a janela C ainda tem a ref.
-- Atencao: este SPOOL fecha qualquer spool de evidencia aberto pelo operador nesta janela.
VARIABLE v_ref VARCHAR2(32)
BEGIN
  :v_ref := LOWER(RAWTOHEX(SYS_GUID()));
END;
/
SET HEADING OFF
SET FEEDBACK OFF
SET PAGESIZE 0
SET TRIMSPOOL ON
SPOOL ref.sql
SELECT 'DEFINE ref = ' || :v_ref FROM dual;
SPOOL OFF
SET HEADING ON
SET FEEDBACK ON
SET PAGESIZE 100

-- Releitura (plano 1.11-janela-gemini, G1): o ref.sql gravado tem de devolver a mesma ref. SPOOL que falhou,
-- arquivo antigo ou ausente: PARAR antes da chamada (o cabecalho encerra em erro de SO; o RAISE cobre o resto).
@ref.sql
BEGIN
  IF NVL('&ref', '-') <> :v_ref THEN
    RAISE_APPLICATION_ERROR(-20004, 'ref.sql nao confere com a ref gerada. PARAR: o pacote nao foi chamado.');
  END IF;
END;
/

-- Chamada. Esperado: p_status = ENCERRADA. SET VERIFY ON so aqui (G3, J-05(4)): a tela mostra os valores
-- efetivamente substituidos no bloco (linhas old/new).
SET VERIFY ON
DECLARE
  v_status VARCHAR2(128);
BEGIN
  OPS_OWNER.PKG_OPS_KILL.KILL_SESSION(
    p_inst_id             => &inst_id,
    p_sid                 => &sid,
    p_serial              => &serial,
    p_username_esperado   => '&username',
    p_program_esperado    => '&program',
    p_machine_esperado    => '&machine',
    p_logon_time_esperado => TO_DATE('&logon_time', 'YYYY-MM-DD HH24:MI:SS'),
    p_ref_aprovacao       => :v_ref,
    p_status              => v_status
  );
  DBMS_OUTPUT.PUT_LINE('ref=' || :v_ref || ' p_status=' || v_status);
END;
/
SET VERIFY OFF
PROMPT Na janela A: SELECT 1 FROM dual; deve dar ORA-03113 (sessao encerrada). Depois, janela C: @C_audita.sql
