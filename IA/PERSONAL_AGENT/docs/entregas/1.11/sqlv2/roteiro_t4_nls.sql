-- T4 do plano 1.11-sandbox-transicao (decisao_c1.md §7; P3 aceito pelo responsável em 2026-11-27).
-- Prova no banco que a comparação de identidade do PKG v2 é binária, mesmo com a sessão chamadora em
-- NLS_COMP=LINGUISTIC e NLS_SORT=BINARY_CI. Executado À MÃO pelo operador, no MODELO (VPN ligada), só com o PKG v2
-- instalado (ensaio 4.1, passo 4). O ALTER SESSION fica aqui, no SQL do operador, nunca no Python.
-- Se a comparação estiver errada, quem morre é a sessão da JANELA A, que é descartável.
-- Saída: um SPOOL por janela e por rodada (p4_t4_rN_A.txt, _B.txt, _C.txt; L79). Rodar SPOOL OFF em cada janela
-- antes de conferir, porque no Windows o spool só grava no SPOOL OFF. Antes de trazer a saída, aplicar a redação de
-- roteiro_ensaio_4_1.md (L57): tirar credenciais, nome de usuário do Windows, organização (a machine pode trazer o
-- domínio) e e-mail. Senha nunca vai para arquivo.

-- ============================================================================
-- JANELA A — SQL*Plus conectado como STARTUP_DIAG (sessão alvo descartável). Deixar aberta até o fim.
-- ============================================================================
SELECT SYS_CONTEXT('USERENV', 'INSTANCE') AS inst_id, SYS_CONTEXT('USERENV', 'SID') AS sid FROM dual;
SELECT inst_id, sid, serial#, username, program, machine,
       TO_CHAR(logon_time, 'YYYY-MM-DD HH24:MI:SS') AS logon_time
  FROM gv$session
 WHERE inst_id = SYS_CONTEXT('USERENV', 'INSTANCE') AND sid = SYS_CONTEXT('USERENV', 'SID');
-- Anotar inst_id, sid, serial#, username, program, machine e logon_time.
-- Conferir que o program tem pelo menos uma letra (senão trocar maiúsculas não muda nada: PARAR).

-- ============================================================================
-- JANELA B — SQL*Plus conectado como STARTUP_KILL.
-- ============================================================================
SET SERVEROUTPUT ON
SET VERIFY OFF

-- B1. Sessão chamadora em comparação linguística, sem distinção de maiúsculas.
ALTER SESSION SET NLS_COMP = LINGUISTIC;
ALTER SESSION SET NLS_SORT = BINARY_CI;
SELECT parameter, value FROM nls_session_parameters WHERE parameter IN ('NLS_COMP', 'NLS_SORT');
-- Controle positivo: tem de dar CI_ATIVO. Se der BINARIO, PARAR: o T4 não provaria nada.
SELECT CASE WHEN 'abc' = 'ABC' THEN 'CI_ATIVO' ELSE 'BINARIO' END AS controle FROM dual;

-- B2. Prova da versão: exatamente 9 linhas, P_INST_ID ... P_STATUS, OVERLOAD nulo, DEFAULTED = 'N'.
--     Qualquer outra coisa: PARAR (não chamar o pacote).
SELECT position, argument_name, in_out, overload, defaulted FROM all_arguments
 WHERE owner = 'OPS_OWNER' AND package_name = 'PKG_OPS_KILL'
   AND object_name = 'KILL_SESSION' AND data_level = 0
 ORDER BY overload NULLS FIRST, position;

-- B3. Valores por DEFINE, nunca por pergunta do SQL*Plus (A2 do ensaio 4.1, L78; plano
--     1.11-sqlv2-revisao-parte-c, K5). Na rodada 1 do ensaio o program foi digitado igual ao observado e o PKG
--     encerrou, corretamente, a sessão alvo. Trocar cada <...> pelo valor da janela A; o program vai com a CAIXA
--     INVERTIDA (sqlplus.exe -> SQLPLUS.EXE). Um <...> esquecido nos números (inst_id, sid, serial) faz o bloco
--     falhar na compilação, sem chamar o pacote; nos textos, o pacote é chamado e dá ALVO_DIVERGENTE, sem encerrar.
DEFINE inst_id = <inst_id da janela A>
DEFINE sid = <sid da janela A>
DEFINE serial = <serial# da janela A>
DEFINE username = <username da janela A>
DEFINE program_com_maiusculas_trocadas = <program da janela A com a caixa invertida>
DEFINE machine = <machine da janela A>
DEFINE logon_time = '<logon_time da janela A, AAAA-MM-DD HH24:MI:SS>'

-- B4. PONTO DE PARADA: listar os valores e conferir contra a janela A ANTES da chamada.
--     O program TEM de diferir do observado só na caixa. Se estiver igual ao observado (mesma caixa), PARAR:
--     a chamada encerraria a sessão alvo e o T4 não provaria nada.
DEFINE

-- B5. Chamada com o program OBSERVADO com as maiúsculas trocadas; os demais campos iguais aos da janela A.
--     Com os DEFINE acima, o SQL*Plus não pergunta nada. Esperado: p_status = ALVO_DIVERGENTE.
DECLARE
  v_status VARCHAR2(128);
  v_ref    VARCHAR2(32) := LOWER(RAWTOHEX(SYS_GUID()));
BEGIN
  OPS_OWNER.PKG_OPS_KILL.KILL_SESSION(
    p_inst_id             => &inst_id,
    p_sid                 => &sid,
    p_serial              => &serial,
    p_username_esperado   => '&username',
    p_program_esperado    => '&program_com_maiusculas_trocadas',
    p_machine_esperado    => '&machine',
    p_logon_time_esperado => TO_DATE('&logon_time', 'YYYY-MM-DD HH24:MI:SS'),
    p_ref_aprovacao       => v_ref,
    p_status              => v_status
  );
  DBMS_OUTPUT.PUT_LINE('ref=' || v_ref || ' p_status=' || v_status);
END;
/

-- ============================================================================
-- JANELA A — a sessão continua viva (tem de responder 1).
-- ============================================================================
SELECT 1 AS viva FROM dual;

-- ============================================================================
-- JANELA C — SQL*Plus como STARTUPADMIN: a linha da ref impressa em B5.
-- Esperado: 1 linha, status_codigo = ALVO_DIVERGENTE e campos_divergentes = PROGRAM (e só isso: prova que os
-- outros campos bateram).
-- ============================================================================
SELECT status_codigo, campos_divergentes
  FROM ops_owner.ops_kill_audit
 WHERE ref_aprovacao = '&ref_impressa_em_b5';
