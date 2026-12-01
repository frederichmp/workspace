-- PROPOSTA (tarefa 1.11, item 6) - PENDENTE APROVACAO. NAO EXECUTAR.
-- Migracao v1 -> v2, PARTE 2 de 2: spec e body v2 e conferencias.
-- Executar como STARTUPADMIN SOMENTE depois que a PARTE 1 terminou e suas saidas foram avaliadas.
-- INICIO DA JANELA DE INDISPONIBILIDADE DO KILL: a partir daqui, a chamada v1
-- (Python atual, 4 argumentos) recebe PLS-00306, ate o Python v2 ser implantado.
-- Spec e body abaixo sao copia literal de ops_kill.sql (proposta v2, mesma pasta).

WHENEVER SQLERROR EXIT FAILURE ROLLBACK
SET ECHO ON

-- >>> INICIO DA JANELA DE INDISPONIBILIDADE (registrar este horario no GOVERNANCA_LOG)
SELECT SYSTIMESTAMP AS inicio_janela FROM dual;

ALTER SESSION SET CURRENT_SCHEMA = OPS_OWNER;

CREATE OR REPLACE PACKAGE pkg_ops_kill AS
  -- Unica procedure publica. Todos os parametros IN sao obrigatorios (sem DEFAULT).
  --
  -- p_ref_aprovacao: identificador da intervencao, SO PARA REGISTRO.
  --   Quem gera: a aplicacao (registrar_decisao_kill, uuid4().hex, 32 caracteres hex
  --   minusculos), no momento em que grava a linha INTENCAO em kill_approval.log; o
  --   mesmo valor vai na linha RESULTADO.
  --   Quem valida: a aplicacao (formato, antes de conectar) e este pacote (NOT NULL e
  --   formato ^[0-9a-f]{32}$; fora disso -> PARAM_INVALIDO, sem kill).
  --   O que o banco faz: apenas grava em OPS_KILL_AUDIT.ref_aprovacao, para ligar a
  --   linha de auditoria do banco as linhas do log da aplicacao.
  --   O que o banco NAO faz: nao verifica que a aprovacao existe, quem aprovou nem se
  --   ela ainda e valida (o banco nao le o log da aplicacao). A autorizacao continua
  --   sendo o fluxo HITL da aplicacao mais o grant EXECUTE restrito a STARTUP_KILL.
  PROCEDURE kill_session (
    p_inst_id             IN  NUMBER,
    p_sid                 IN  NUMBER,
    p_serial              IN  NUMBER,
    p_username_esperado   IN  VARCHAR2,
    p_program_esperado    IN  VARCHAR2,
    p_machine_esperado    IN  VARCHAR2,
    p_logon_time_esperado IN  DATE,
    p_ref_aprovacao       IN  VARCHAR2,
    p_status              OUT VARCHAR2
  );
END pkg_ops_kill;
/

CREATE OR REPLACE PACKAGE BODY pkg_ops_kill AS
  -- Usuarios que esta rotina nunca derruba
  c_protegidos CONSTANT VARCHAR2(200) :=
    ',SYS,SYSTEM,DBSNMP,SYSMAN,OUTLN,STARTUPADMIN,OPS_OWNER,';

  PROCEDURE registra (
    p_solicitante VARCHAR2, p_inst NUMBER, p_sid NUMBER, p_serial NUMBER,
    p_user VARCHAR2, p_prog VARCHAR2, p_mach VARCHAR2, p_logon DATE,
    p_ref VARCHAR2, p_div VARCHAR2,
    p_status VARCHAR2, p_msg VARCHAR2
  ) IS
    PRAGMA AUTONOMOUS_TRANSACTION;
  BEGIN
    INSERT INTO ops_kill_audit (solicitante, inst_id, sid, serial_no,
      alvo_username, alvo_program, alvo_machine, alvo_logon_time,
      ref_aprovacao, campos_divergentes, status_codigo, mensagem)
    VALUES (p_solicitante, p_inst, p_sid, p_serial,
      p_user, p_prog, p_mach, p_logon,
      SUBSTRB(p_ref, 1, 64), SUBSTRB(p_div, 1, 64), p_status, SUBSTRB(p_msg, 1, 400));
    COMMIT;
  END registra;

  PROCEDURE kill_session (
    p_inst_id             IN  NUMBER,
    p_sid                 IN  NUMBER,
    p_serial              IN  NUMBER,
    p_username_esperado   IN  VARCHAR2,
    p_program_esperado    IN  VARCHAR2,
    p_machine_esperado    IN  VARCHAR2,
    p_logon_time_esperado IN  DATE,
    p_ref_aprovacao       IN  VARCHAR2,
    p_status              OUT VARCHAR2
  ) IS
    v_solicitante VARCHAR2(128) := SYS_CONTEXT('USERENV', 'SESSION_USER');
    v_user   VARCHAR2(128);
    v_prog   VARCHAR2(128);
    v_mach   VARCHAR2(128);
    v_type   VARCHAR2(10);
    v_logon  DATE;
    v_div    VARCHAR2(64);
    v_status VARCHAR2(40);
    v_msg    VARCHAR2(400);
    -- TRUE so na ultima instrucao do bloco das etapas 1 a 6, com todas as checagens
    -- aprovadas. Excecao antes dela o deixa FALSE: sem ele, nao ha ALTER SYSTEM.
    v_pode_encerrar BOOLEAN := FALSE;
  BEGIN
    -- Etapas 1 a 6: nenhuma encerra sessao. Erro em qualquer delas vira ERRO_PRE_KILL,
    -- com linha em OPS_KILL_AUDIT e sem ALTER SYSTEM. O WHEN OTHERS deste bloco nao
    -- cobre a etapa 7 nem o registra, que ficam depois do END do bloco.
    BEGIN
      -- 1. Parametros. program e machine podem ser NULL (a GV$SESSION pode traze-los
      --    nulos; a comparacao abaixo e null-safe). username e logon_time nao.
      --    Tamanhos limitados aos das colunas da GV$SESSION (bytes), para que nenhum
      --    valor estoure variaveis/colunas e a chamada sempre termine com auditoria.
      --    REGEXP_LIKE com 'c': sensivel a maiusculas independentemente do NLS_SORT.
      --    p_ref_aprovacao: so formato e validado; o valor e apenas registrado (ver spec).
      IF p_inst_id IS NULL OR p_sid IS NULL OR p_serial IS NULL
         OR p_inst_id <= 0 OR p_sid <= 0 OR p_serial <= 0
         OR p_username_esperado IS NULL
         OR p_logon_time_esperado IS NULL
         OR LENGTHB(p_username_esperado) > 128
         OR LENGTHB(p_program_esperado) > 128
         OR LENGTHB(p_machine_esperado) > 128
         OR p_ref_aprovacao IS NULL
         OR NOT REGEXP_LIKE(p_ref_aprovacao, '^[0-9a-f]{32}$', 'c') THEN
        v_status := 'PARAM_INVALIDO';

      -- 2. Propria sessao
      ELSIF p_inst_id = SYS_CONTEXT('USERENV', 'INSTANCE')
        AND p_sid = SYS_CONTEXT('USERENV', 'SID') THEN
        v_status := 'PROPRIA_SESSAO';

      ELSE
        -- 3. Um unico SELECT: le o alvo e calcula os campos divergentes na mesma leitura.
        --    DECODE trata NULL = NULL como igual (comparacao null-safe). Textos comparados
        --    como RAW (binario): o resultado nao depende de NLS_COMP/NLS_SORT da sessao
        --    chamadora (BINARY_CI/AI tratariam 'App.exe' e 'app.exe' como iguais).
        BEGIN
          SELECT username, program, machine, type, logon_time,
                 RTRIM(
                   CASE WHEN DECODE(UTL_RAW.CAST_TO_RAW(username), UTL_RAW.CAST_TO_RAW(p_username_esperado), 0, 1) = 1 THEN 'USERNAME,' END ||
                   CASE WHEN DECODE(UTL_RAW.CAST_TO_RAW(program),  UTL_RAW.CAST_TO_RAW(p_program_esperado),  0, 1) = 1 THEN 'PROGRAM,'  END ||
                   CASE WHEN DECODE(UTL_RAW.CAST_TO_RAW(machine),  UTL_RAW.CAST_TO_RAW(p_machine_esperado),  0, 1) = 1 THEN 'MACHINE,'  END ||
                   CASE WHEN DECODE(logon_time, p_logon_time_esperado, 0, 1) = 1 THEN 'LOGON_TIME,' END,
                   ',')
            INTO v_user, v_prog, v_mach, v_type, v_logon, v_div
            FROM sys.gv_$session
           WHERE inst_id = p_inst_id
             AND sid = p_sid
             AND serial# = p_serial;
        EXCEPTION
          WHEN NO_DATA_FOUND THEN
            v_status := 'ALVO_NAO_ENCONTRADO';
        END;

        -- 4. Identidade divergente: nao encerra. Observados vao nas colunas alvo_*;
        --    esperados (so dos campos divergentes) vao em mensagem.
        IF v_status IS NULL AND v_div IS NOT NULL THEN
          v_status := 'ALVO_DIVERGENTE';
          v_msg := SUBSTRB('divergente: ' || v_div || ' | esperado:'
            || CASE WHEN INSTR(v_div, 'USERNAME')   > 0 THEN ' username='   || p_username_esperado END
            || CASE WHEN INSTR(v_div, 'PROGRAM')    > 0 THEN ' program='    || NVL(p_program_esperado, '<null>') END
            || CASE WHEN INSTR(v_div, 'MACHINE')    > 0 THEN ' machine='    || NVL(p_machine_esperado, '<null>') END
            || CASE WHEN INSTR(v_div, 'LOGON_TIME') > 0 THEN ' logon_time=' || TO_CHAR(p_logon_time_esperado, 'YYYY-MM-DD HH24:MI:SS') END,
            1, 400);
        END IF;

        -- 5/6. Tipo e usuario protegido, sobre os valores OBSERVADOS.
        --      v_type nulo conta como nao USER (null-safe).
        IF v_status IS NULL THEN
          IF v_type IS NULL OR v_type <> 'USER' THEN
            v_status := 'NAO_USUARIO';
          ELSIF v_user IS NULL
             OR INSTR(c_protegidos, ',' || UPPER(v_user) || ',') > 0 THEN
            v_status := 'USUARIO_PROTEGIDO';
          END IF;
        END IF;

        IF v_status IS NULL THEN
          v_pode_encerrar := TRUE;
        END IF;
      END IF;
    EXCEPTION
      WHEN OTHERS THEN
        v_status := 'ERRO_PRE_KILL';
        v_pode_encerrar := FALSE;
        v_msg := SUBSTRB(SQLERRM, 1, 400);
        -- Depois de excecao, as variaveis do INTO nao sao observacao confiavel.
        v_user := NULL; v_prog := NULL; v_mach := NULL; v_logon := NULL; v_div := NULL;
    END;

    -- 7. Encerramento: unico ALTER SYSTEM do pacote. Micro-janela residual SELECT -> ALTER
    --    SYSTEM aceita: o comando e enderecado por sid + serial#; se a sessao nao existir
    --    mais (inclusive SID reutilizado, com serial# novo), o Oracle devolve ORA-00030.
    IF v_pode_encerrar AND v_status IS NULL THEN
      BEGIN
        EXECUTE IMMEDIATE 'ALTER SYSTEM KILL SESSION '''
          || TO_CHAR(p_sid) || ',' || TO_CHAR(p_serial)
          || ',@' || TO_CHAR(p_inst_id) || ''' IMMEDIATE';
        v_status := 'ENCERRADA';
      EXCEPTION
        WHEN OTHERS THEN
          IF SQLCODE = -31 THEN
            v_status := 'MARCADA_PARA_KILL';
          ELSIF SQLCODE = -30 THEN
            v_status := 'ALVO_AUSENTE_NO_KILL';
          ELSE
            v_status := 'ERRO_ORACLE';
            v_msg := SUBSTRB(SQLERRM, 1, 400);
          END IF;
      END;
    END IF;

    registra(v_solicitante, p_inst_id, p_sid, p_serial,
             v_user, v_prog, v_mach, v_logon,
             p_ref_aprovacao, v_div, v_status, v_msg);
    p_status := v_status;
  END kill_session;
END pkg_ops_kill;
/

SHOW ERRORS PACKAGE BODY pkg_ops_kill

ALTER SESSION SET CURRENT_SCHEMA = STARTUPADMIN;

-- S1 (plano 1.11-sqlv2-revisao-parte-c; R1 e R2 do C7): falha fechada se spec e body nao ficarem
-- ambos VALID ou se KILL_SESSION nao tiver a assinatura desta versao (9 argumentos, sem
-- sobrecarga e sem DEFAULT). Dicionario qualificado com SYS para nao ser encoberto por homonimo.
-- Corpo com erro de compilacao so gera aviso no SQL*Plus, que nao aciona o WHENEVER SQLERROR do
-- inicio; este bloco (so leitura) gera ORA-20001 e o script termina com EXIT FAILURE.
-- Se parar aqui: a janela ja comecou. Seguir o rollback do roteiro_janela.md (implantacao.md sec.4).
DECLARE
  v_validos PLS_INTEGER;
  v_args    PLS_INTEGER;
  v_args_ok PLS_INTEGER;
BEGIN
  SELECT COUNT(*) INTO v_validos FROM sys.dba_objects
   WHERE owner = 'OPS_OWNER' AND object_name = 'PKG_OPS_KILL'
     AND object_type IN ('PACKAGE', 'PACKAGE BODY') AND status = 'VALID';
  SELECT COUNT(*), COUNT(CASE WHEN overload IS NULL AND defaulted = 'N' THEN 1 END)
    INTO v_args, v_args_ok FROM sys.dba_arguments
   WHERE owner = 'OPS_OWNER' AND package_name = 'PKG_OPS_KILL' AND object_name = 'KILL_SESSION'
     AND data_level = 0;
  IF v_validos <> 2 OR v_args <> 9 OR v_args_ok <> 9 THEN
    RAISE_APPLICATION_ERROR(-20001, 'PKG_OPS_KILL: esperado spec e body VALID e KILL_SESSION com 9 argumentos. PARAR.');
  END IF;
END;
/

-- ============================================================================
-- Conferencias pos-compilacao (esperado entre parenteses)
-- ============================================================================
-- (0 linhas)
SELECT name, type, line, text FROM dba_errors
 WHERE owner = 'OPS_OWNER' AND name = 'PKG_OPS_KILL';
-- (PACKAGE VALID; PACKAGE BODY VALID)
SELECT object_type, status FROM dba_objects
 WHERE owner = 'OPS_OWNER' AND object_name = 'PKG_OPS_KILL';
-- (9 linhas, posicoes 1 a 9, OVERLOAD nulo, nenhuma DEFAULTED = 'Y')
SELECT position, argument_name, data_type, in_out, overload, defaulted
  FROM dba_arguments
 WHERE owner = 'OPS_OWNER' AND package_name = 'PKG_OPS_KILL' AND object_name = 'KILL_SESSION'
 ORDER BY position;
-- (STARTUP_KILL / EXECUTE; CREATE OR REPLACE preserva o grant)
SELECT grantee, privilege FROM dba_tab_privs
 WHERE owner = 'OPS_OWNER' AND table_name = 'PKG_OPS_KILL';
-- (2 linhas: ALVO_AUSENTE_NO_KILL 1; ERRO_PRE_KILL 1) O body instalado e o desta proposta (sqlv2/decisao_c1.md sec.6).
SELECT REGEXP_SUBSTR(text, 'ALVO_AUSENTE_NO_KILL|ERRO_PRE_KILL') AS codigo, COUNT(*) AS linhas
  FROM dba_source
 WHERE owner = 'OPS_OWNER' AND name = 'PKG_OPS_KILL' AND type = 'PACKAGE BODY'
   AND REGEXP_LIKE(text, 'v_status := ''(ALVO_AUSENTE_NO_KILL|ERRO_PRE_KILL)''')
 GROUP BY REGEXP_SUBSTR(text, 'ALVO_AUSENTE_NO_KILL|ERRO_PRE_KILL')
 ORDER BY 1;
-- (1 linha: 4) Linhas do body com a flag v_pode_encerrar: declaracao, TRUE no fim do bloco, FALSE no handler e
-- a condicao do comando de encerramento (sqlv2/conferencia_c7.md, O2).
SELECT COUNT(*) AS linhas_v_pode_encerrar
  FROM dba_source
 WHERE owner = 'OPS_OWNER' AND name = 'PKG_OPS_KILL' AND type = 'PACKAGE BODY'
   AND INSTR(text, 'v_pode_encerrar') > 0;

-- Fim desta parte. A janela continua aberta ate o primeiro kill sandbox v2 com ENCERRADA
-- depois de ligar o gate (OPS_KILL_PKG_VERSAO=2) na sessao do operador (implantacao.md, secao 3.2, passos 6 e 7).
SELECT SYSTIMESTAMP AS fim_parte2 FROM dual;
