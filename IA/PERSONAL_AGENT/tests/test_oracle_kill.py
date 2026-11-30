"""
Testes unitários e de sandbox para a barreira de encerramento de sessão (matar_sessao_oracle),
diagnósticos segregados (ORACLE_USER_DIAG) e trilha de aprovação HITL com hash SHA-256.

Divisão da suíte:
a) Sem conexão (rodam sempre):
   - sid/serial/inst_id inválidos -> PARAM_INVALIDO, sem conexão;
   - sql_id inválido -> SQL_ID_INVALIDO, sem conexão;
   - ausência de ORACLE_USER_* -> ERRO_CONFIG, sem conexão;
   - aprovação negada, sem identificação do aprovador -> nenhuma chamada à conta KILL;
   - integridade do hash canônico e do log de aprovação;
   - (1.9) alvo de background -> NAO_USUARIO, sem prompt de aprovação (cursor mockado);
   - (1.9) usuário protegido -> USUARIO_PROTEGIDO, sem prompt; lista alinhada a PKG_OPS_KILL;
   - (1.9) hash divergente na reconsulta -> ALVO_ALTERADO, sem connect da conta KILL;
   - (1.9) inst_id ausente -> PARAM_INVALIDO, sem conexão;
   - (1.9) resultado NAO_USUARIO com decisão APROVADO -> e-mail sem assunto de aprovada;
   - (1.9) registro de log com decisao e resultado_banco separados.
b) Sandbox (sandbox_only, requer ORACLE_SANDBOX=1):
   - SID 289 / serial 7021 (alvo de STARTUP_DIAG) -> ENCERRADA;
   - SID 999999 / serial 1 -> ALVO_NAO_ENCONTRADO;
   - SID -1 -> PARAM_INVALIDO;
   - SID da própria sessão STARTUPADMIN -> USUARIO_PROTEGIDO;
   - STARTUP_DIAG tentando comando direto -> ORA-01031;
   - STARTUP_KILL tentando comando direto -> ORA-01031.
"""
import ast
from datetime import date, datetime, timedelta, timezone
import inspect
import json
import os
from pathlib import Path
import pytest
import oracledb

import logging
import re
import uuid

from src.tools import oracle_dba
from src.tools.oracle_dba import (
    USUARIOS_PROTEGIDOS,
    calcular_hash_identidade,
    coletar_sessoes_ativas,
    coletar_top_sql,
    coletar_plano_execucao,
    conduzir_kill_hitl,
    consultar_alvo_sessao_diag,
    matar_sessao_oracle,
    gerar_payload_e_hash_aprovacao,
    oracle_tools_schema,
    registrar_decisao_kill,
    registrar_log_aprovacao_kill,
)

ROOT_DIR_TESTE = Path(__file__).resolve().parent.parent

# Identidade esperada e ref de aprovação válidos (kill v2, item 6): valores só de teste.
IDENTIDADE_VALIDA = {
    "username": "APP_USER",
    "program": "app.exe",
    "machine": "srv-app01",
    "logon_time": datetime(2026, 11, 23, 10, 0, 0),
}
REF_VALIDO = "0123456789abcdef0123456789abcdef"


# =============================================================================
# A. TESTES SEM CONEXÃO AO BANCO (RODAM SEMPRE)
# =============================================================================

def test_kill_param_invalido_sem_conexao(monkeypatch):
    """sid, serial ou inst_id inválidos geram PARAM_INVALIDO sem tentar conexão."""
    def fail_connect(*args, **kwargs):
        pytest.fail("oracledb.connect não deve ser chamado para parâmetros inválidos")

    monkeypatch.setattr(oracledb, "connect", fail_connect)

    casos_invalidos = [
        (-1, 100, 1),
        (0, 100, 1),
        (100, -5, 1),
        (100, 0, 1),
        (100, 100, -1),
        (100, 100, 0),
        ("abc", 100, 1),
        (100, "xyz", 1),
        (None, 100, 1),
    ]

    for sid_val, serial_val, inst_val in casos_invalidos:
        res_json = matar_sessao_oracle(
            sid=sid_val, serial=serial_val, inst_id=inst_val,
            identidade_esperada=dict(IDENTIDADE_VALIDA), ref_aprovacao=REF_VALIDO,
        )
        res = json.loads(res_json)
        assert res.get("status") == "recusado", f"Falha para sid={sid_val}, serial={serial_val}, inst={inst_val}"
        assert res.get("motivo") == "PARAM_INVALIDO"
        assert res.get("status_banco") == "PARAM_INVALIDO"


def test_consultar_alvo_param_invalido_sem_conexao(monkeypatch):
    """consultar_alvo_sessao_diag com parâmetros inválidos recusa com PARAM_INVALIDO sem conexão."""
    def fail_connect(*args, **kwargs):
        pytest.fail("oracledb.connect não deve ser chamado para parâmetros inválidos")

    monkeypatch.setattr(oracledb, "connect", fail_connect)

    res = consultar_alvo_sessao_diag(inst_id=-1, sid=100, serial=200)
    assert res.get("encontrado") is False
    assert res.get("motivo") == "PARAM_INVALIDO"

    res_zero = consultar_alvo_sessao_diag(inst_id=1, sid=0, serial=200)
    assert res_zero.get("encontrado") is False
    assert res_zero.get("motivo") == "PARAM_INVALIDO"


def test_coletar_plano_sql_id_invalido_sem_conexao(monkeypatch):
    """sql_id divergente de ^[a-z0-9]{13}$ é recusado com SQL_ID_INVALIDO antes de qualquer conexão."""
    def fail_connect(*args, **kwargs):
        pytest.fail("oracledb.connect não deve ser chamado para sql_id inválido")

    monkeypatch.setattr(oracledb, "connect", fail_connect)

    casos_invalidos = [
        "INVALID",
        "123",
        "8m4x7b9q2zv1",      # 12 caracteres (falta 1)
        "8m4x7b9q2zv1c4",    # 14 caracteres (sobra 1)
        "8M4X7B9Q2ZV1C",    # maiúsculas
        "DROP TABLE FOO",   # comando SQL
        "8m4x7b9q2zv1;",    # ponto e vírgula
        "",
        None,
    ]

    for sql_id_teste in casos_invalidos:
        res_json = coletar_plano_execucao(sql_id=sql_id_teste)
        res = json.loads(res_json)
        assert res.get("status") == "erro"
        assert res.get("motivo") == "SQL_ID_INVALIDO", f"Falha para sql_id: {sql_id_teste}"


def test_ausencia_oracle_user_diag_sem_conexao(monkeypatch):
    """Ausência de ORACLE_USER_DIAG resulta em ERRO_CONFIG sem conexão para todas as rotas DIAG."""
    def fail_connect(*args, **kwargs):
        pytest.fail("oracledb.connect não deve ser chamado quando faltam credenciais de DIAG")

    def fail_host(*args, **kwargs):
        pytest.fail("verificar_acessibilidade_host não deve ser chamado quando falta ORACLE_USER_DIAG")

    monkeypatch.setattr(oracledb, "connect", fail_connect)
    monkeypatch.setattr(oracle_dba, "verificar_acessibilidade_host", fail_host)
    # D3: só o usuário falta; senha e DSN fictícios (sem o .env real, o teste não passa "por acaso")
    monkeypatch.setenv("ORACLE_PASSWORD_DIAG", "senha-fake")
    monkeypatch.setenv("ORACLE_DSN", "host-teste:1521/TESTE")
    monkeypatch.delenv("ORACLE_USER_DIAG", raising=False)

    res_sess = json.loads(coletar_sessoes_ativas())
    assert res_sess.get("status") == "erro"
    assert res_sess.get("motivo") == "ERRO_CONFIG"

    res_top = json.loads(coletar_top_sql())
    assert res_top.get("status") == "erro"
    assert res_top.get("motivo") == "ERRO_CONFIG"

    res_plano = json.loads(coletar_plano_execucao("2z0udr4rc402m"))
    assert res_plano.get("status") == "erro"
    assert res_plano.get("motivo") == "ERRO_CONFIG"

    res_alvo = consultar_alvo_sessao_diag(1, 10, 20)
    assert res_alvo.get("encontrado") is False
    assert res_alvo.get("motivo") == "ERRO_CONFIG"


def test_ausencia_oracle_user_kill_sem_conexao(monkeypatch):
    """Ausência de ORACLE_USER_KILL resulta em ERRO_CONFIG sem conexão para matar_sessao_oracle."""
    def fail_connect(*args, **kwargs):
        pytest.fail("oracledb.connect não deve ser chamado quando faltam credenciais de KILL")

    def fail_host(*args, **kwargs):
        pytest.fail("verificar_acessibilidade_host não deve ser chamado quando falta ORACLE_USER_KILL")

    monkeypatch.setattr(oracledb, "connect", fail_connect)
    monkeypatch.setattr(oracle_dba, "verificar_acessibilidade_host", fail_host)
    # D3: só o usuário falta; senha e DSN fictícios (sem o .env real, o teste não passa "por acaso")
    monkeypatch.setenv("ORACLE_PASSWORD_KILL", "senha-fake")
    monkeypatch.setenv("ORACLE_DSN", "host-teste:1521/TESTE")
    monkeypatch.delenv("ORACLE_USER_KILL", raising=False)
    # Fase 2, K6 (D2; expectativa alterada, declarada no plano 9.9.4): o gate vem antes das credenciais, então
    # o ERRO_CONFIG só aparece com o kill habilitado.
    monkeypatch.setenv("OPS_KILL_PKG_VERSAO", "2")

    res = json.loads(matar_sessao_oracle(
        sid=10, serial=20, inst_id=1, identidade_esperada=dict(IDENTIDADE_VALIDA), ref_aprovacao=REF_VALIDO,
    ))
    assert res.get("status") == "erro"
    assert res.get("motivo") == "ERRO_CONFIG"


def test_aprovacao_negada_ou_sem_identificacao_sem_chamada_kill(monkeypatch, tmp_path):
    """Sem aprovação explícita ou sem identificador, nenhuma chamada à conta KILL é realizada."""
    chamadas_kill = []

    def mock_connect(*args, **kwargs):
        user_conectado = kwargs.get("user")
        if user_conectado == os.getenv("ORACLE_USER_KILL"):
            chamadas_kill.append(kwargs)
            pytest.fail("Conta KILL não deve ser acionada quando aprovação for negada ou sem identificação!")
        return None

    monkeypatch.setattr(oracledb, "connect", mock_connect)

    log_teste = tmp_path / "kill_approval_test.log"

    # Caso 1: Sem identificação do aprovador
    reg_recusa = registrar_log_aprovacao_kill(
        aprovador="NAO_INFORMADO",
        decisao="REJEITADO",
        hash_payload="hash_teste_123",
        parametros={"inst_id": 1, "sid": 100, "serial": 200},
        alvo={"username": "APP_USER", "status": "ACTIVE"},
        resultado_banco=None,
        motivo="SEM_IDENTIFICACAO",
        caminho_log=log_teste,
        fase="RESULTADO",
        id_intervencao="0" * 32,
        resultado_desconhecido=False,
    )
    assert reg_recusa["decisao"] == "REJEITADO"
    assert reg_recusa["motivo"] == "SEM_IDENTIFICACAO"
    assert reg_recusa["resultado_banco"] is None
    assert len(chamadas_kill) == 0

    # Caso 2: Rejeitado pelo DBA humano
    reg_negado = registrar_log_aprovacao_kill(
        aprovador="dba_marcos",
        decisao="REJEITADO",
        hash_payload="hash_teste_456",
        parametros={"inst_id": 1, "sid": 100, "serial": 200},
        alvo={"username": "APP_USER", "status": "ACTIVE"},
        resultado_banco=None,
        motivo="REJEITADO_PELO_APROVADOR",
        caminho_log=log_teste,
        fase="RESULTADO",
        id_intervencao="0" * 32,
        resultado_desconhecido=False,
    )
    assert reg_negado["decisao"] == "REJEITADO"
    assert reg_negado["aprovador"] == "dba_marcos"
    assert len(chamadas_kill) == 0


def test_hash_canonico_determinismo_e_formato_log(tmp_path):
    """Gera hash SHA-256 canônico independente da ordem de chaves e valida estrutura do log JSONL."""
    ts = "2026-11-17T12:00:00Z"
    alvo_a = {"inst_id": 1, "sid": 289, "serial#": 7021, "username": "STARTUP_DIAG", "status": "INACTIVE"}
    alvo_b = {"status": "INACTIVE", "username": "STARTUP_DIAG", "serial#": 7021, "sid": 289, "inst_id": 1}

    _, hash_a = gerar_payload_e_hash_aprovacao("matar_sessao_oracle", {"sid": 289, "serial": 7021, "inst_id": 1}, alvo_a, ts)
    _, hash_b = gerar_payload_e_hash_aprovacao("matar_sessao_oracle", {"inst_id": 1, "serial": 7021, "sid": 289}, alvo_b, ts)

    assert hash_a == hash_b, "Hash canônico deve ser determinístico e imune à ordem de chaves"
    assert len(hash_a) == 64

    # Gravação e conferência de log limpo sem senhas
    log_teste = tmp_path / "test_kill_audit.log"
    reg = registrar_log_aprovacao_kill(
        aprovador="dba_chefe",
        decisao="APROVADO",
        hash_payload=hash_a,
        parametros={"inst_id": 1, "sid": 289, "serial": 7021},
        alvo=alvo_a,
        resultado_banco="ENCERRADA",
        caminho_log=log_teste,
        fase="RESULTADO",
        id_intervencao="0" * 32,
        resultado_desconhecido=False,
    )
    assert reg["resultado_banco"] == "ENCERRADA"

    conteudo_log = log_teste.read_text(encoding="utf-8")
    assert "password" not in conteudo_log.lower()
    assert "senha" not in conteudo_log.lower()
    assert "dba_chefe" in conteudo_log
    assert hash_a in conteudo_log


# =============================================================================
# A2. TAREFA 1.9 — PRÉ-CONSULTA, INTEGRIDADE E DECISÃO (SEM CONEXÃO, MOCKS)
# =============================================================================
# Credenciais fictícias definidas só no processo de teste (nenhum valor do .env é usado
# nem impresso). oracledb.connect é substituído por um falso que separa DIAG e KILL.

from tests.fakes_oracle import (  # noqa: E402
    COLUNAS_ALVO,
    USER_DIAG_FAKE,
    USER_KILL_FAKE,
    _OracleFake,
    _linha_alvo,
    _sem_comentarios_sql,
)


@pytest.fixture
def ambiente_fake(monkeypatch):
    """Credenciais fictícias, rede sempre acessível e e-mail capturado (enviar_alerta_email mockado)."""
    # Fase 2 da R1 (decisao_c1.md §2.3; expectativa alterada, declarada): o kill exige OPS_KILL_PKG_VERSAO=2.
    monkeypatch.setenv("OPS_KILL_PKG_VERSAO", "2")
    monkeypatch.setenv("ORACLE_USER_DIAG", USER_DIAG_FAKE)
    monkeypatch.setenv("ORACLE_PASSWORD_DIAG", "senha-fake")
    monkeypatch.setenv("ORACLE_USER_KILL", USER_KILL_FAKE)
    monkeypatch.setenv("ORACLE_PASSWORD_KILL", "senha-fake")
    monkeypatch.setenv("ORACLE_DSN", "host-teste:1521/TESTE")
    monkeypatch.setattr(
        oracle_dba,
        "verificar_acessibilidade_host",
        lambda dsn, timeout=3.0: {"acessivel": True, "host": "host-teste", "porta": 1521, "latencia_ms": 0.1},
    )
    emails = []

    def enviar_alerta_email_mock(assunto, corpo):
        emails.append({"assunto": assunto, "corpo": corpo})
        return True, "mock"

    monkeypatch.setattr(oracle_dba, "enviar_alerta_email", enviar_alerta_email_mock)
    return emails


def _instalar_oracle(monkeypatch, oracle_fake):
    monkeypatch.setattr(oracledb, "connect", oracle_fake.connect)
    return oracle_fake


def _prompt_proibido(prep):
    pytest.fail("Prompt de aprovação não deve ser exibido para alvo recusado na pré-consulta")


def _aprovar(aprovador="dba_teste"):
    def _solicitar(prep):
        return "APROVADO", aprovador, None
    return _solicitar


ARGS_ALVO = {"inst_id": 1, "sid": 101, "serial": 202}


def test_alvo_background_retorna_nao_usuario_sem_prompt(monkeypatch, tmp_path, ambiente_fake):
    """Sessão com TYPE='BACKGROUND' -> NAO_USUARIO, sem prompt, sem conta KILL, sem e-mail."""
    oracle_fake = _instalar_oracle(
        monkeypatch,
        _OracleFake([_linha_alvo(username=None, program="oracle@db (PMON)", tipo="BACKGROUND")], kill_permitido=False),
    )

    res_alvo = consultar_alvo_sessao_diag(inst_id=1, sid=101, serial=202)
    assert res_alvo["encontrado"] is True
    assert res_alvo["elegivel"] is False
    assert res_alvo["motivo"] == "NAO_USUARIO"
    sql_diag = oracle_fake.sql_executado[0][1].lower()
    assert re.search(r"\btype\b", sql_diag), "Pré-consulta deve selecionar TYPE da GV$SESSION"

    oracle_fake.linhas_diag.append(_linha_alvo(username=None, program="oracle@db (PMON)", tipo="BACKGROUND"))
    desfecho = conduzir_kill_hitl(
        dict(ARGS_ALVO), solicitar_aprovacao=_prompt_proibido, canal="TESTE", caminho_log=tmp_path / "kill.log"
    )
    assert desfecho["prompt_exibido"] is False
    assert desfecho["motivo"] == "NAO_USUARIO"
    assert json.loads(desfecho["resultado_tool"])["status_banco"] == "NAO_USUARIO"
    assert oracle_fake.conexoes_kill == []
    assert ambiente_fake == []


@pytest.mark.parametrize("usuario", list(USUARIOS_PROTEGIDOS) + ["sys", "Startupadmin"])
def test_usuario_protegido_retorna_usuario_protegido_sem_prompt(monkeypatch, tmp_path, ambiente_fake, usuario):
    """Usuário da lista protegida (qualquer caixa) -> USUARIO_PROTEGIDO, sem prompt e sem conta KILL."""
    oracle_fake = _instalar_oracle(monkeypatch, _OracleFake([_linha_alvo(username=usuario)], kill_permitido=False))

    desfecho = conduzir_kill_hitl(
        dict(ARGS_ALVO), solicitar_aprovacao=_prompt_proibido, canal="TESTE", caminho_log=tmp_path / "kill.log"
    )
    assert desfecho["prompt_exibido"] is False
    assert desfecho["motivo"] == "USUARIO_PROTEGIDO"
    assert oracle_fake.conexoes_kill == []
    assert ambiente_fake == []


def test_usuario_nulo_tipo_user_retorna_usuario_protegido(monkeypatch, ambiente_fake):
    """Mesma regra do pacote: TYPE='USER' com username nulo é tratado como USUARIO_PROTEGIDO."""
    _instalar_oracle(monkeypatch, _OracleFake([_linha_alvo(username=None)], kill_permitido=False))
    res = consultar_alvo_sessao_diag(inst_id=1, sid=101, serial=202)
    assert res["elegivel"] is False
    assert res["motivo"] == "USUARIO_PROTEGIDO"


def test_lista_protegida_alinhada_ao_pacote():
    """USUARIOS_PROTEGIDOS é idêntica à constante c_protegidos de PKG_OPS_KILL (db/ops_kill.sql, só leitura)."""
    assert set(USUARIOS_PROTEGIDOS) == {"SYS", "SYSTEM", "DBSNMP", "SYSMAN", "OUTLN", "STARTUPADMIN", "OPS_OWNER"}
    sql = (ROOT_DIR_TESTE / "db" / "ops_kill.sql").read_text(encoding="utf-8")
    m = re.search(r"c_protegidos\s+CONSTANT\s+VARCHAR2\(\d+\)\s*:=\s*'([^']*)'", sql, re.IGNORECASE)
    assert m, "Constante c_protegidos não encontrada em db/ops_kill.sql"
    lista_pacote = {u for u in m.group(1).split(",") if u}
    assert set(USUARIOS_PROTEGIDOS) == lista_pacote


def test_hash_divergente_na_reconsulta_retorna_alvo_alterado_sem_conta_kill(
    monkeypatch, tmp_path, ambiente_fake, caplog
):
    """Identidade muda entre aprovação e execução -> ALVO_ALTERADO, sem connect KILL, ocorrência no log."""
    linha_aprovada = _linha_alvo(program="app.exe")
    linha_reconsulta = _linha_alvo(program="outro_programa.exe")  # mesmo inst_id/sid/serial, outro programa
    oracle_fake = _instalar_oracle(monkeypatch, _OracleFake([linha_aprovada, linha_reconsulta], kill_permitido=False))
    log_aprovacao = tmp_path / "kill.log"

    with caplog.at_level(logging.WARNING, logger=oracle_dba.logger.name):
        desfecho = conduzir_kill_hitl(
            dict(ARGS_ALVO), solicitar_aprovacao=_aprovar(), canal="TESTE", caminho_log=log_aprovacao
        )

    assert desfecho["prompt_exibido"] is True
    assert desfecho["decisao"] == "APROVADO"
    assert desfecho["resultado_banco"] == "ALVO_ALTERADO"
    assert desfecho["executado"] is False
    assert oracle_fake.conexoes_kill == [], "Conta KILL não pode ser conectada com hash divergente"
    assert oracle_fake.conexoes.count(USER_DIAG_FAKE) == 2, "Esperadas pré-consulta e reconsulta pela DIAG"
    assert any("ALVO_ALTERADO" in r.getMessage() for r in caplog.records)

    registro = json.loads(log_aprovacao.read_text(encoding="utf-8").strip().splitlines()[-1])
    assert registro["decisao"] == "APROVADO"
    assert registro["resultado_banco"] == "ALVO_ALTERADO"

    assert len(ambiente_fake) == 1
    assert "Aprovada" not in ambiente_fake[0]["assunto"]
    assert "NÃO executada" in ambiente_fake[0]["assunto"]


def test_hash_identidade_ignora_campos_volateis():
    """status, event, sql_id e timestamp não entram no hash; program sim."""
    base = dict(zip([c.lower() for c in COLUNAS_ALVO], _linha_alvo()))
    volatil = dict(base, status="INACTIVE", event="db file sequential read", sql_id="aaaaaaaaaaaaa")
    assert calcular_hash_identidade(base) == calcular_hash_identidade(volatil)
    assert calcular_hash_identidade(base) != calcular_hash_identidade(dict(base, program="outro.exe"))

    _, h1 = gerar_payload_e_hash_aprovacao("matar_sessao_oracle", ARGS_ALVO, base, "2026-11-17T12:00:00Z")
    _, h2 = gerar_payload_e_hash_aprovacao("matar_sessao_oracle", ARGS_ALVO, volatil, "2026-11-17T13:00:00Z")
    assert h1 == h2


def test_inst_id_ausente_param_invalido_sem_conexao(monkeypatch, tmp_path):
    """inst_id ausente -> PARAM_INVALIDO sem consulta nem conexão; schema sem default e com inst_id obrigatório."""
    def fail_connect(*args, **kwargs):
        pytest.fail("oracledb.connect não deve ser chamado sem inst_id")

    monkeypatch.setattr(oracledb, "connect", fail_connect)

    with pytest.raises(TypeError):
        matar_sessao_oracle(
            sid=10, serial=20, identidade_esperada=dict(IDENTIDADE_VALIDA), ref_aprovacao=REF_VALIDO,
        )

    for inst_invalido in (None, True, 1.5, "1a", "", 0, -3):
        res_inv = json.loads(matar_sessao_oracle(
            sid=10, serial=20, inst_id=inst_invalido,
            identidade_esperada=dict(IDENTIDADE_VALIDA), ref_aprovacao=REF_VALIDO,
        ))
        assert res_inv["motivo"] == "PARAM_INVALIDO", f"inst_id={inst_invalido!r} deveria ser recusado"

    desfecho = conduzir_kill_hitl(
        {"sid": 10, "serial": 20}, solicitar_aprovacao=_prompt_proibido, canal="TESTE", caminho_log=tmp_path / "k.log"
    )
    assert desfecho["prompt_exibido"] is False
    assert desfecho["motivo"] == "PARAM_INVALIDO"

    schema_kill = next(t for t in oracle_tools_schema if t["function"]["name"] == "matar_sessao_oracle")
    props = schema_kill["function"]["parameters"]
    assert "inst_id" in props["required"]
    assert "default" not in props["properties"]["inst_id"]


def test_assinatura_sem_default_para_inst_id():
    """Nenhuma função pública definida em oracle_dba tem parâmetro inst_id com default."""
    com_default = []
    for nome, obj in vars(oracle_dba).items():
        if nome.startswith("_") or not inspect.isfunction(obj) or obj.__module__ != oracle_dba.__name__:
            continue
        param = inspect.signature(obj).parameters.get("inst_id")
        if param is not None and param.default is not inspect.Parameter.empty:
            com_default.append(nome)
    assert not com_default, f"inst_id com default em: {com_default}"


def _solicitar_capturando(captura, decisao="APROVADO", aprovador="dba_teste", motivo=None):
    """Prompt falso que guarda timestamp e hash do preparo e devolve a decisão pedida."""
    def _solicitar(prep):
        captura["ts"] = prep["timestamp"]
        captura["hash"] = prep["hash_identidade"]
        return decisao, aprovador, motivo
    return _solicitar


def _relogio_relativo(captura, delta):
    """Relógio injetado: instante da preparação (capturado no prompt) + delta."""
    return lambda: datetime.fromisoformat(captura["ts"]) + delta


@pytest.mark.parametrize(
    "delta",
    [timedelta(seconds=300), timedelta(seconds=301), timedelta(days=1), timedelta(seconds=-1)],
    ids=["fronteira_300s", "301s", "1_dia", "futuro"],
)
def test_aprovacao_expirada_vira_timeout(monkeypatch, tmp_path, ambiente_fake, delta):
    """APROVADO fora de [0, TTL) -> TIMEOUT/APROVACAO_EXPIRADA, sem reconsulta, 0 KILL, 0 e-mail."""
    assert oracle_dba.APROVACAO_TTL_SEGUNDOS == 300
    oracle_fake = _instalar_oracle(monkeypatch, _OracleFake([_linha_alvo()], kill_permitido=False))
    log = tmp_path / "kill.log"
    cap = {}

    desfecho = conduzir_kill_hitl(
        dict(ARGS_ALVO),
        solicitar_aprovacao=_solicitar_capturando(cap),
        canal="TESTE",
        caminho_log=log,
        agora=_relogio_relativo(cap, delta),
    )

    assert desfecho["prompt_exibido"] is True
    assert desfecho["decisao"] == "TIMEOUT"
    assert desfecho["motivo"] == "APROVACAO_EXPIRADA"
    assert desfecho["executado"] is False
    assert desfecho["resultado_banco"] is None
    assert desfecho["assunto_email"] is None
    assert oracle_fake.conexoes_kill == []
    assert oracle_fake.conexoes.count(USER_DIAG_FAKE) == 1, "não deve haver reconsulta DIAG após expirar"
    assert ambiente_fake == []

    tool = json.loads(desfecho["resultado_tool"])
    assert tool["decisao"] == "TIMEOUT"
    assert tool["executado"] is False
    assert tool["motivo"] == "APROVACAO_EXPIRADA"

    registros = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines()]
    assert len(registros) == 1
    reg = registros[0]
    assert reg["fase"] == "RESULTADO"
    assert reg["decisao"] == "TIMEOUT"
    assert reg["motivo"] == "APROVACAO_EXPIRADA"
    assert reg["resultado_banco"] is None
    assert reg["aprovador"] == "dba_teste"
    assert reg["hash_payload"] == cap["hash"]
    assert "status_banco" not in reg

    # Fail-closed: preparado_em ausente, vazio, inválido ou sem fuso -> TIMEOUT, 0 KILL
    instante = datetime(2026, 11, 17, 12, 0, tzinfo=timezone.utc)
    for preparado_em in (None, "", "lixo", "2026-11-17T12:00:00"):
        res = registrar_decisao_kill(
            decisao="APROVADO", aprovador="dba_teste", inst_id=1, sid=101, serial=202,
            alvo={}, hash_aprovado="hash-fake", canal="TESTE", preparado_em=preparado_em,
            caminho_log=log, agora=lambda: instante,
        )
        assert res["decisao"] == "TIMEOUT", f"preparado_em={preparado_em!r}"
        assert res["motivo"] == "APROVACAO_EXPIRADA"
        assert res["executado"] is False
    assert oracle_fake.conexoes_kill == []
    assert ambiente_fake == []

    # Só APROVADO é convertido: REJEITADO após o TTL continua REJEITADO
    oracle_fake.linhas_diag.append(_linha_alvo())
    cap_rej = {}
    desfecho_rej = conduzir_kill_hitl(
        dict(ARGS_ALVO),
        solicitar_aprovacao=_solicitar_capturando(cap_rej, decisao="REJEITADO", motivo="REJEITADO_PELO_APROVADOR"),
        canal="TESTE",
        caminho_log=log,
        agora=_relogio_relativo(cap_rej, timedelta(seconds=301)),
    )
    assert desfecho_rej["decisao"] == "REJEITADO"
    assert desfecho_rej["motivo"] == "REJEITADO_PELO_APROVADOR"
    assert oracle_fake.conexoes_kill == []


@pytest.mark.parametrize(
    "delta",
    [timedelta(0), timedelta(seconds=299, microseconds=999999)],
    ids=["0s", "299_999999s"],
)
def test_aprovacao_dentro_do_ttl_executa(monkeypatch, tmp_path, ambiente_fake, delta):
    """APROVADO dentro de [0, TTL) segue o fluxo normal: reconsulta, 1 KILL, e-mail de aprovada."""
    oracle_fake = _instalar_oracle(monkeypatch, _OracleFake([_linha_alvo(), _linha_alvo()], status_pkg="ENCERRADA"))
    log = tmp_path / "kill.log"
    cap = {}

    desfecho = conduzir_kill_hitl(
        dict(ARGS_ALVO),
        solicitar_aprovacao=_solicitar_capturando(cap),
        canal="TESTE",
        caminho_log=log,
        agora=_relogio_relativo(cap, delta),
    )

    assert desfecho["decisao"] == "APROVADO"
    assert desfecho["executado"] is True
    assert desfecho["resultado_banco"] == "ENCERRADA"
    assert oracle_fake.conexoes_kill == [USER_KILL_FAKE]
    assert oracle_fake.conexoes.count(USER_DIAG_FAKE) == 2
    assert len(ambiente_fake) == 1
    assert ambiente_fake[0]["assunto"].startswith("[AGENTE DBA] Intervenção Aprovada por dba_teste")

    registros = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines()]
    assert len(registros) == 2  # decisão 1: INTENCAO + RESULTADO
    intencao, resultado = registros
    assert intencao["fase"] == "INTENCAO"
    assert intencao["decisao"] == "APROVADO"
    assert intencao["resultado_banco"] is None
    assert resultado["fase"] == "RESULTADO"
    assert intencao["id_intervencao"] == resultado["id_intervencao"]
    assert re.fullmatch(r"[0-9a-f]{32}", resultado["id_intervencao"])
    assert resultado["decisao"] == "APROVADO"
    assert resultado["motivo"] is None


def test_resultado_nao_usuario_com_aprovacao_nao_envia_email_de_aprovada(monkeypatch, tmp_path, ambiente_fake):
    """APROVADO + PKG retornando NAO_USUARIO -> e-mail "NÃO executada", nunca assunto de aprovada."""
    linha = _linha_alvo()
    oracle_fake = _instalar_oracle(monkeypatch, _OracleFake([linha, linha], status_pkg="NAO_USUARIO"))

    desfecho = conduzir_kill_hitl(
        dict(ARGS_ALVO), solicitar_aprovacao=_aprovar(), canal="TESTE", caminho_log=tmp_path / "kill.log"
    )

    assert oracle_fake.conexoes_kill == [USER_KILL_FAKE]
    assert any("PKG_OPS_KILL.KILL_SESSION" in sql for conta, sql, _ in oracle_fake.sql_executado if conta == "KILL")
    assert desfecho["decisao"] == "APROVADO"
    assert desfecho["resultado_banco"] == "NAO_USUARIO"
    assert desfecho["executado"] is False
    assert len(ambiente_fake) == 1
    assunto = ambiente_fake[0]["assunto"]
    assert "Aprovada" not in assunto
    assert "NÃO executada" in assunto
    assert "NAO_USUARIO" in assunto
    assert "NAO_USUARIO" in ambiente_fake[0]["corpo"]


def test_registro_log_contem_decisao_e_resultado_banco_separados(monkeypatch, tmp_path, ambiente_fake):
    """Registro JSONL grava decisao e resultado_banco em campos distintos (aprovado-executado e rejeitado)."""
    linha = _linha_alvo()
    _instalar_oracle(monkeypatch, _OracleFake([linha, linha], status_pkg="ENCERRADA"))
    log_aprovacao = tmp_path / "kill.log"

    desfecho = conduzir_kill_hitl(
        dict(ARGS_ALVO), solicitar_aprovacao=_aprovar("dba_chefe"), canal="TESTE", caminho_log=log_aprovacao
    )
    assert desfecho["executado"] is True

    _instalar_oracle(monkeypatch, _OracleFake([linha], kill_permitido=False))
    conduzir_kill_hitl(
        dict(ARGS_ALVO),
        solicitar_aprovacao=lambda prep: ("REJEITADO", "dba_chefe", "REJEITADO_PELO_APROVADOR"),
        canal="TESTE",
        caminho_log=log_aprovacao,
    )

    registros = [json.loads(l) for l in log_aprovacao.read_text(encoding="utf-8").splitlines()]
    assert len(registros) == 3  # decisão 1: INTENCAO + RESULTADO do aprovado, mais o REJEITADO
    intencao, aprovado, rejeitado = registros
    for reg in registros:
        assert "decisao" in reg and "resultado_banco" in reg
        assert "status_banco" not in reg

    assert intencao["fase"] == "INTENCAO"
    assert intencao["decisao"] == "APROVADO"
    assert intencao["resultado_banco"] is None
    assert aprovado["fase"] == "RESULTADO"
    assert intencao["id_intervencao"] == aprovado["id_intervencao"]
    assert re.fullmatch(r"[0-9a-f]{32}", aprovado["id_intervencao"])
    assert rejeitado["fase"] == "RESULTADO"
    assert aprovado["decisao"] == "APROVADO"
    assert aprovado["resultado_banco"] == "ENCERRADA"
    assert rejeitado["decisao"] == "REJEITADO"
    assert rejeitado["resultado_banco"] is None
    assert rejeitado["motivo"] == "REJEITADO_PELO_APROVADOR"

    assert len(ambiente_fake) == 1
    assert ambiente_fake[0]["assunto"].startswith("[AGENTE DBA] Intervenção Aprovada por dba_chefe")

    conteudo = log_aprovacao.read_text(encoding="utf-8")
    assert "senha-fake" not in conteudo


def test_log_real_de_aprovacao_intacto(snapshot_log_real_inicio):
    """O log real de aprovação (stat apenas) não mudou desde o início da sessão."""
    real = Path(__file__).resolve().parent.parent / "data" / "logs" / "kill_approval.log"
    try:
        st = real.stat()
        atual = (True, st.st_size, st.st_mtime_ns)
    except FileNotFoundError:
        atual = (False, None, None)
    assert atual == snapshot_log_real_inicio


def test_caminho_padrao_redirecionado(isolar_log_aprovacao):
    """registrar_log_aprovacao_kill sem caminho_log grava no tmp redirecionado, não no real."""
    real = Path(__file__).resolve().parent.parent / "data" / "logs" / "kill_approval.log"
    assert oracle_dba.CAMINHO_LOG_APROVACAO_PADRAO == isolar_log_aprovacao
    assert oracle_dba._caminho_log_efetivo(None) == isolar_log_aprovacao
    assert isolar_log_aprovacao != real
    assert not isolar_log_aprovacao.exists()

    registrar_log_aprovacao_kill(
        "dba_teste", "REJEITADO", "hash-fake", {"sid": 1}, motivo="TESTE",
        fase="RESULTADO", id_intervencao="0" * 32, resultado_desconhecido=False,
    )

    assert isolar_log_aprovacao.exists()
    registro = json.loads(isolar_log_aprovacao.read_text(encoding="utf-8").splitlines()[0])
    assert registro["aprovador"] == "dba_teste"


# =============================================================================
# A3. ITEM 6 v2 (1.11-V2-item6, passo 5a) — IDENTIDADE E REF NO KILL (SÓ MOCK, SEM ORACLE_SANDBOX)
# =============================================================================
# Especificação: docs/entregas/1.11/v2_refeito/decisao.md §7 (D6) e §9 (T1-T10; T6 fica de fora deste passo).
# O mock prova binds, formais, ordem, valores, tipo e tratamento de p_status; NÃO prova a comparação no
# servidor, o PLS-00306 real nem o NLS (isso é do ensaio sandbox 4.1).

ORDEM_V2 = [
    "p_inst_id", "p_sid", "p_serial", "p_username_esperado", "p_program_esperado", "p_machine_esperado",
    "p_logon_time_esperado", "p_ref_aprovacao", "p_status",
]
LOGON_TIME_PADRAO = datetime(2026, 11, 23, 10, 0, 0)


def _binds_kill(oracle_fake):
    """Os (sql, binds) de cada execute da conta KILL, na ordem."""
    return [(sql, binds) for conta, sql, binds in oracle_fake.sql_executado if conta == "KILL"]


def _fluxo_aprovado(monkeypatch, tmp_path, oracle_fake, argumentos=None):
    """Roda o fluxo completo (preparar -> aprovar -> reconsulta -> kill) com o fake; devolve (desfecho, log)."""
    _instalar_oracle(monkeypatch, oracle_fake)
    log = tmp_path / "kill.log"
    desfecho = conduzir_kill_hitl(
        dict(argumentos or ARGS_ALVO), solicitar_aprovacao=_aprovar(), canal="TESTE", caminho_log=log
    )
    registros = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []
    return desfecho, registros


# ---- T1: assinaturas (D4) ----------------------------------------------------

@pytest.mark.parametrize(
    "funcao, nomes",
    [
        (matar_sessao_oracle, ("identidade_esperada", "ref_aprovacao")),
        (oracle_dba.executar_kill_verificado, ("aprovacao_expirada", "ref_aprovacao")),
    ],
    ids=["matar_sessao_oracle", "executar_kill_verificado"],
)
def test_t1_assinatura_keyword_only_sem_default(funcao, nomes):
    """T1: identidade_esperada/ref_aprovacao (e aprovacao_expirada) são KEYWORD_ONLY, sem default."""
    params = inspect.signature(funcao).parameters
    for nome in nomes:
        assert nome in params, f"{funcao.__name__} sem o parâmetro {nome}"
        assert params[nome].kind is inspect.Parameter.KEYWORD_ONLY, f"{nome} deve ser keyword-only"
        assert params[nome].default is inspect.Parameter.empty, f"{nome} não pode ter default"


# ---- T2: validação local antes do getenv (D1, D5) -----------------------------

def _ident(**sobrescritas):
    ident = dict(IDENTIDADE_VALIDA)
    ident.update(sobrescritas)
    return ident


def _ident_sem(chave):
    ident = dict(IDENTIDADE_VALIDA)
    del ident[chave]
    return ident


_SENT = "SENTINELA_NAO_ECOAR"

CASOS_IDENTIDADE_INVALIDA = [
    pytest.param(None, REF_VALIDO, (), id="identidade_none"),
    pytest.param([("username", "APP_USER")], REF_VALIDO, (), id="identidade_lista"),
    pytest.param(_ident_sem("machine"), REF_VALIDO, (), id="chave_faltando"),
    pytest.param(dict(IDENTIDADE_VALIDA, extra=_SENT), REF_VALIDO, (_SENT,), id="chave_extra"),
    pytest.param(_ident(username=""), REF_VALIDO, (), id="username_vazio"),
    pytest.param(_ident(username=None), REF_VALIDO, (), id="username_none"),
    pytest.param(_ident(username=123), REF_VALIDO, (), id="username_int"),
    pytest.param(_ident(program=123), REF_VALIDO, (), id="program_int"),
    pytest.param(_ident(machine=123), REF_VALIDO, (), id="machine_int"),
    pytest.param(_ident(logon_time=None), REF_VALIDO, (), id="logon_none"),
    pytest.param(_ident(logon_time="2026-11-23 10:00:00"), REF_VALIDO, ("2026-11-23 10:00:00",), id="logon_str"),
    pytest.param(_ident(logon_time=date(2026, 11, 23)), REF_VALIDO, (), id="logon_date"),
    pytest.param(
        _ident(logon_time=datetime(2026, 11, 23, 10, 0, 0, tzinfo=timezone.utc)), REF_VALIDO, ("+00:00",),
        id="logon_tz_aware",
    ),
    pytest.param(_ident(logon_time=datetime(2026, 11, 23, 10, 0, 0, 1)), REF_VALIDO, (), id="logon_microsecond"),
    pytest.param(dict(IDENTIDADE_VALIDA), None, (), id="ref_none"),
    pytest.param(dict(IDENTIDADE_VALIDA), REF_VALIDO.encode("ascii"), (), id="ref_bytes"),
    pytest.param(dict(IDENTIDADE_VALIDA), "f" * 31, ("f" * 31,), id="ref_31_hex"),
    pytest.param(dict(IDENTIDADE_VALIDA), "F" * 32, ("F" * 32,), id="ref_maiusculo"),
    pytest.param(dict(IDENTIDADE_VALIDA), "f" * 33, ("f" * 33,), id="ref_33_hex"),
    pytest.param(dict(IDENTIDADE_VALIDA), "g" * 32, ("g" * 32,), id="ref_32_nao_hex"),
    pytest.param(dict(IDENTIDADE_VALIDA), REF_VALIDO + "\n", (), id="ref_hex_newline"),
    pytest.param(_ident(username="u" * 129), REF_VALIDO, ("u" * 129,), id="username_129_caracteres"),
    pytest.param(_ident(program="p" * 129), REF_VALIDO, ("p" * 129,), id="program_129_caracteres"),
    pytest.param(_ident(machine="m" * 129), REF_VALIDO, ("m" * 129,), id="machine_129_caracteres"),
    # K4/A10 parte 1 (mata m25): "" é inválido também onde None é aceito (no Oracle '' é NULL)
    pytest.param(_ident(program=""), REF_VALIDO, (), id="program_vazio"),
    pytest.param(_ident(machine=""), REF_VALIDO, (), id="machine_vazio"),
]


@pytest.mark.parametrize("identidade, ref, sentinelas", CASOS_IDENTIDADE_INVALIDA)
def test_t2_identidade_obrigatoria_param_invalido(monkeypatch, identidade, ref, sentinelas):
    """T2: identidade/ref inválidos -> PARAM_INVALIDO, sem connect, com credenciais KILL AUSENTES (a validação
    vem antes do getenv: ERRO_CONFIG indicaria a ordem errada); a mensagem só nomeia campos."""
    def fail_connect(*args, **kwargs):
        pytest.fail("oracledb.connect não deve ser chamado para identidade/ref inválidos")

    def fail_host(*args, **kwargs):
        pytest.fail("verificar_acessibilidade_host não deve ser chamado para identidade/ref inválidos")

    monkeypatch.setattr(oracledb, "connect", fail_connect)
    monkeypatch.setattr(oracle_dba, "verificar_acessibilidade_host", fail_host)
    for nome in ("ORACLE_USER_KILL", "ORACLE_PASSWORD_KILL", "ORACLE_DSN"):
        monkeypatch.delenv(nome, raising=False)

    bruto = matar_sessao_oracle(sid=10, serial=20, inst_id=1, identidade_esperada=identidade, ref_aprovacao=ref)
    res = json.loads(bruto)
    assert res["motivo"] == "PARAM_INVALIDO", f"obtido {res.get('motivo')!r}: a validação deve vir antes do getenv"
    assert res["status"] == "recusado"
    assert res["status_banco"] == "PARAM_INVALIDO"
    for sentinela in sentinelas:
        assert sentinela not in bruto, "a mensagem não pode ecoar valores recebidos"
    assert "BEGIN" not in bruto and "=>" not in bruto


# ---- T3: os 9 binds com valores exatos (D1) ----------------------------------

@pytest.mark.parametrize(
    "program, machine",
    [(None, "SRV-App01 "), ("App.EXE ", None)],
    ids=["program_none", "machine_none"],
)
def test_t3_nove_binds_valores_exatos(monkeypatch, ambiente_fake, program, machine):
    """T3: 9 binds nomeados, na ordem da spec; None vai como None; maiúsculas e espaço final idênticos (sem
    strip/upper/str); logon_time vai numa var DATE; exatamente 1 execute na conta KILL."""
    oracle_fake = _instalar_oracle(monkeypatch, _OracleFake([], status_pkg="ENCERRADA"))
    ident = {"username": "App_User ", "program": program, "machine": machine, "logon_time": LOGON_TIME_PADRAO}

    res = json.loads(
        matar_sessao_oracle(sid=101, serial=202, inst_id=3, identidade_esperada=ident, ref_aprovacao=REF_VALIDO)
    )
    assert res["status_banco"] == "ENCERRADA"

    execucoes = _binds_kill(oracle_fake)
    assert len(execucoes) == 1, "exatamente 1 execute na conta KILL"
    sql, binds = execucoes[0]
    assert list(binds) == ORDEM_V2
    # K6/N7: os formais são conferidos no SQL cru (um formal só em comentário reprova, K6.5 §3.1) e os pares no
    # SQL sem comentários (`--` e `/* ... */`), como o Oracle o lê; os dois juntos reprovam nos dois sentidos.
    sql_efetivo = _sem_comentarios_sql(sql)
    assert re.findall(r"\b(p_\w+)\s*=>", sql) == ORDEM_V2
    assert re.findall(r"\b(p_\w+)\s*=>\s*:(\w+)\b", sql_efetivo) == [(n, n) for n in ORDEM_V2]
    assert binds["p_inst_id"] == 3 and binds["p_sid"] == 101 and binds["p_serial"] == 202
    assert binds["p_username_esperado"] == "App_User " and type(binds["p_username_esperado"]) is str
    assert binds["p_program_esperado"] == program and (program is None) == (binds["p_program_esperado"] is None)
    assert binds["p_machine_esperado"] == machine and (machine is None) == (binds["p_machine_esperado"] is None)
    assert binds["p_ref_aprovacao"] == REF_VALIDO
    assert binds["p_logon_time_esperado"].tipo is oracledb.DB_TYPE_DATE
    assert binds["p_logon_time_esperado"].getvalue() == LOGON_TIME_PADRAO
    assert type(binds["p_logon_time_esperado"].getvalue()) is datetime
    assert binds["p_status"].tipo is oracledb.DB_TYPE_VARCHAR


# ---- K3 (correcao/decisao_c1.md §10; plano 8.2 e 8.5): limite em caracteres x bytes, erro antes do execute,
#      chave ausente na reconsulta e identidade de 1 caractere ----

CAMPOS_TEXTO_IDENTIDADE = ["username", "program", "machine"]


@pytest.mark.parametrize("campo", CAMPOS_TEXTO_IDENTIDADE)
@pytest.mark.parametrize(
    "valor, status_esperado",
    [
        ("é" * 128, "PARAM_INVALIDO"),  # hipótese AL32UTF8: 128 caracteres = 256 bytes; o MODELO é WE8MSWIN1252 (T6d)
        ("é" * 64, "ENCERRADA"),  # 128 bytes: passa nos dois
        ("a" * 128, "ENCERRADA"),  # exatamente no limite: passa (>= 128 seria erro de fronteira)
    ],
    ids=["e_128_caracteres_256_bytes", "e_64_caracteres_128_bytes", "a_128_caracteres"],
)
def test_k3_a44_limite_local_em_caracteres_e_limite_do_pkg_em_bytes(monkeypatch, ambiente_fake, campo, valor, status_esperado):
    """K3 (A4.4; mata M_LIMITE_GE_128 e m27): o valor passa pela validação local (1 execute na conta KILL, bind
    idêntico ao valor) e o status vem do fake, que simula o LENGTHB > 128 do PKG com a HIPÓTESE de banco
    multibyte AL32UTF8. O caso "é"*128 é recusa do PKG nessa hipótese: desconhecido False e nada executado. O MODELO
    é WE8MSWIN1252 (leitura P4), onde o caso é provado no banco pelo T6d (1.11-sandbox-transicao, C1b §3)."""
    oracle_fake = _instalar_oracle(monkeypatch, _OracleFake([], status_pkg="ENCERRADA"))
    ident = _ident(**{campo: valor})

    res = json.loads(
        matar_sessao_oracle(sid=101, serial=202, inst_id=1, identidade_esperada=ident, ref_aprovacao=REF_VALIDO)
    )

    execucoes = _binds_kill(oracle_fake)
    assert len(execucoes) == 1, "a validação local deve aceitar o valor (limite em caracteres): 1 execute KILL"
    assert execucoes[0][1][f"p_{campo}_esperado"] == valor
    assert res["status_banco"] == status_esperado
    assert res["resultado_desconhecido"] is False
    if status_esperado == "PARAM_INVALIDO":
        assert "executado para" not in res["mensagem"]


@pytest.mark.parametrize("erro_fake", ["erro_var_kill", "erro_setvalue"])
@pytest.mark.parametrize(
    "excecao, motivo_esperado",
    [
        (oracledb.DatabaseError("ORA-00600: erro fake antes do execute"), "ERRO_ORACLE"),
        (RuntimeError("falha fake antes do execute"), "RuntimeError"),
    ],
    ids=["oracle_error", "excecao_generica"],
)
def test_k3_a7a_erro_antes_do_execute_nao_e_desconhecido_e_nao_executa(
    monkeypatch, ambiente_fake, erro_fake, excecao, motivo_esperado
):
    """K3 (A7a; mata M_EXEC_INICIADO_ANTES_VAR): erro no cursor.var ou no setvalue, antes do execute, prova que o
    PKG não rodou: resultado_desconhecido False e 0 execute na conta KILL."""
    oracle_fake = _instalar_oracle(monkeypatch, _OracleFake([], status_pkg="ENCERRADA", **{erro_fake: excecao}))

    res = json.loads(
        matar_sessao_oracle(
            sid=101, serial=202, inst_id=1, identidade_esperada=dict(IDENTIDADE_VALIDA), ref_aprovacao=REF_VALIDO,
        )
    )

    assert oracle_fake.conexoes_kill == [USER_KILL_FAKE], "a conexão KILL abriu e o erro veio depois dela"
    assert _binds_kill(oracle_fake) == [], "0 execute na conta KILL"
    assert res["motivo"] == motivo_esperado
    assert res["resultado_desconhecido"] is False
    assert oracle_dba.MENSAGEM_RESULTADO_DESCONHECIDO not in res["mensagem"]


def _reconsulta_diag(**sobrescritas):
    """Retorno de consultar_alvo_sessao_diag com o alvo completo e program/machine None (valores aceitos)."""
    alvo = {
        "inst_id": 1, "sid": 101, "serial#": 202, "username": "APP_USER", "program": None, "machine": None,
        "logon_time": LOGON_TIME_PADRAO,
    }
    alvo.update(sobrescritas)
    return {"encontrado": True, "elegivel": True, "alvo": alvo}


def _executar_verificado(hash_aprovado):
    return oracle_dba.executar_kill_verificado(
        inst_id=1, sid=101, serial=202, hash_aprovado=hash_aprovado,
        aprovacao_expirada=lambda: False, ref_aprovacao=REF_VALIDO,
    )


@pytest.mark.parametrize(
    "chaves_ausentes", [("program",), ("machine",), ("program", "machine")],
    ids=["sem_program", "sem_machine", "sem_program_nem_machine"],
)
def test_k3_a7b_reconsulta_sem_a_chave_com_hash_igual_e_param_invalido_sem_conexao_kill(
    monkeypatch, ambiente_fake, chaves_ausentes
):
    """K3 (A7b; mata M_EXEC_KILL_GET_DEFAULT): a reconsulta não traz a chave program/machine e o hash bate (o hash
    lê a falta como None). A identidade enviada ao PKG só leva as chaves presentes; a falta de chave vira
    PARAM_INVALIDO na validação local, sem conexão KILL (um .get(c) a transformaria em None, que é aceito)."""
    hash_aprovado = oracle_dba.calcular_hash_identidade(_reconsulta_diag()["alvo"])
    reconsulta = _reconsulta_diag()
    for chave in chaves_ausentes:
        del reconsulta["alvo"][chave]
    assert oracle_dba.calcular_hash_identidade(reconsulta["alvo"]) == hash_aprovado
    monkeypatch.setattr(oracle_dba, "consultar_alvo_sessao_diag", lambda **kwargs: reconsulta)
    oracle_fake = _instalar_oracle(monkeypatch, _OracleFake([], status_pkg="ENCERRADA", kill_permitido=False))

    res = json.loads(_executar_verificado(hash_aprovado))

    assert res["motivo"] == "PARAM_INVALIDO" and res["status"] == "recusado"
    assert res["resultado_desconhecido"] is False
    assert oracle_fake.conexoes_kill == [], "sem conexão KILL"
    assert _binds_kill(oracle_fake) == []


def test_k3_a7b_controle_reconsulta_com_as_chaves_none_executa(monkeypatch, ambiente_fake):
    """K3 (A7b, controle): com as chaves presentes (valor None) a mesma reconsulta executa. Sem isto, o teste
    acima passaria também se qualquer reconsulta fosse recusada."""
    reconsulta = _reconsulta_diag()
    hash_aprovado = oracle_dba.calcular_hash_identidade(reconsulta["alvo"])
    monkeypatch.setattr(oracle_dba, "consultar_alvo_sessao_diag", lambda **kwargs: reconsulta)
    oracle_fake = _instalar_oracle(monkeypatch, _OracleFake([], status_pkg="ENCERRADA"))

    res = json.loads(_executar_verificado(hash_aprovado))

    assert res["status_banco"] == "ENCERRADA"
    assert len(_binds_kill(oracle_fake)) == 1


@pytest.mark.parametrize("campo", CAMPOS_TEXTO_IDENTIDADE)
def test_k3_a7d_texto_de_identidade_de_1_caractere_e_aceito(monkeypatch, ambiente_fake, campo):
    """K3 (A7d): len 1 é o mínimo aceito (A10 recusa só o vazio) nos 3 campos de texto."""
    oracle_fake = _instalar_oracle(monkeypatch, _OracleFake([], status_pkg="ENCERRADA"))

    res = json.loads(
        matar_sessao_oracle(
            sid=101, serial=202, inst_id=1, identidade_esperada=_ident(**{campo: "x"}), ref_aprovacao=REF_VALIDO,
        )
    )

    assert res["status_banco"] == "ENCERRADA"
    assert len(_binds_kill(oracle_fake)) == 1


# ---- T4: logon_time entra no hash (D3) ---------------------------------------

def test_t4_logon_time_diferente_na_reconsulta_alvo_alterado(monkeypatch, tmp_path, ambiente_fake):
    """T4: só o logon_time muda entre aprovação e reconsulta -> ALVO_ALTERADO, 0 conexões KILL, RESULTADO gravada."""
    aprovada = _linha_alvo(logon_time=datetime(2026, 11, 23, 10, 0, 0))
    reconsulta = _linha_alvo(logon_time=datetime(2026, 11, 23, 10, 0, 1))
    oracle_fake = _OracleFake([aprovada, reconsulta], kill_permitido=False)

    desfecho, registros = _fluxo_aprovado(monkeypatch, tmp_path, oracle_fake)

    assert desfecho["decisao"] == "APROVADO"
    assert desfecho["resultado_banco"] == "ALVO_ALTERADO"
    assert desfecho["executado"] is False
    assert oracle_fake.conexoes_kill == []
    assert [r["fase"] for r in registros] == ["INTENCAO", "RESULTADO"]
    assert registros[1]["resultado_banco"] == "ALVO_ALTERADO"
    assert registros[0]["id_intervencao"] == registros[1]["id_intervencao"]


# ---- T5: ALVO_DIVERGENTE não é execução (D5) ---------------------------------

def test_t5_alvo_divergente_nao_executado(monkeypatch, tmp_path, ambiente_fake):
    """T5: p_status=ALVO_DIVERGENTE -> executado False, e-mail 'NÃO executada', mensagem sem 'executado para',
    RESULTADO gravada. (A tela CLI/Web cai no ramo 'NÃO EXECUTADA' já existente: tests/test_fluxo_cli.py e
    tests/test_fluxo_web.py; este arquivo não importa main/app.)"""
    assert "ALVO_DIVERGENTE" not in oracle_dba.RESULTADOS_KILL_EXECUTADO
    oracle_fake = _OracleFake([_linha_alvo(), _linha_alvo()], status_pkg="ALVO_DIVERGENTE")

    desfecho, registros = _fluxo_aprovado(monkeypatch, tmp_path, oracle_fake)

    assert oracle_fake.conexoes_kill == [USER_KILL_FAKE]
    assert desfecho["resultado_banco"] == "ALVO_DIVERGENTE"
    assert desfecho["executado"] is False
    assert desfecho["resultado_desconhecido"] is False
    assert len(ambiente_fake) == 1
    assunto = ambiente_fake[0]["assunto"]
    assert "NÃO executada" in assunto and "Aprovada" not in assunto and "ALVO_DIVERGENTE" in assunto
    tool = json.loads(desfecho["resultado_tool"])
    assert tool["executado"] is False
    assert "executado para" not in tool["mensagem"]
    assert "NÃO executado" in tool["mensagem"]
    assert registros[-1]["fase"] == "RESULTADO" and registros[-1]["resultado_banco"] == "ALVO_DIVERGENTE"


# ---- T7: o resultado_tool do LLM não vaza ref, credenciais, identidade nem SQL (D5) ----

def _casos_t7():
    base = [_linha_alvo(), _linha_alvo()]
    micro = _linha_alvo(logon_time=datetime(2026, 11, 23, 10, 0, 0, 1))
    return [
        pytest.param(dict(linhas=base, fake=dict(status_pkg="ENCERRADA")), "ENCERRADA", id="encerrada"),
        pytest.param(dict(linhas=base, fake=dict(status_pkg="ALVO_DIVERGENTE")), "ALVO_DIVERGENTE", id="divergente"),
        # logon_time com microssegundo na DIAG: desde a correção A10 (parte 2) a recusa é antes do prompt HITL
        pytest.param(dict(linhas=[micro, micro], fake=dict(kill_permitido=False)), "PARAM_INVALIDO", id="param_invalido"),
        # R1 ampliada V3 (r1_ampliada/decisao_c1.md §8.2; asserções acrescentadas): o texto do erro não vai ao LLM,
        # o código sim.
        pytest.param(
            dict(
                linhas=base, fake=dict(erro_kill=oracledb.DatabaseError("ORA-00600: erro interno")),
                proibidos_extra=["erro interno"], presentes=["ORA-00600"],
            ),
            "ERRO_ORACLE", id="erro_oracle",
        ),
        # R1 ampliada V7 e V2 (casos novos): hashes do ALVO_ALTERADO e rede na reconsulta.
        pytest.param(
            dict(linhas=[_linha_alvo(), _linha_alvo(machine="outra-maquina")], fake=dict(kill_permitido=False)),
            "ALVO_ALTERADO", id="alvo_alterado",
        ),
        pytest.param(
            dict(linhas=base, fake=dict(kill_permitido=False), rede_falha_na_chamada=2),
            "HostInacessivelVPN", id="reconsulta_rede",
        ),
        # A5 (só :935, ramo D8): o DSN fictício também não pode ir ao LLM.
        # K6/N1 (asserção acrescentada, declarada no plano 8.12.3): o texto da exceção Python também não vai ao
        # LLM; depois do execute a mensagem do D8 leva só o nome do tipo (mata N1_D8_VAZA_STR_EXC).
        pytest.param(
            dict(
                linhas=base, fake=dict(status_pkg="ENCERRADA", erro_getvalue_status=RuntimeError("falha simulada")),
                # R1 ampliada (conferencia_c7.md §6.1; asserção acrescentada): nem a forma curta "PKG" no D8.
                proibidos_extra=["host-teste:1521/TESTE", "instancia", "falha simulada", "PKG"],
            ),
            "RuntimeError", id="d8",
        ),
    ]


@pytest.mark.parametrize("cenario_t7, esperado", _casos_t7())
def test_t7_resultado_tool_sem_ref_credenciais_identidade_nem_sql(
    monkeypatch, tmp_path, ambiente_fake, cenario_t7, esperado
):
    """T7: o JSON que volta ao LLM não traz id_intervencao/ref, senha ou usuário, valores de identidade nem SQL."""
    oracle_fake = _OracleFake(cenario_t7["linhas"], **cenario_t7["fake"])
    if cenario_t7.get("rede_falha_na_chamada"):
        chamadas = []

        def sonda(dsn, timeout=3.0):
            chamadas.append(1)
            falha = len(chamadas) == cenario_t7["rede_falha_na_chamada"]
            return {"acessivel": not falha, "host": "host-teste", "porta": 1521, "latencia_ms": 0.1,
                    "erro_rede": "recusado (fake)" if falha else None}

        monkeypatch.setattr(oracle_dba, "verificar_acessibilidade_host", sonda)
    desfecho, registros = _fluxo_aprovado(monkeypatch, tmp_path, oracle_fake)

    if esperado == "PARAM_INVALIDO":
        # Expectativa alterada, declarada (plano 8.10.2; correcao/decisao_c1.md ponto 5): a identidade inválida
        # da DIAG é recusada antes do prompt, sem KILL; o JSONL só tem o evento RECUSA_PRE_HITL, e o id dele
        # é o que não pode ir ao LLM. A cobertura do PARAM_INVALIDO de matar_sessao_oracle fica no T2.
        assert desfecho["prompt_exibido"] is False and desfecho["motivo"] == "PARAM_INVALIDO"
        assert oracle_fake.conexoes_kill == []
        assert [r["fase"] for r in registros] == ["RECUSA_PRE_HITL"]
        id_proibido = registros[0]["id_intervencao"]
    else:
        assert desfecho["resultado_banco"] == esperado
        id_proibido = desfecho["id_intervencao"]
    tool = desfecho["resultado_tool"]
    assert re.fullmatch(r"[0-9a-f]{32}", id_proibido)
    proibidos = [
        id_proibido, "senha-fake", USER_KILL_FAKE, USER_DIAG_FAKE,
        "APP_USER", "app.exe", "srv-app01", "2026-11-23 10:00:00", "2026-11-23T10:00:00",
        "BEGIN", "=>", "p_ref_aprovacao", "ref_aprovacao",
        # R1 ampliada (r1_ampliada/decisao_c1.md §8.2; asserções acrescentadas): DSN, host, chave instancia, nome
        # do pacote e aprovador em todo ramo, não só no d8 (plano 1.11-V2-item6 §8.8).
        "host-teste:1521/TESTE", "host-teste", "instancia", "PKG_OPS_KILL", "OPS_OWNER", "KILL_SESSION",
        "dba_teste", "recusado (fake)",
    ] + cenario_t7.get("proibidos_extra", [])
    for texto in proibidos:
        assert texto not in tool, f"resultado_tool de {esperado} traz {texto!r}"
    assert not re.search(r"[0-9a-f]{64}", tool), f"resultado_tool de {esperado} traz um hash de 64 hexadecimais"
    for texto in cenario_t7.get("presentes", []):
        assert texto in tool, f"resultado_tool de {esperado} perdeu {texto!r}"


# ---- K4 (A10 parte 2): identidade inválida da DIAG -> recusa antes do prompt, evento RECUSA_PRE_HITL ----
# decisao_c1.md ponto 5 e secao 10 (linha A10-2). O logon_time vai no ano 2001 para nunca coincidir com o
# timestamp (2026) do evento; os textos de identidade levam sentinelas que não são hexadecimais.

_USR_K4, _PROG_K4, _MACH_K4 = "USR_K4_SENT", "prog_k4_sent.exe", "mach-k4-sent"
_LOGON_MICRO_2001 = datetime(2001, 3, 4, 5, 6, 7, 123456)
_CHAVES_RECUSA_PRE_HITL = {"timestamp", "fase", "id_intervencao", "motivo", "campos_invalidos", "parametros"}

CASOS_RECUSA_PRE_HITL = [
    pytest.param(dict(logon_time=_LOGON_MICRO_2001), ["logon_time"], id="logon_microsecond"),
    pytest.param(dict(program=""), ["program"], id="program_vazio"),
    pytest.param(dict(machine=""), ["machine"], id="machine_vazio"),
    pytest.param(
        dict(program="", machine="", logon_time=_LOGON_MICRO_2001), ["program", "machine", "logon_time"],
        id="tres_campos_na_ordem_da_funcao",
    ),
]


def _linha_diag_k4(**sobrescritas):
    campos = dict(username=_USR_K4, program=_PROG_K4, machine=_MACH_K4, logon_time=datetime(2001, 3, 4, 5, 6, 7))
    campos.update(sobrescritas)
    return _linha_alvo(**campos)


def _sem_valores_de_identidade(texto):
    for proibido in (_USR_K4, _PROG_K4, _MACH_K4, "2001", "123456"):
        assert proibido not in texto, f"valor de identidade {proibido!r} no texto"


@pytest.mark.parametrize("sobrescritas, campos_esperados", CASOS_RECUSA_PRE_HITL)
def test_k4_a10_2_identidade_invalida_na_diag_recusa_antes_do_prompt_so_com_o_evento_recusa_pre_hitl(
    monkeypatch, tmp_path, ambiente_fake, caplog, sobrescritas, campos_esperados
):
    """K4/A10-2 (mata m31): µs ou '' na GV$SESSION -> sem prompt, sem KILL, sem e-mail; o JSONL só tem a linha
    RECUSA_PRE_HITL, com as chaves exatas e sem valores de identidade; o reconciliador a ignora."""
    linha = _linha_diag_k4(**sobrescritas)
    oracle_fake = _instalar_oracle(monkeypatch, _OracleFake([linha, linha], kill_permitido=False))
    log = tmp_path / "kill.log"

    with caplog.at_level(logging.WARNING, logger=oracle_dba.logger.name):
        desfecho = conduzir_kill_hitl(
            dict(ARGS_ALVO), solicitar_aprovacao=_prompt_proibido, canal="TESTE", caminho_log=log
        )

    assert desfecho["prompt_exibido"] is False and desfecho["motivo"] == "PARAM_INVALIDO"
    assert desfecho["id_intervencao"] is None
    assert oracle_fake.conexoes_kill == [] and all(conta == "DIAG" for conta, _, _ in oracle_fake.sql_executado)
    assert ambiente_fake == [], "recusa local não envia e-mail"
    tool = json.loads(desfecho["resultado_tool"])
    assert tool["status"] == "recusado" and tool["motivo"] == "PARAM_INVALIDO"
    assert all(c in tool["mensagem"] for c in campos_esperados)

    bruto = log.read_bytes()
    registros = [json.loads(l) for l in bruto.decode("utf-8").splitlines()]
    assert len(registros) == 1, "só a linha RECUSA_PRE_HITL (nenhuma INTENCAO nem RESULTADO)"
    reg = registros[0]
    assert set(reg) == _CHAVES_RECUSA_PRE_HITL
    assert reg["fase"] == "RECUSA_PRE_HITL" and reg["motivo"] == "PARAM_INVALIDO"
    assert reg["campos_invalidos"] == campos_esperados
    assert reg["parametros"] == {"inst_id": 1, "sid": 101, "serial": 202}
    assert re.fullmatch(r"[0-9a-f]{32}", reg["id_intervencao"])
    assert datetime.fromisoformat(reg["timestamp"]).tzinfo is not None
    # o id (hexadecimal) e o timestamp ficam fora da busca de "2001": o resto da linha não tem identidade
    _sem_valores_de_identidade(json.dumps({k: v for k, v in reg.items() if k not in ("id_intervencao", "timestamp")}))
    _sem_valores_de_identidade(json.dumps(tool))
    for proibido in (_USR_K4, _PROG_K4, _MACH_K4):
        assert proibido not in bruto.decode("utf-8")
    assert reg["id_intervencao"] not in desfecho["resultado_tool"]

    avisos = [r.getMessage() for r in caplog.records if "HITL RECUSADO LOCALMENTE" in r.getMessage()]
    assert len(avisos) == 1 and reg["id_intervencao"] in avisos[0] and str(campos_esperados) in avisos[0]
    _sem_valores_de_identidade(avisos[0].replace(reg["id_intervencao"], ""))

    # o reconciliador ignora a linha: nada reconciliado, nada inválido, arquivo byte a byte igual
    futuro = datetime.now(timezone.utc) + timedelta(days=1)
    resumo = oracle_dba.reconciliar_intencoes_orfas(caminho_log=log, agora=lambda: futuro)
    assert resumo["reconciliadas"] == [] and resumo["linhas_invalidas"] == 0
    assert resumo["recentes"] == [] and resumo["timestamp_invalido"] == []
    assert log.read_bytes() == bruto


def test_k4_a10_2_recusa_pre_hitl_nao_e_fase_de_registrar_log_aprovacao_kill(tmp_path):
    """K4/A10-2 (mata m31): a fase do evento fica FORA de FASES_REGISTRO_KILL; a API pública continua
    recusando-a com ValueError e sem criar arquivo."""
    assert "RECUSA_PRE_HITL" not in oracle_dba.FASES_REGISTRO_KILL
    log = tmp_path / "kill.log"
    with pytest.raises(ValueError):
        registrar_log_aprovacao_kill(
            "dba_teste", "APROVADO", "h" * 64, {"inst_id": 1, "sid": 101, "serial": 202},
            caminho_log=log, fase="RECUSA_PRE_HITL", id_intervencao="0123456789abcdef0123456789abcdef",
            resultado_desconhecido=None,
        )
    assert not log.exists()


def test_k4_a10_2_falha_ao_gravar_o_evento_da_logger_error_e_a_recusa_se_mantem(
    monkeypatch, tmp_path, ambiente_fake, caplog
):
    """K4/A10-2 (mata m31): falha de E/S no evento -> logger.error (tipo, errno, registro serializado) e a
    recusa segue: sem prompt, sem KILL, sem arquivo."""
    linha = _linha_diag_k4(logon_time=_LOGON_MICRO_2001)
    oracle_fake = _instalar_oracle(monkeypatch, _OracleFake([linha, linha], kill_permitido=False))
    log = tmp_path / "kill.log"

    def _gravar_falha(caminho_log, registro):
        raise OSError(28, "disco cheio (simulado)")

    monkeypatch.setattr(oracle_dba, "_gravar_linha_jsonl_duravel", _gravar_falha)
    with caplog.at_level(logging.WARNING, logger=oracle_dba.logger.name):
        desfecho = conduzir_kill_hitl(
            dict(ARGS_ALVO), solicitar_aprovacao=_prompt_proibido, canal="TESTE", caminho_log=log
        )

    assert desfecho["prompt_exibido"] is False and desfecho["motivo"] == "PARAM_INVALIDO"
    assert oracle_fake.conexoes_kill == [] and not log.exists()
    erros = [r for r in caplog.records if r.levelno == logging.ERROR]
    assert len(erros) == 1
    texto = erros[0].getMessage()
    assert "FALHA AO GRAVAR RECUSA_PRE_HITL" in texto and "OSError" in texto and "errno=28" in texto
    assert '"campos_invalidos"' in texto and "logon_time" in texto
    for proibido in (_USR_K4, _PROG_K4, _MACH_K4):
        assert proibido not in texto
    assert any("HITL RECUSADO LOCALMENTE" in r.getMessage() for r in caplog.records), "o warning também sai"


# ---- K6 (N2, N3): recusa pré-HITL com chave ausente e com o caminho padrão do log ----

def test_k6_n2_alvo_da_diag_sem_a_chave_program_recusa_antes_do_prompt(monkeypatch, tmp_path, ambiente_fake):
    """K6/N2 (mata N2_PREP_GET_DEFAULT): a pré-consulta devolve o alvo SEM a chave `program` -> a identidade não
    tem os 4 campos e a recusa é antes do prompt, com campos_invalidos == ["identidade_esperada"]. Com
    `fonte.get(c)` a chave ausente viraria None (aceito em program) e o prompt seria exibido. O fake monta a linha
    pelo SELECT de produção, então o alvo sem a coluna vem de monkeypatch de consultar_alvo_sessao_diag."""
    alvo = dict(zip([c.lower() for c in COLUNAS_ALVO], _linha_diag_k4()))
    del alvo["program"]
    monkeypatch.setattr(
        oracle_dba, "consultar_alvo_sessao_diag",
        lambda inst_id, sid, serial: {"elegivel": True, "alvo": dict(alvo)},
    )
    oracle_fake = _instalar_oracle(monkeypatch, _OracleFake([], kill_permitido=False))
    log = tmp_path / "kill.log"

    desfecho = conduzir_kill_hitl(dict(ARGS_ALVO), solicitar_aprovacao=_prompt_proibido, canal="TESTE", caminho_log=log)

    assert desfecho["prompt_exibido"] is False and desfecho["motivo"] == "PARAM_INVALIDO"
    assert oracle_fake.conexoes == [] and ambiente_fake == []
    (reg,) = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines()]
    assert reg["fase"] == "RECUSA_PRE_HITL" and reg["campos_invalidos"] == ["identidade_esperada"]


def test_k6_n3_recusa_pre_hitl_com_caminho_log_none_grava_no_caminho_padrao(
    monkeypatch, ambiente_fake, isolar_log_aprovacao
):
    """K6/N3 (mata N3_PRE_HITL_IGNORA_CAMINHO_EFETIVO): a CLI (src/main.py) e a Web (app.py) chamam sem
    caminho_log. A recusa pré-HITL grava o evento no caminho padrão (aqui isolado em tmp pelo fixture); com
    Path(None) o TypeError seria engolido pelo except e o evento nunca chegaria ao JSONL real."""
    assert oracle_dba._caminho_log_efetivo(None) == isolar_log_aprovacao
    assert not isolar_log_aprovacao.exists()
    linha = _linha_diag_k4(logon_time=_LOGON_MICRO_2001)
    oracle_fake = _instalar_oracle(monkeypatch, _OracleFake([linha, linha], kill_permitido=False))

    desfecho = conduzir_kill_hitl(dict(ARGS_ALVO), solicitar_aprovacao=_prompt_proibido, canal="TESTE")

    assert desfecho["prompt_exibido"] is False and desfecho["motivo"] == "PARAM_INVALIDO"
    assert oracle_fake.conexoes_kill == []
    (reg,) = [json.loads(l) for l in isolar_log_aprovacao.read_text(encoding="utf-8").splitlines()]
    assert set(reg) == _CHAVES_RECUSA_PRE_HITL
    assert reg["fase"] == "RECUSA_PRE_HITL" and reg["campos_invalidos"] == ["logon_time"]


# ---- K6 (N5, N6): retornos de matar_sessao_oracle chamada direto ----

def test_k6_n5_matar_sessao_com_p_status_vazio_devolve_status_desconhecido(monkeypatch, ambiente_fake):
    """K6/N5 (mata N5_SEM_STATUS_PKG_VAZIO_EM_MATAR): direto em matar_sessao_oracle, sem o fallback de
    registrar_decisao_kill que mascarava a falta, p_status "" -> status_banco STATUS_PKG_VAZIO, desconhecido
    True e a mensagem diz o status (nunca "PKG_OPS_KILL: ;")."""
    _instalar_oracle(monkeypatch, _OracleFake([], status_pkg=""))

    res = json.loads(matar_sessao_oracle(
        sid=10, serial=20, inst_id=1, identidade_esperada=dict(IDENTIDADE_VALIDA), ref_aprovacao=REF_VALIDO,
    ))

    assert res["status_banco"] == oracle_dba.STATUS_PKG_VAZIO == "DESCONHECIDO"
    assert res["status"] == res["motivo"] == oracle_dba.STATUS_PKG_VAZIO
    assert res["resultado_desconhecido"] is True
    # Expectativa alterada, declarada (R1 ampliada V6, r1_ampliada/decisao_c1.md §8.5): o texto não nomeia o pacote.
    assert "Status retornado pelo procedimento de encerramento: DESCONHECIDO;" in res["mensagem"]


@pytest.mark.parametrize(
    "sid_val, serial_val, inst_val",
    [(-1, 100, 1), (0, 100, 1), (100, -5, 1), (100, 0, 1), (100, 100, -1), (100, 100, 0),
     ("abc", 100, 1), (100, "xyz", 1), (None, 100, 1)],
)
def test_k6_n6_param_invalido_de_matar_sessao_nao_e_desconhecido(monkeypatch, sid_val, serial_val, inst_val):
    """K6/N6 (mata N6_PARAM_INST_DESCONHECIDO_TRUE): os casos de test_kill_param_invalido_sem_conexao (que não
    é alterado) -> PARAM_INVALIDO com resultado_desconhecido False, literal: nada foi chamado."""
    monkeypatch.setattr(oracledb, "connect", lambda *a, **k: pytest.fail("connect não deve ser chamado"))

    res = json.loads(matar_sessao_oracle(
        sid=sid_val, serial=serial_val, inst_id=inst_val,
        identidade_esperada=dict(IDENTIDADE_VALIDA), ref_aprovacao=REF_VALIDO,
    ))

    assert res["motivo"] == "PARAM_INVALIDO"
    assert res["resultado_desconhecido"] is False


# ---- K4 (A8): matar_sessao_oracle fora da exportação de src.tools ----------------

def test_k4_a8_matar_sessao_oracle_nao_e_exportada_por_src_tools():
    """K4/A8 (mata m23): src.tools não exporta matar_sessao_oracle (nem em __all__, nem como atributo, nem por
    import *); a função continua em src.tools.oracle_dba, que é o caminho do conduzir_kill_hitl."""
    import src.tools as pacote_tools

    assert "matar_sessao_oracle" not in pacote_tools.__all__
    assert not hasattr(pacote_tools, "matar_sessao_oracle")
    espaco = {}
    exec("from src.tools import *", espaco)
    assert "matar_sessao_oracle" not in espaco
    assert callable(oracle_dba.matar_sessao_oracle), "o teste seria vazio se a função tivesse sumido"


# ---- T8: logon_time no SELECT DIAG, no hash e recalculável a partir do JSONL (D3) ----

def test_t8_logon_time_no_select_diag_no_hash_e_no_jsonl(monkeypatch, tmp_path, ambiente_fake):
    """T8: o SELECT DIAG lê logon_time; +1 s muda o hash; o hash é recalculável da linha INTENCAO;
    todo campo enviado ao PKG está no hash."""
    # Invariante (L23): todo campo da identidade esperada está nos campos hasheados
    esperados = set(oracle_dba.CAMPOS_IDENTIDADE_ESPERADA)
    assert esperados == {"username", "program", "machine", "logon_time"}
    assert esperados <= set(oracle_dba.CAMPOS_IDENTIDADE_ALVO)

    # O SQL DIAG (a description do fake é fixa e esconde a remoção da coluna: confere-se o texto do SELECT)
    oracle_fake = _OracleFake([_linha_alvo(), _linha_alvo()], status_pkg="ENCERRADA")
    desfecho, registros = _fluxo_aprovado(monkeypatch, tmp_path, oracle_fake)
    sqls_diag = [sql for conta, sql, _ in oracle_fake.sql_executado if conta == "DIAG" and "gv$session" in sql.lower()]
    assert len(sqls_diag) == 2
    for sql in sqls_diag:
        assert re.search(r"\blogon_time\b", sql, re.IGNORECASE), "o SELECT DIAG deve ler logon_time"

    # +1 s no logon_time muda o hash
    base = dict(zip([c.lower() for c in COLUNAS_ALVO], _linha_alvo()))
    mais_1s = dict(base, logon_time=base["logon_time"] + timedelta(seconds=1))
    assert calcular_hash_identidade(base) != calcular_hash_identidade(mais_1s)

    # Auditoria offline: o hash recalculado do JSON da INTENCAO é o hash_payload gravado
    intencao = registros[0]
    assert intencao["fase"] == "INTENCAO"
    assert intencao["alvo"]["logon_time"] == "2026-11-23 10:00:00"
    assert calcular_hash_identidade(intencao["alvo"]) == intencao["hash_payload"]
    assert calcular_hash_identidade(base) == intencao["hash_payload"]


# ---- T9: exceção depois do execute = resultado desconhecido, sem retentativa (D8) ----

def test_t9_excecao_no_getvalue_apos_execute_resultado_desconhecido(monkeypatch, tmp_path, ambiente_fake):
    """T9: o getvalue do p_status levanta RuntimeError depois do execute -> resultado_desconhecido True,
    executado False, exatamente 1 execute na conta KILL (sem retentativa) e RESULTADO gravada."""
    oracle_fake = _OracleFake(
        [_linha_alvo(), _linha_alvo()], status_pkg="ENCERRADA", erro_getvalue_status=RuntimeError("falha simulada")
    )
    desfecho, registros = _fluxo_aprovado(monkeypatch, tmp_path, oracle_fake)

    assert len(_binds_kill(oracle_fake)) == 1, "sem retentativa: 1 execute só"
    assert desfecho["resultado_desconhecido"] is True
    assert desfecho["executado"] is False
    tool = json.loads(desfecho["resultado_tool"])
    assert tool["resultado_desconhecido"] is True
    assert oracle_dba.MENSAGEM_RESULTADO_DESCONHECIDO in tool["mensagem"]
    assert len(ambiente_fake) == 1
    assert "NÃO executada" not in ambiente_fake[0]["assunto"], "e-mail não pode afirmar 'NÃO executada'"
    assert oracle_dba.MENSAGEM_RESULTADO_DESCONHECIDO in ambiente_fake[0]["assunto"]
    assert [r["fase"] for r in registros] == ["INTENCAO", "RESULTADO"]


# ---- T10: o LLM não fornece identidade nem ref (D4) --------------------------

def test_t10_argumentos_extras_do_llm_sao_ignorados(monkeypatch, tmp_path, ambiente_fake):
    """T10: ref_aprovacao, logon_time, username, program e machine vindos do LLM são ignorados: os binds vêm
    da reconsulta DIAG e do id_intervencao gerado internamente."""
    oracle_fake = _OracleFake([_linha_alvo(), _linha_alvo()], status_pkg="ENCERRADA")
    argumentos = dict(
        ARGS_ALVO, ref_aprovacao="f" * 32, logon_time="1999-01-01 00:00:00",
        username="EVIL_USER", program="evil.exe", machine="evil-host",
    )
    desfecho, registros = _fluxo_aprovado(monkeypatch, tmp_path, oracle_fake, argumentos)

    assert desfecho["executado"] is True
    (sql, binds), = _binds_kill(oracle_fake)
    assert binds["p_username_esperado"] == "APP_USER"
    assert binds["p_program_esperado"] == "app.exe"
    assert binds["p_machine_esperado"] == "srv-app01"
    assert binds["p_logon_time_esperado"].getvalue() == LOGON_TIME_PADRAO
    assert binds["p_ref_aprovacao"] == desfecho["id_intervencao"] != "f" * 32
    assert binds["p_ref_aprovacao"] == registros[0]["id_intervencao"]


# ---- K2: desfecho fora da lista fechada e texto sem erro do Oracle (correcao/decisao_c1.md, pontos 1 a 4) ----

def _texto_do_desfecho_sem_execucao(desfecho):
    """Textos de um desfecho que não podem afirmar execução nem 'NÃO executada' (resultado desconhecido)."""
    tool = json.loads(desfecho["resultado_tool"])
    return tool, tool.get("mensagem", "")


@pytest.mark.parametrize(
    "status_pkg",
    ["ERRO_ORACLE", "", None, "XYZ", "encerrada"],
    ids=["erro_oracle", "vazio", "nulo", "codigo_novo", "minusculo"],
)
def test_k2_status_fora_da_lista_fechada_e_resultado_desconhecido(monkeypatch, tmp_path, ambiente_fake, status_pkg):
    """K2 (A1; mata m17 e m18): p_status fora das duas listas (ERRO_ORACLE, vazio, nulo, código novo, caixa
    diferente) -> resultado_desconhecido True, executado False, 1 execute na conta KILL; tool e e-mail dizem
    'resultado desconhecido' e nunca 'executado para' nem 'NÃO executada'."""
    # SQL v2, parte A (§4d; ajuste declarado): o código novo "XYZ" está fora do contrato do PKG de propósito.
    oracle_fake = _OracleFake([_linha_alvo(), _linha_alvo()], status_pkg=status_pkg,
                              status_fora_do_contrato=(status_pkg == "XYZ"))
    desfecho, registros = _fluxo_aprovado(monkeypatch, tmp_path, oracle_fake)

    assert len(_binds_kill(oracle_fake)) == 1, "sem retentativa: 1 execute só"
    assert desfecho["resultado_desconhecido"] is True
    assert desfecho["executado"] is False
    assert desfecho["resultado_banco"] == (status_pkg or oracle_dba.STATUS_PKG_VAZIO)
    tool, mensagem = _texto_do_desfecho_sem_execucao(desfecho)
    assert tool["resultado_desconhecido"] is True and tool["executado"] is False
    assert oracle_dba.MENSAGEM_RESULTADO_DESCONHECIDO in mensagem
    assert "executado para" not in mensagem
    assert "NÃO executad" not in mensagem
    assert len(ambiente_fake) == 1
    assunto = ambiente_fake[0]["assunto"]
    assert oracle_dba.MENSAGEM_RESULTADO_DESCONHECIDO in assunto
    assert "NÃO executada" not in assunto and "Aprovada" not in assunto
    assert [r["fase"] for r in registros] == ["INTENCAO", "RESULTADO"]


# As recusas do PKG que provam que nada foi encerrado (lista escrita aqui de propósito, sem ler a constante).
# SQL v2, parte A (sqlv2/decisao_c1.md §4a; expectativa alterada, declarada): + ERRO_PRE_KILL e ALVO_AUSENTE_NO_KILL.
RECUSAS_ESPERADAS_PKG = [
    "PARAM_INVALIDO", "PROPRIA_SESSAO", "ALVO_NAO_ENCONTRADO", "ALVO_DIVERGENTE", "NAO_USUARIO", "USUARIO_PROTEGIDO",
    "ERRO_PRE_KILL", "ALVO_AUSENTE_NO_KILL",
]
# p_status que o PKG v2 devolve e que o Python declara resultado desconhecido (sqlv2/decisao_c1.md §3)
DESCONHECIDOS_DECLARADOS_PKG = {"ERRO_ORACLE"}


@pytest.mark.parametrize("status_pkg", RECUSAS_ESPERADAS_PKG)
def test_k2_recusas_do_pkg_nao_sao_desconhecidas_nem_executadas(monkeypatch, tmp_path, ambiente_fake, status_pkg):
    """K2 (A1): cada recusa do PKG -> resultado_desconhecido False, executado False, mensagem própria (nunca
    'executado para'), e-mail 'NÃO executada' e não 'resultado desconhecido'."""
    oracle_fake = _OracleFake([_linha_alvo(), _linha_alvo()], status_pkg=status_pkg)
    desfecho, registros = _fluxo_aprovado(monkeypatch, tmp_path, oracle_fake)

    assert len(_binds_kill(oracle_fake)) == 1
    assert desfecho["resultado_banco"] == status_pkg
    assert desfecho["resultado_desconhecido"] is False
    assert desfecho["executado"] is False
    tool, mensagem = _texto_do_desfecho_sem_execucao(desfecho)
    assert tool["resultado_desconhecido"] is False
    if status_pkg == "ALVO_DIVERGENTE":
        assert mensagem == oracle_dba.MENSAGEM_ALVO_DIVERGENTE
    elif status_pkg == "ERRO_PRE_KILL":
        assert mensagem == oracle_dba.MENSAGEM_ERRO_PRE_KILL  # SQL v2, parte A (§4e; mata M11)
    else:
        assert mensagem == oracle_dba.MENSAGEM_RECUSA_PKG.format(status=status_pkg)
    assert "executado para" not in mensagem
    assert len(ambiente_fake) == 1
    assunto = ambiente_fake[0]["assunto"]
    assert "NÃO executada" in assunto and status_pkg in assunto
    assert oracle_dba.MENSAGEM_RESULTADO_DESCONHECIDO not in assunto and "Aprovada" not in assunto
    assert [r["fase"] for r in registros] == ["INTENCAO", "RESULTADO"]


def test_k2_executado_so_para_encerrada_e_marcada_para_kill(monkeypatch, tmp_path, ambiente_fake):
    """K2 (A1): o ramo 'executado para' continua valendo para MARCADA_PARA_KILL, com desconhecido False."""
    oracle_fake = _OracleFake([_linha_alvo(), _linha_alvo()], status_pkg="MARCADA_PARA_KILL")
    desfecho, _ = _fluxo_aprovado(monkeypatch, tmp_path, oracle_fake)

    assert desfecho["executado"] is True and desfecho["resultado_desconhecido"] is False
    _, mensagem = _texto_do_desfecho_sem_execucao(desfecho)
    assert "executado para" in mensagem and "MARCADA_PARA_KILL" in mensagem
    assert "Aprovada" in ambiente_fake[0]["assunto"]


def test_k2_invariantes_das_listas_de_status_do_pkg():
    """K2 (L23; mata m17): listas disjuntas; códigos de erro fora das duas; e os literais v_status do SQL do PKG
    são exatamente RECUSAS U EXECUTADO U {ERRO_ORACLE} (status novo no SQL obriga a classificá-lo)."""
    recusas = set(oracle_dba.RECUSAS_PKG_SEM_KILL)
    executado = set(oracle_dba.RESULTADOS_KILL_EXECUTADO)
    assert recusas == set(RECUSAS_ESPERADAS_PKG)
    assert recusas.isdisjoint(executado)
    for valor in ("ERRO_ORACLE", "", "DESCONHECIDO", "ERRO_INTERNO"):
        assert valor not in recusas, f"{valor!r} não pode estar em RECUSAS_PKG_SEM_KILL"
        assert valor not in executado, f"{valor!r} não pode estar em RESULTADOS_KILL_EXECUTADO"
    # SQL v2, parte A (§4a): os dois arquivos (o rascunho e a parte 2, que roda no MODELO) e a constante declarada.
    assert DESCONHECIDOS_DECLARADOS_PKG.isdisjoint(recusas | executado)
    for nome in ("ops_kill.sql", "ops_kill_v2_migracao_parte2.sql"):
        sql = (ROOT_DIR_TESTE / "docs" / "entregas" / "1.11" / "item6" / nome).read_text(
            encoding="utf-8", errors="replace"
        )
        literais = set(re.findall(r"v_status\s*:=\s*'([A-Z_]+)'", sql))
        assert literais, f"nenhum v_status := '...' encontrado em {nome}"
        assert literais == recusas | executado | DESCONHECIDOS_DECLARADOS_PKG, nome


class _ErroOracleStrQuebrado(oracledb.DatabaseError):
    """oracledb.Error cujo __str__ levanta (A3)."""

    def __str__(self):
        raise RuntimeError("SENTINELA_STR_QUEBRADO")


class _ErroGenericoStrQuebrado(Exception):
    """Exceção comum cujo __str__ levanta (A3)."""

    def __str__(self):
        raise RuntimeError("SENTINELA_STR_QUEBRADO")


@pytest.mark.parametrize(
    "falha, classe, desconhecido, motivo",
    [
        ("erro_kill", _ErroOracleStrQuebrado, True, "ERRO_ORACLE"),
        ("erro_getvalue_status", _ErroGenericoStrQuebrado, True, "_ErroGenericoStrQuebrado"),
        ("erro_connect_kill", _ErroOracleStrQuebrado, False, "ERRO_ORACLE"),
        ("erro_connect_kill", _ErroGenericoStrQuebrado, False, "_ErroGenericoStrQuebrado"),
    ],
    ids=["oracle_depois_do_execute", "generico_depois_do_execute", "oracle_antes_do_execute", "generico_antes_do_execute"],
)
def test_k2_str_do_erro_que_levanta_nao_escapa_de_matar_sessao(
    monkeypatch, ambiente_fake, falha, classe, desconhecido, motivo
):
    """K2 (A3; mata m21): o __str__ do erro levanta; nenhuma exceção sai de matar_sessao_oracle. Depois do execute:
    resultado_desconhecido True. Antes: False, e a mensagem é o nome do tipo (o texto do erro não é usado)."""
    oracle_fake = _OracleFake([], status_pkg="ENCERRADA", **{falha: classe("x")})
    _instalar_oracle(monkeypatch, oracle_fake)

    bruto = matar_sessao_oracle(
        sid=101, serial=202, inst_id=1, identidade_esperada=dict(IDENTIDADE_VALIDA), ref_aprovacao=REF_VALIDO
    )
    res = json.loads(bruto)
    assert res["status"] == "erro"
    assert res["motivo"] == motivo
    assert res["resultado_desconhecido"] is desconhecido
    assert "SENTINELA_STR_QUEBRADO" not in bruto
    if desconhecido:
        assert oracle_dba.MENSAGEM_RESULTADO_DESCONHECIDO in res["mensagem"]
        assert len(_binds_kill(oracle_fake)) == 1
    else:
        assert res["mensagem"] == classe.__name__
        assert _binds_kill(oracle_fake) == []


@pytest.mark.parametrize(
    "retorno",
    ["texto livre SENTINELA_ECO_DO_RETORNO", "[]", '"SENTINELA_ECO_DO_RETORNO"', None, "42"],
    ids=["nao_json", "lista_vazia", "json_string", "none", "json_numero"],
)
def test_k2_retorno_ilegivel_do_fluxo_de_kill_e_resultado_desconhecido(
    monkeypatch, tmp_path, ambiente_fake, retorno
):
    """K2 (A3; mata m20): matar_sessao_oracle devolve algo que não é um JSON dict -> resultado_desconhecido True,
    executado False, mensagem 'resultado desconhecido' e nenhum eco do texto recebido (tool, e-mail, JSONL)."""
    monkeypatch.setattr(oracle_dba, "matar_sessao_oracle", lambda *a, **k: retorno)
    oracle_fake = _OracleFake([_linha_alvo(), _linha_alvo()], kill_permitido=False)
    desfecho, registros = _fluxo_aprovado(monkeypatch, tmp_path, oracle_fake)

    assert desfecho["resultado_desconhecido"] is True
    assert desfecho["executado"] is False
    assert desfecho["resultado_banco"] == oracle_dba.STATUS_PKG_VAZIO
    tool, mensagem = _texto_do_desfecho_sem_execucao(desfecho)
    assert tool["resultado_desconhecido"] is True and tool["executado"] is False
    assert oracle_dba.MENSAGEM_RESULTADO_DESCONHECIDO in mensagem
    assert "NÃO executad" not in mensagem
    assert len(ambiente_fake) == 1
    assert oracle_dba.MENSAGEM_RESULTADO_DESCONHECIDO in ambiente_fake[0]["assunto"]
    assert "NÃO executada" not in ambiente_fake[0]["assunto"]
    tudo = desfecho["resultado_tool"] + json.dumps(ambiente_fake) + json.dumps(registros)
    assert "SENTINELA_ECO_DO_RETORNO" not in tudo
    assert [r["fase"] for r in registros] == ["INTENCAO", "RESULTADO"]


@pytest.mark.parametrize(
    "chave",
    [{}, {"resultado_desconhecido": 0}, {"resultado_desconhecido": None}, {"resultado_desconhecido": "false"}],
    ids=["chave_ausente", "zero", "none", "texto_false"],
)
def test_k2_so_o_false_literal_tira_o_desconhecido(monkeypatch, tmp_path, ambiente_fake, chave):
    """K2 (A3; mata m20): JSON dict sem a chave, ou com 0, None ou 'false', continua desconhecido e executado
    False, mesmo com status_banco ENCERRADA; só o bool False explícito libera (controle positivo ao fim)."""
    monkeypatch.setattr(
        oracle_dba, "matar_sessao_oracle",
        lambda *a, **k: json.dumps(dict({"status": "ENCERRADA", "status_banco": "ENCERRADA"}, **chave)),
    )
    oracle_fake = _OracleFake([_linha_alvo(), _linha_alvo()], kill_permitido=False)
    desfecho, _ = _fluxo_aprovado(monkeypatch, tmp_path, oracle_fake)

    assert desfecho["resultado_desconhecido"] is True
    assert desfecho["executado"] is False
    tool, _ = _texto_do_desfecho_sem_execucao(desfecho)
    assert tool["resultado_desconhecido"] is True and tool["executado"] is False
    assert oracle_dba.MENSAGEM_RESULTADO_DESCONHECIDO in ambiente_fake[0]["assunto"]


def test_k2_false_literal_explicito_libera_o_executado(monkeypatch, tmp_path, ambiente_fake):
    """K2: controle positivo do teste anterior: com resultado_desconhecido False explícito e ENCERRADA, executado."""
    monkeypatch.setattr(
        oracle_dba, "matar_sessao_oracle",
        lambda *a, **k: json.dumps({"status": "ENCERRADA", "status_banco": "ENCERRADA", "resultado_desconhecido": False}),
    )
    oracle_fake = _OracleFake([_linha_alvo(), _linha_alvo()], kill_permitido=False)
    desfecho, _ = _fluxo_aprovado(monkeypatch, tmp_path, oracle_fake)

    assert desfecho["resultado_desconhecido"] is False and desfecho["executado"] is True
    assert "Aprovada" in ambiente_fake[0]["assunto"]


def _chaves_dos_json_dumps(funcao):
    """Para cada json.dumps(...) do código da função: (linha relativa, chaves literais do dict do 1º argumento)."""
    arvore = ast.parse(inspect.getsource(funcao))
    saida = []
    for no in ast.walk(arvore):
        if (
            isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute) and no.func.attr == "dumps"
            and isinstance(no.func.value, ast.Name) and no.func.value.id == "json"
        ):
            assert no.args and isinstance(no.args[0], ast.Dict), f"json.dumps sem dict literal na linha {no.lineno}"
            chaves = {k.value for k in no.args[0].keys if isinstance(k, ast.Constant)}
            saida.append((no.lineno, chaves))
    return saida


@pytest.mark.parametrize(
    "funcao, minimo",
    [(matar_sessao_oracle, 7), (oracle_dba.executar_kill_verificado, 4)],
    ids=["matar_sessao_oracle", "executar_kill_verificado"],
)
def test_k2_todo_json_dumps_traz_resultado_desconhecido(funcao, minimo):
    """K2 (decisao_c1.md, pontos 2a e 2c): todo json.dumps({...}) de matar_sessao_oracle e de
    executar_kill_verificado traz a chave resultado_desconhecido (o consumidor só aceita o bool False literal)."""
    chamadas = _chaves_dos_json_dumps(funcao)
    assert len(chamadas) >= minimo, f"{funcao.__name__}: esperava ao menos {minimo} json.dumps, achou {len(chamadas)}"
    faltando = [linha for linha, chaves in chamadas if "resultado_desconhecido" not in chaves]
    assert faltando == [], f"{funcao.__name__}: json.dumps sem resultado_desconhecido (linhas relativas {faltando})"


def test_k2_montar_notificacao_kill_resultado_desconhecido_keyword_only_sem_default():
    """K2 (ponto 2e): resultado_desconhecido é KEYWORD_ONLY e sem default (o chamador sempre o informa)."""
    parametro = inspect.signature(oracle_dba.montar_notificacao_kill).parameters["resultado_desconhecido"]
    assert parametro.kind is inspect.Parameter.KEYWORD_ONLY
    assert parametro.default is inspect.Parameter.empty
    with pytest.raises(TypeError):
        oracle_dba.montar_notificacao_kill("dba", 1, 2, 3, "ENCERRADA", "h" * 64, "TESTE")


def test_k2_email_desconhecido_sem_erro_do_oracle_direto():
    """K2 (A9; mata m24): o corpo do e-mail desconhecido diz 'desfecho no banco não confirmado' e não 'erro do Oracle'."""
    assunto, corpo = oracle_dba.montar_notificacao_kill(
        "dba", 1, 101, 202, "XYZ", "h" * 64, "TESTE", resultado_desconhecido=True
    )
    assert oracle_dba.MENSAGEM_RESULTADO_DESCONHECIDO in assunto
    assert oracle_dba.MENSAGEM_DESFECHO_NAO_CONFIRMADO in corpo
    assert "erro do Oracle" not in corpo


@pytest.mark.parametrize(
    "fake",
    [
        dict(status_pkg="ENCERRADA", erro_getvalue_status=RuntimeError("falha simulada")),
        dict(status_pkg=""),
        dict(erro_kill=oracledb.DatabaseError("ORA-00600: erro interno")),
    ],
    ids=["d8_getvalue_levanta", "status_vazio", "erro_oracle_no_execute"],
)
def test_k2_email_do_desconhecido_no_fluxo_sem_erro_do_oracle(monkeypatch, tmp_path, ambiente_fake, fake):
    """K2 (A9; mata m24): no fluxo completo (D8, p_status vazio, erro do execute) o e-mail do desconhecido traz
    MENSAGEM_DESFECHO_NAO_CONFIRMADO e nunca 'erro do Oracle'."""
    oracle_fake = _OracleFake([_linha_alvo(), _linha_alvo()], **fake)
    desfecho, _ = _fluxo_aprovado(monkeypatch, tmp_path, oracle_fake)

    assert desfecho["resultado_desconhecido"] is True
    assert len(ambiente_fake) == 1
    corpo = ambiente_fake[0]["corpo"]
    assert oracle_dba.MENSAGEM_DESFECHO_NAO_CONFIRMADO in corpo
    assert "erro do Oracle" not in corpo


NOMES_SANDBOX_KILL_V2 = (
    "test_sandbox_kill_sessao_valida_encerrada",
    "test_sandbox_kill_alvo_nao_encontrado",
    "test_sandbox_kill_param_invalido",
    "test_sandbox_kill_propria_sessao_ou_usuario_protegido",
)


def _funcoes_sandbox_kill_v2():
    """Nós AST dos 4 test_sandbox_kill_* deste arquivo (lidos do código-fonte, sem executar nada)."""
    arvore = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    por_nome = {n.name: n for n in arvore.body if isinstance(n, ast.FunctionDef)}
    return [por_nome[nome] for nome in NOMES_SANDBOX_KILL_V2]


def _eh_chamada_connect(no) -> bool:
    return (
        isinstance(no, ast.Call)
        and isinstance(no.func, ast.Attribute)
        and no.func.attr == "connect"
        and isinstance(no.func.value, ast.Name)
        and no.func.value.id == "oracledb"
    )


def _corpo_sem_docstring(funcao):
    corpo = list(funcao.body)
    if corpo and isinstance(corpo[0], ast.Expr) and isinstance(getattr(corpo[0], "value", None), ast.Constant) \
            and isinstance(corpo[0].value.value, str):
        corpo = corpo[1:]
    return corpo


@pytest.mark.parametrize("nome", NOMES_SANDBOX_KILL_V2)
def test_k5_sandbox_kill_gate_v2_primeiro_comando_e_antes_de_qualquer_connect(nome):
    """K5 (A6; mata m28): o 1º comando do corpo (depois da docstring) é _exigir_pkg_kill_v2(), antes de qualquer
    oracledb.connect."""
    funcao = next(f for f in _funcoes_sandbox_kill_v2() if f.name == nome)
    corpo = _corpo_sem_docstring(funcao)
    primeiro = corpo[0]
    assert (
        isinstance(primeiro, ast.Expr)
        and isinstance(primeiro.value, ast.Call)
        and isinstance(primeiro.value.func, ast.Name)
        and primeiro.value.func.id == "_exigir_pkg_kill_v2"
        and not primeiro.value.args
        and not primeiro.value.keywords
    ), f"{nome}: o 1º comando não é _exigir_pkg_kill_v2()"
    linhas_connect = [n.lineno for n in ast.walk(funcao) if _eh_chamada_connect(n)]
    assert all(primeiro.lineno < linha for linha in linhas_connect), f"{nome}: connect antes do gate"


@pytest.mark.parametrize("nome", NOMES_SANDBOX_KILL_V2)
def test_k5_sandbox_kill_chamadas_trazem_identidade_e_ref(nome):
    """K5 (A6; mata m28): toda chamada a matar_sessao_oracle traz identidade_esperada= e ref_aprovacao=."""
    funcao = next(f for f in _funcoes_sandbox_kill_v2() if f.name == nome)
    chamadas = [
        n for n in ast.walk(funcao)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "matar_sessao_oracle"
    ]
    assert chamadas, f"{nome}: nenhuma chamada a matar_sessao_oracle"
    for chamada in chamadas:
        palavras = {k.arg for k in chamada.keywords}
        assert {"identidade_esperada", "ref_aprovacao"} <= palavras, f"{nome}: faltam keywords na linha {chamada.lineno}"


@pytest.mark.parametrize("nome", NOMES_SANDBOX_KILL_V2)
def test_k5_sandbox_kill_connect_e_close_em_try_finally(nome):
    """K5 (A6; mata m28): cada oracledb.connect é atribuído a uma variável, e o comando seguinte é um try cujo
    finally chama .close() nessa variável."""
    funcao = next(f for f in _funcoes_sandbox_kill_v2() if f.name == nome)
    conexoes = 0
    for pai in ast.walk(funcao):
        for campo in ("body", "orelse", "finalbody", "handlers"):
            comandos = getattr(pai, campo, None)
            if not isinstance(comandos, list):
                continue
            for i, comando in enumerate(comandos):
                if not (isinstance(comando, ast.Assign) and _eh_chamada_connect(comando.value)):
                    continue
                conexoes += 1
                variavel = comando.targets[0].id
                seguinte = comandos[i + 1] if i + 1 < len(comandos) else None
                assert isinstance(seguinte, ast.Try) and seguinte.finalbody, \
                    f"{nome}: {variavel} não é seguido de try/finally"
                fecha = any(
                    isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "close"
                    and isinstance(n.func.value, ast.Name) and n.func.value.id == variavel
                    for stmt in seguinte.finalbody for n in ast.walk(stmt)
                )
                assert fecha, f"{nome}: o finally não fecha {variavel}"
    total_connect = sum(1 for n in ast.walk(funcao) if _eh_chamada_connect(n))
    assert conexoes == total_connect, f"{nome}: connect fora do padrão 'var = connect(); try/finally'"


# ---- K6 (N4, N8): gate e argumentos dos sandbox (sem conexão; ORACLE_SANDBOX não é tocada) ----

@pytest.mark.parametrize("nome", NOMES_SANDBOX_KILL_V2)
def test_k6_n8_sandbox_kill_identidade_e_ref_nao_sao_literais(nome):
    """K6/N8 (mata N8_SANDBOX_PASSA_NONE): em toda chamada a matar_sessao_oracle dos 4 sandbox, os valores de
    identidade_esperada= e ref_aprovacao= não são literais (None, "" ou constante). O teste do K5 só olha os
    nomes das keywords."""
    funcao = next(f for f in _funcoes_sandbox_kill_v2() if f.name == nome)
    chamadas = [
        n for n in ast.walk(funcao)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "matar_sessao_oracle"
    ]
    assert chamadas, f"{nome}: nenhuma chamada a matar_sessao_oracle"
    for chamada in chamadas:
        valores = {k.arg: k.value for k in chamada.keywords}
        for chave in ("identidade_esperada", "ref_aprovacao"):
            assert not isinstance(valores[chave], ast.Constant), f"{nome}:{chamada.lineno}: {chave} literal"


@pytest.mark.parametrize("valor", [None, "1", "", " 2", "v2"], ids=["ausente", "um", "vazio", "espaco", "v2"])
def test_k6_n4_gate_pkg_v2_pula_sem_versao_2(monkeypatch, valor):
    """K6/N4 (mata N4_GATE_SANDBOX_DESLIGADO): sem OPS_KILL_PKG_VERSAO == "2" exato, o gate dos sandbox pula.
    Só OPS_KILL_PKG_VERSAO é alterada; ORACLE_SANDBOX não é tocada."""
    if valor is None:
        monkeypatch.delenv("OPS_KILL_PKG_VERSAO", raising=False)
    else:
        monkeypatch.setenv("OPS_KILL_PKG_VERSAO", valor)
    with pytest.raises(pytest.skip.Exception, match="OPS_KILL_PKG_VERSAO=2"):
        _exigir_pkg_kill_v2()


def test_k6_n4_gate_pkg_v2_segue_com_versao_2(monkeypatch):
    """K6/N4: com OPS_KILL_PKG_VERSAO == "2" o gate não pula (devolve None)."""
    monkeypatch.setenv("OPS_KILL_PKG_VERSAO", "2")
    assert _exigir_pkg_kill_v2() is None


# ---- 1.11-sandbox-transicao (decisao_c1.md §2 a §5; decisao_c1b.md §2): prova da versão e alvo à prova de versão ----

# Alvo que nenhuma versão do PKG encerra (C1 §2): não existe sessão com esse sid.
SID_INEXISTENTE = 999999
INST_ID_TESTE = 1
SERIAL_TESTE = 1

# Formais de KILL_SESSION em ALL_ARGUMENTS: (position, argument_name, in_out).
# v1: bloco do Python v1 (C1 F6, commit ede7525); v2: docs/entregas/1.11/item6/ops_kill_v2_migracao_parte2.sql.
FORMAIS_PKG_KILL_V1 = (
    (1, "P_INST_ID", "IN"), (2, "P_SID", "IN"), (3, "P_SERIAL", "IN"), (4, "P_STATUS", "OUT"),
)
FORMAIS_PKG_KILL_V2 = (
    (1, "P_INST_ID", "IN"), (2, "P_SID", "IN"), (3, "P_SERIAL", "IN"),
    (4, "P_USERNAME_ESPERADO", "IN"), (5, "P_PROGRAM_ESPERADO", "IN"), (6, "P_MACHINE_ESPERADO", "IN"),
    (7, "P_LOGON_TIME_ESPERADO", "IN"), (8, "P_REF_APROVACAO", "IN"), (9, "P_STATUS", "OUT"),
)
SQL_ARGUMENTOS_PKG_KILL = (
    "SELECT position, argument_name, in_out, overload, defaulted FROM all_arguments "
    "WHERE owner = 'OPS_OWNER' AND package_name = 'PKG_OPS_KILL' "
    "AND object_name = 'KILL_SESSION' AND data_level = 0 "
    "ORDER BY overload NULLS FIRST, position"
)

# T2 (C1 §3, F6): o bloco do Python v1, literal, com as 4 associações nomeadas.
BLOCO_V1_LITERAL = (
    "BEGIN OPS_OWNER.PKG_OPS_KILL.KILL_SESSION("
    "p_inst_id => :p_inst_id, p_sid => :p_sid, p_serial => :p_serial, p_status => :p_status); END;"
)
# T6a, T6b e T6c (C1b §2): chamada direta com os 9 formais da chamada de produção.
BLOCO_V2_DIRETO = (
    "BEGIN OPS_OWNER.PKG_OPS_KILL.KILL_SESSION("
    "p_inst_id => :p_inst_id, p_sid => :p_sid, p_serial => :p_serial, "
    "p_username_esperado => :p_username_esperado, p_program_esperado => :p_program_esperado, "
    "p_machine_esperado => :p_machine_esperado, p_logon_time_esperado => :p_logon_time_esperado, "
    "p_ref_aprovacao => :p_ref_aprovacao, p_status => :p_status); END;"
)
# Identidade sintética dos T6 (L57: nenhum valor do ambiente real).
IDENTIDADE_T6 = {
    "username": "T6_USUARIO",
    "program": "t6_programa",
    "machine": "t6-maquina",
    "logon_time": datetime(2026, 11, 27, 10, 0, 0),
}


def _versao_pkg_kill_instalada(conn) -> int:
    """C1 §4 G2: 1 ou 2 só com a lista exata de formais em ALL_ARGUMENTS, sem sobrecarga e sem DEFAULT, lida pela
    conexão recebida. Qualquer outro resultado é falha, nunca skip."""
    cur = conn.cursor()
    try:
        cur.execute(SQL_ARGUMENTOS_PKG_KILL)
        linhas = [tuple(linha) for linha in cur.fetchall()]
    finally:
        cur.close()
    if linhas and all(linha[3] is None and linha[4] == "N" for linha in linhas):
        formais = tuple((int(linha[0]), linha[1], linha[2]) for linha in linhas)
        if formais == FORMAIS_PKG_KILL_V1:
            return 1
        if formais == FORMAIS_PKG_KILL_V2:
            return 2
    pytest.fail("PKG_OPS_KILL não reconhecido em ALL_ARGUMENTS")


def _exigir_versao_pkg_kill(conn, versao: int) -> None:
    """C1 §4 G2 (decisão 5 da implantacao.md): a outra versão conhecida pula; a desconhecida falha."""
    instalada = _versao_pkg_kill_instalada(conn)
    if instalada != versao:
        pytest.skip(f"PKG_OPS_KILL instalado é v{instalada}; este teste exige v{versao}")


def _exigir_lengthb(conn, valor, esperado: int) -> None:
    """C1b §2: mede no banco, pela mesma conexão e pelo mesmo bind, os bytes que o PKG recebe. Diferente: falha."""
    cur = conn.cursor()
    try:
        cur.execute("SELECT LENGTHB(:v) FROM DUAL", v=valor)
        medido = cur.fetchone()[0]
    finally:
        cur.close()
    if medido != esperado:
        pytest.fail(f"PREMISSA_CHARSET_MODELO: LENGTHB medido={medido}, esperado={esperado}")


def _com_logon_divergente(identidade):
    """Identidade com o logon_time 1 segundo antes do observado (T1 e T3)."""
    return {**identidade, "logon_time": identidade["logon_time"] - timedelta(seconds=1)}


def _sessao_viva(conn, inst_id, sid, serial) -> bool:
    """A sessão da conexão recebida responde e continua na GV$SESSION com o mesmo trio."""
    cur = conn.cursor()
    try:
        cur.execute("SELECT 1 FROM DUAL")
        responde = cur.fetchone()[0] == 1
        cur.execute(
            "SELECT COUNT(*) FROM GV$SESSION WHERE inst_id = :inst AND sid = :sid AND serial# = :serial",
            inst=inst_id, sid=sid, serial=serial,
        )
        return responde and int(cur.fetchone()[0]) == 1
    except oracledb.Error:
        return False
    finally:
        cur.close()


def _auditoria_por_ref(ref):
    """C1 §5 (P1 aceito): conta MUT só com SELECT em OPS_KILL_AUDIT, filtrando pela ref.
    Linhas: (status_codigo, campos_divergentes, alvo_username, alvo_program, alvo_machine, alvo_logon_time)."""
    conn_mut = oracledb.connect(
        user=os.getenv("ORACLE_USER_MUT"), password=os.getenv("ORACLE_PASSWORD_MUT"), dsn=os.getenv("ORACLE_DSN")
    )
    try:
        cur = conn_mut.cursor()
        try:
            cur.execute(
                "SELECT status_codigo, campos_divergentes, alvo_username, alvo_program, alvo_machine, alvo_logon_time "
                "FROM OPS_OWNER.OPS_KILL_AUDIT WHERE ref_aprovacao = :ref",
                ref=ref,
            )
            return [tuple(linha) for linha in cur.fetchall()]
        finally:
            cur.close()
    finally:
        conn_mut.close()


def _contar_auditoria_alvo(inst_id, sid, serial) -> int:
    """C1 §5 (P1 aceito): conta MUT só com SELECT em OPS_KILL_AUDIT, filtrando pelo trio do alvo."""
    conn_mut = oracledb.connect(
        user=os.getenv("ORACLE_USER_MUT"), password=os.getenv("ORACLE_PASSWORD_MUT"), dsn=os.getenv("ORACLE_DSN")
    )
    try:
        cur = conn_mut.cursor()
        try:
            cur.execute(
                "SELECT COUNT(*) FROM OPS_OWNER.OPS_KILL_AUDIT "
                "WHERE inst_id = :inst AND sid = :sid AND serial_no = :serial",
                inst=inst_id, sid=sid, serial=serial,
            )
            return int(cur.fetchone()[0])
        finally:
            cur.close()
    finally:
        conn_mut.close()


# ---- 1.11-sandbox-transicao (decisao_c1.md §8; decisao_c1b.md §5): estrutura dos sandbox, sem conexão ----

# S0: versão do PKG que cada sandbox de kill exige. O T1 é o único que exige a v1.
NOMES_SANDBOX_KILL = {
    "test_sandbox_kill_sessao_valida_encerrada": 2,
    "test_sandbox_kill_alvo_nao_encontrado": 2,
    "test_sandbox_kill_param_invalido": 2,
    "test_sandbox_kill_propria_sessao_ou_usuario_protegido": 2,
    "test_sandbox_kill_t1_python_v2_contra_pkg_v1": 1,
    "test_sandbox_kill_t2_bloco_v1_contra_pkg_v2": 2,
    "test_sandbox_kill_t3_divergencia_de_identidade": 2,
    "test_sandbox_kill_t5a_esperado_nulo_contra_observado": 2,
    "test_sandbox_kill_t6a_mais_de_128_bytes_no_pkg": 2,
    "test_sandbox_kill_t6b_128_bytes_no_pkg": 2,
    "test_sandbox_kill_t6c_ref_maiuscula_no_pkg": 2,
    "test_sandbox_kill_t6d_128_caracteres_pelo_caminho_de_producao": 2,
}
BLOCOS_DIRETOS = ("BLOCO_V1_LITERAL", "BLOCO_V2_DIRETO")
SANDBOX_ALVO_ABERTO = (
    "test_sandbox_kill_sessao_valida_encerrada",
    "test_sandbox_kill_propria_sessao_ou_usuario_protegido",
    "test_sandbox_kill_t1_python_v2_contra_pkg_v1",
    "test_sandbox_kill_t3_divergencia_de_identidade",
    "test_sandbox_kill_t5a_esperado_nulo_contra_observado",
)
SANDBOX_BLOCO_DIRETO = (
    "test_sandbox_kill_t2_bloco_v1_contra_pkg_v2",
    "test_sandbox_kill_t6a_mais_de_128_bytes_no_pkg",
    "test_sandbox_kill_t6b_128_bytes_no_pkg",
    "test_sandbox_kill_t6c_ref_maiuscula_no_pkg",
)
SANDBOX_LENGTHB = (
    "test_sandbox_kill_t6a_mais_de_128_bytes_no_pkg",
    "test_sandbox_kill_t6b_128_bytes_no_pkg",
    "test_sandbox_kill_t6d_128_caracteres_pelo_caminho_de_producao",
)
SANDBOX_PRIVILEGIO_NEGATIVO = (
    "test_sandbox_privilegio_negativo_startup_diag",
    "test_sandbox_privilegio_negativo_startup_kill",
)


def _funcoes_do_arquivo():
    """Funções de nível de módulo deste arquivo, por nome (lidas do código-fonte, sem executar nada)."""
    arvore = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    return {n.name: n for n in arvore.body if isinstance(n, ast.FunctionDef)}


def _eh_sandbox_only(funcao) -> bool:
    return any(isinstance(d, ast.Attribute) and d.attr == "sandbox_only" for d in funcao.decorator_list)


def _chamadas_de(funcao, nome):
    return [n for n in ast.walk(funcao) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == nome]


def _executes_de_bloco_direto(funcao):
    return [
        n for n in ast.walk(funcao)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "execute"
        and n.args and isinstance(n.args[0], ast.Name) and n.args[0].id in BLOCOS_DIRETOS
    ]


def _chamadas_ao_pkg(funcao):
    return _chamadas_de(funcao, "matar_sessao_oracle") + _executes_de_bloco_direto(funcao)


def test_s0_sandbox_de_kill_estao_todos_na_lista_com_a_versao():
    """S0 (mata M_SB16): toda função sandbox_only que chama o PKG (matar_sessao_oracle, bloco direto ou constante
    com PKG_OPS_KILL) está em NOMES_SANDBOX_KILL; o T1 exige a v1 e os demais, a v2."""
    funcoes = _funcoes_do_arquivo()
    chamam = {
        nome for nome, f in funcoes.items()
        if _eh_sandbox_only(f) and (
            _chamadas_ao_pkg(f)
            or any(isinstance(n, ast.Constant) and isinstance(n.value, str) and "PKG_OPS_KILL" in n.value
                   for n in ast.walk(f))
        )
    }
    assert chamam == set(NOMES_SANDBOX_KILL)
    assert {n for n, v in NOMES_SANDBOX_KILL.items() if v == 1} == {"test_sandbox_kill_t1_python_v2_contra_pkg_v1"}
    assert set(NOMES_SANDBOX_KILL.values()) == {1, 2}


@pytest.mark.parametrize("nome", sorted(NOMES_SANDBOX_KILL))
def test_s1_sandbox_de_kill_gate_e_o_primeiro_comando(nome):
    """S1 (K5 estendido; mata M_SB15): o 1º comando depois da docstring é _exigir_pkg_kill_v2(), antes de todo
    oracledb.connect."""
    funcao = _funcoes_do_arquivo()[nome]
    primeiro = _corpo_sem_docstring(funcao)[0]
    assert (
        isinstance(primeiro, ast.Expr) and isinstance(primeiro.value, ast.Call)
        and isinstance(primeiro.value.func, ast.Name) and primeiro.value.func.id == "_exigir_pkg_kill_v2"
        and not primeiro.value.args and not primeiro.value.keywords
    ), f"{nome}: o 1º comando não é _exigir_pkg_kill_v2()"
    assert all(primeiro.lineno < n.lineno for n in ast.walk(funcao) if _eh_chamada_connect(n)), \
        f"{nome}: connect antes do gate"


@pytest.mark.parametrize("nome", sorted(NOMES_SANDBOX_KILL))
def test_s2_prova_da_versao_antes_de_toda_chamada_ao_pkg(nome):
    """S2 (mata M_SB1 a M_SB4): exatamente uma _exigir_versao_pkg_kill(<conexão>, <versão literal>), com a versão
    de NOMES_SANDBOX_KILL, numa linha anterior a toda chamada ao PKG."""
    funcao = _funcoes_do_arquivo()[nome]
    provas = _chamadas_de(funcao, "_exigir_versao_pkg_kill")
    assert len(provas) == 1, f"{nome}: {len(provas)} provas da versão"
    prova = provas[0]
    assert (
        len(prova.args) == 2 and not prova.keywords and isinstance(prova.args[0], ast.Name)
        and isinstance(prova.args[1], ast.Constant) and prova.args[1].value == NOMES_SANDBOX_KILL[nome]
    ), f"{nome}: a prova não é (conexão, {NOMES_SANDBOX_KILL[nome]})"
    chamadas = _chamadas_ao_pkg(funcao)
    assert chamadas and all(prova.lineno < c.lineno for c in chamadas), f"{nome}: chamada ao PKG antes da prova"


class _CursorArgumentosFake:
    """Cursor mínimo para os helpers de prova (S3 e S3b): devolve as linhas dadas e guarda SQL e binds."""

    def __init__(self, linhas):
        self.linhas = list(linhas)
        self.sql = []
        self.binds = []
        self.fechado = False

    def execute(self, sql, **binds):
        self.sql.append(sql)
        self.binds.append(binds)

    def fetchall(self):
        return list(self.linhas)

    def fetchone(self):
        return self.linhas[0]

    def close(self):
        self.fechado = True


class _ConexaoArgumentosFake:
    def __init__(self, linhas):
        self.cur = _CursorArgumentosFake(linhas)

    def cursor(self):
        return self.cur


def _linhas_all_arguments(formais, overload=None, defaulted="N"):
    return [(posicao, nome, sentido, overload, defaulted) for posicao, nome, sentido in formais]


def _linhas_v2_com_nome_trocado():
    linhas = _linhas_all_arguments(FORMAIS_PKG_KILL_V2)
    linhas[4] = (5, "P_PROGRAMA_ESPERADO", "IN", None, "N")
    return linhas


@pytest.mark.parametrize("formais, versao", [(FORMAIS_PKG_KILL_V1, 1), (FORMAIS_PKG_KILL_V2, 2)], ids=["v1", "v2"])
def test_s3_versao_pkg_kill_reconhece_as_duas_listas_exatas(formais, versao):
    """S3 (mata M_SB8): a lista exata v1 dá 1 e a v2 dá 2; o SQL filtra dono, pacote, procedure e data_level = 0, e o
    cursor é fechado."""
    conn = _ConexaoArgumentosFake(_linhas_all_arguments(formais))
    assert _versao_pkg_kill_instalada(conn) == versao
    for trecho in ("owner = 'OPS_OWNER'", "package_name = 'PKG_OPS_KILL'", "object_name = 'KILL_SESSION'",
                   "data_level = 0", "FROM all_arguments"):
        assert trecho in conn.cur.sql[0], trecho
    assert conn.cur.fechado


@pytest.mark.parametrize("linhas", [
    [],
    _linhas_v2_com_nome_trocado(),
    _linhas_all_arguments(FORMAIS_PKG_KILL_V2, overload="1"),
    _linhas_all_arguments(FORMAIS_PKG_KILL_V1, overload="1") + _linhas_all_arguments(FORMAIS_PKG_KILL_V2, overload="2"),
    _linhas_all_arguments(FORMAIS_PKG_KILL_V2, defaulted="Y"),
    _linhas_all_arguments(FORMAIS_PKG_KILL_V1[:3] + ((4, "P_STATUS", "IN"),)),
], ids=["vazio", "nome_trocado", "sobrecarga", "v1_e_v2_juntos", "com_default", "p_status_in"])
def test_s3_versao_pkg_kill_desconhecida_falha_e_nao_pula(linhas):
    """S3 (mata M_SB5, M_SB6, M_SB6B, M_SB7): qualquer lista que não seja exatamente a v1 ou a v2 é falha, nunca skip."""
    with pytest.raises(BaseException) as erro:
        _versao_pkg_kill_instalada(_ConexaoArgumentosFake(linhas))
    assert erro.type is pytest.fail.Exception and "não reconhecido" in str(erro.value)


def test_s3_exigir_versao_outra_conhecida_pula_e_desconhecida_falha():
    """S3: _exigir_versao_pkg_kill pula com a outra versão conhecida, falha com a desconhecida e segue com a certa."""
    with pytest.raises(BaseException) as pulo:
        _exigir_versao_pkg_kill(_ConexaoArgumentosFake(_linhas_all_arguments(FORMAIS_PKG_KILL_V1)), 2)
    assert pulo.type is pytest.skip.Exception and "v1" in str(pulo.value) and "v2" in str(pulo.value)
    with pytest.raises(BaseException) as falha:
        _exigir_versao_pkg_kill(_ConexaoArgumentosFake([]), 2)
    assert falha.type is pytest.fail.Exception
    assert _exigir_versao_pkg_kill(_ConexaoArgumentosFake(_linhas_all_arguments(FORMAIS_PKG_KILL_V2)), 2) is None


def test_s3b_exigir_lengthb_igual_segue_e_diferente_falha():
    """S3b (mata M_SB18): valor medido igual segue; diferente é falha, nunca skip; o SQL é SELECT LENGTHB(:v) FROM DUAL
    com o bind v, e o cursor é fechado."""
    conn = _ConexaoArgumentosFake([(128,)])
    assert _exigir_lengthb(conn, "a" * 128, 128) is None
    assert conn.cur.sql == ["SELECT LENGTHB(:v) FROM DUAL"] and conn.cur.binds == [{"v": "a" * 128}]
    assert conn.cur.fechado
    with pytest.raises(BaseException) as falha:
        _exigir_lengthb(_ConexaoArgumentosFake([(256,)]), "é" * 128, 128)
    assert falha.type is pytest.fail.Exception and "medido=256" in str(falha.value)


def test_s4_alvo_a_prova_de_versao():
    """S4 (mata M_SB9, M_SB10, M_SB19): todo execute de bloco direto usa p_sid=SID_INEXISTENTE; T6a, T6b e T6c não
    chamam matar_sessao_oracle; o T6d tem uma só, com sid=SID_INEXISTENTE; no T1 a identidade é
    _com_logon_divergente(...)."""
    funcoes = _funcoes_do_arquivo()
    for nome in SANDBOX_BLOCO_DIRETO:
        executes = _executes_de_bloco_direto(funcoes[nome])
        assert executes, f"{nome}: sem execute de bloco direto"
        for chamada in executes:
            sid = {k.arg: k.value for k in chamada.keywords}.get("p_sid")
            assert isinstance(sid, ast.Name) and sid.id == "SID_INEXISTENTE", f"{nome}:{chamada.lineno}: p_sid"
    for nome in SANDBOX_BLOCO_DIRETO[1:]:
        assert not _chamadas_de(funcoes[nome], "matar_sessao_oracle"), f"{nome}: chama matar_sessao_oracle"
    t6d = _chamadas_de(funcoes["test_sandbox_kill_t6d_128_caracteres_pelo_caminho_de_producao"], "matar_sessao_oracle")
    assert len(t6d) == 1
    sid = {k.arg: k.value for k in t6d[0].keywords}.get("sid")
    assert isinstance(sid, ast.Name) and sid.id == "SID_INEXISTENTE"
    t1 = _chamadas_de(funcoes["test_sandbox_kill_t1_python_v2_contra_pkg_v1"], "matar_sessao_oracle")
    assert len(t1) == 1
    identidade = {k.arg: k.value for k in t1[0].keywords}.get("identidade_esperada")
    assert (isinstance(identidade, ast.Call) and isinstance(identidade.func, ast.Name)
            and identidade.func.id == "_com_logon_divergente")
    assert SID_INEXISTENTE == 999999


@pytest.mark.parametrize("nome", SANDBOX_ALVO_ABERTO)
def test_s5_chamada_com_a_conexao_alvo_aberta(nome):
    """S5 (mata M_SB11; C1 F8, achado 6.5): toda matar_sessao_oracle fica no corpo do try que segue
    conn_alvo = oracledb.connect(...)."""
    funcao = _funcoes_do_arquivo()[nome]
    chamadas = _chamadas_de(funcao, "matar_sessao_oracle")
    assert chamadas, f"{nome}: nenhuma chamada a matar_sessao_oracle"
    dentro = set()
    for pai in ast.walk(funcao):
        comandos = getattr(pai, "body", None)
        if not isinstance(comandos, list):
            continue
        for i, comando in enumerate(comandos[:-1]):
            if (isinstance(comando, ast.Assign) and _eh_chamada_connect(comando.value)
                    and isinstance(comando.targets[0], ast.Name) and comando.targets[0].id == "conn_alvo"
                    and isinstance(comandos[i + 1], ast.Try)):
                for stmt in comandos[i + 1].body:
                    dentro |= {id(n) for n in ast.walk(stmt)}
    assert all(id(c) in dentro for c in chamadas), f"{nome}: matar_sessao_oracle fora do try da conexão alvo"


def test_s6_sandbox_sem_sql_de_sessao_nem_ambiente():
    """S6 (mata M_SB12): nas funções sandbox_only, fora as 2 de privilégio negativo, nenhuma constante com ALTER,
    NLS_, DBMS_SESSION ou SET_NLS (nem ALTER seguido de SESSION ou SYSTEM, em qualquer caixa); nenhum parâmetro
    monkeypatch; nenhum
    setenv nem escrita em os.environ."""
    proibidos = ("ALTER", "NLS_", "DBMS_SESSION", "SET_NLS")
    funcoes = [f for f in _funcoes_do_arquivo().values()
               if _eh_sandbox_only(f) and f.name not in SANDBOX_PRIVILEGIO_NEGATIVO]
    assert len(funcoes) >= len(NOMES_SANDBOX_KILL) + 1
    for f in funcoes:
        assert "monkeypatch" not in [a.arg for a in f.args.args], f"{f.name}: monkeypatch"
        for n in ast.walk(f):
            if isinstance(n, ast.Constant) and isinstance(n.value, str):
                assert not any(p in n.value for p in proibidos), f"{f.name}:{n.lineno}: constante proibida"
                assert not re.search(r"(?i)\balter\s+(session|system)\b", n.value), f"{f.name}:{n.lineno}: alter"
            assert not (isinstance(n, ast.Attribute) and n.attr == "setenv"), f"{f.name}: setenv"
            assert not (isinstance(n, ast.Subscript) and isinstance(n.ctx, ast.Store)
                        and "environ" in ast.unparse(n.value)), f"{f.name}: escreve os.environ"


def test_s7_conta_mut_so_le_a_auditoria():
    """S7 (mata M_SB13; P1): entre as funções sandbox_only e os helpers, só o teste do usuário protegido e os 2
    helpers de auditoria citam ORACLE_USER_MUT; nos helpers, todo SQL é SELECT sobre OPS_OWNER.OPS_KILL_AUDIT, sem
    FOR UPDATE, e não há commit."""
    funcoes = _funcoes_do_arquivo()
    citam = {
        nome for nome, f in funcoes.items()
        if (_eh_sandbox_only(f) or nome.startswith("_"))
        and any(isinstance(n, ast.Constant) and n.value == "ORACLE_USER_MUT" for n in ast.walk(f))
    }
    assert citam == {"test_sandbox_kill_propria_sessao_ou_usuario_protegido", "_auditoria_por_ref",
                     "_contar_auditoria_alvo"}
    for nome in ("_auditoria_por_ref", "_contar_auditoria_alvo"):
        f = funcoes[nome]
        executes = [n for n in ast.walk(f)
                    if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "execute"]
        assert executes, nome
        for chamada in executes:
            assert isinstance(chamada.args[0], ast.Constant), f"{nome}: SQL não literal"
            sql = chamada.args[0].value
            assert sql.lstrip().upper().startswith("SELECT") and "OPS_OWNER.OPS_KILL_AUDIT" in sql, nome
            assert "FOR UPDATE" not in sql.upper(), nome
        assert not any(isinstance(n, ast.Attribute) and n.attr in ("commit", "callproc", "callfunc", "executemany")
                       for n in ast.walk(f)), f"{nome}: escrita"


def test_s8_associacoes_dos_blocos_diretos():
    """S8 (mata M_SB14): o BLOCO_V1_LITERAL tem as 4 associações do Python v1 (C1 F6), e o BLOCO_V2_DIRETO, as 9 da
    chamada de produção, na mesma ordem."""
    def associacoes(texto):
        return re.findall(r"(\w+)\s*=>", texto)

    assert associacoes(BLOCO_V1_LITERAL) == ["p_inst_id", "p_sid", "p_serial", "p_status"]
    producao = associacoes(inspect.getsource(oracle_dba.matar_sessao_oracle))
    assert len(producao) == 9 and associacoes(BLOCO_V2_DIRETO) == producao
    for bloco in (BLOCO_V1_LITERAL, BLOCO_V2_DIRETO):
        assert bloco.count("OPS_OWNER.PKG_OPS_KILL.KILL_SESSION(") == 1


@pytest.mark.parametrize("nome", SANDBOX_LENGTHB)
def test_s9_lengthb_antes_da_chamada_e_na_conexao_da_prova(nome):
    """S9 (mata M_SB17, M_SB20): no T6a, T6b e T6d, _exigir_lengthb(<conexão da prova>, ...) vem antes da chamada ao
    PKG."""
    funcao = _funcoes_do_arquivo()[nome]
    medidas = _chamadas_de(funcao, "_exigir_lengthb")
    provas = _chamadas_de(funcao, "_exigir_versao_pkg_kill")
    chamadas = _chamadas_ao_pkg(funcao)
    assert len(medidas) == 1 and len(provas) == 1 and chamadas, f"{nome}: estrutura"
    assert isinstance(medidas[0].args[0], ast.Name) and medidas[0].args[0].id == provas[0].args[0].id, \
        f"{nome}: LENGTHB fora da conexão da prova"
    assert all(medidas[0].lineno < c.lineno for c in chamadas), f"{nome}: LENGTHB depois da chamada"


def test_s10_sandbox_sem_conexao_em_assert():
    """S10 (mata M_SB21; C7 N2, L57): nas funções sandbox_only e nos helpers, nenhum assert cita nome que começa
    com conn. Na falha, o pytest imprimiria o repr da conexão, com usuário e DSN."""
    funcoes = [f for nome, f in _funcoes_do_arquivo().items() if _eh_sandbox_only(f) or nome.startswith("_")]
    assert len(funcoes) >= len(NOMES_SANDBOX_KILL) + 1
    achados = [f"{f.name}:{a.lineno}" for f in funcoes for a in ast.walk(f) if isinstance(a, ast.Assert)
               and any(isinstance(n, ast.Name) and n.id.startswith("conn") for n in ast.walk(a))]
    assert achados == [], f"assert com conexão: {achados}"


# =============================================================================
# B. TESTES EM AMBIENTE DE SANDBOX (REQUER ORACLE_SANDBOX=1)
# =============================================================================

def _exigir_pkg_kill_v2() -> None:
    """Gate do ensaio 4.1 (A6). Não substitui o ORACLE_SANDBOX, que o conftest confere antes."""
    if os.getenv("OPS_KILL_PKG_VERSAO") != "2":
        pytest.skip("Teste ignorado: requer OPS_KILL_PKG_VERSAO=2 (PKG_OPS_KILL v2 instalado)")


def _ler_identidade_gv_session(conn, inst_id, sid, serial):
    """Identidade (username, program, machine, logon_time) lida da GV$SESSION pela conexão recebida.
    Não abre nem fecha a conexão; fecha o próprio cursor."""
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT username, program, machine, logon_time FROM GV$SESSION "
            "WHERE inst_id = :inst AND sid = :sid AND serial# = :serial",
            inst=inst_id, sid=sid, serial=serial,
        )
        username, program, machine, logon_time = cur.fetchone()
    finally:
        cur.close()
    return {"username": username, "program": program, "machine": machine, "logon_time": logon_time}


def _ler_propria_sessao(conn):
    """(inst_id, sid, serial) da própria sessão da conexão recebida."""
    cur = conn.cursor()
    try:
        cur.execute("SELECT SYS_CONTEXT('USERENV', 'SID'), SYS_CONTEXT('USERENV', 'INSTANCE') FROM DUAL")
        row = cur.fetchone()
        sid = int(row[0])
        inst_id = int(row[1])
        cur.execute("SELECT serial# FROM GV$SESSION WHERE inst_id = :inst AND sid = :sid", inst=inst_id, sid=sid)
        serial = int(cur.fetchone()[0])
    finally:
        cur.close()
    return inst_id, sid, serial


@pytest.mark.sandbox_only
def test_sandbox_kill_sessao_valida_encerrada():
    """Reproduz caso validado no MODELO: encerramento de sessão de STARTUP_DIAG (retorna ENCERRADA)."""
    _exigir_pkg_kill_v2()
    user_diag = os.getenv("ORACLE_USER_DIAG")
    pass_diag = os.getenv("ORACLE_PASSWORD_DIAG")
    dsn = os.getenv("ORACLE_DSN")

    # 1. Abre sessão descartável com STARTUP_DIAG para servir de alvo
    conn_alvo = oracledb.connect(user=user_diag, password=pass_diag, dsn=dsn)
    try:
        inst_alvo, sid_alvo, serial_alvo = _ler_propria_sessao(conn_alvo)
        identidade = _ler_identidade_gv_session(conn_alvo, inst_alvo, sid_alvo, serial_alvo)
        # 1b. Prova da versão instalada pela conta KILL (1.11-sandbox-transicao, C1 §4 G2)
        conn_kill = oracledb.connect(
            user=os.getenv("ORACLE_USER_KILL"), password=os.getenv("ORACLE_PASSWORD_KILL"), dsn=dsn
        )
        try:
            _exigir_versao_pkg_kill(conn_kill, 2)
        finally:
            conn_kill.close()

        # 2. Executa encerramento via matar_sessao_oracle (conta KILL acionando PKG_OPS_KILL v2)
        res_json = matar_sessao_oracle(
            sid=sid_alvo, serial=serial_alvo, inst_id=inst_alvo,
            identidade_esperada=identidade, ref_aprovacao=uuid.uuid4().hex,
        )
        res = json.loads(res_json)

        assert res.get("status_banco") in ("ENCERRADA", "MARCADA_PARA_KILL"), f"Esperado ENCERRADA, obtido: {res}"
    finally:
        try:
            conn_alvo.close()
        except Exception:
            pass


@pytest.mark.sandbox_only
def test_sandbox_kill_alvo_nao_encontrado():
    """Reproduz caso validado no MODELO: SID 999999 / serial 1 retorna ALVO_NAO_ENCONTRADO."""
    _exigir_pkg_kill_v2()
    user_diag = os.getenv("ORACLE_USER_DIAG")
    pass_diag = os.getenv("ORACLE_PASSWORD_DIAG")
    dsn = os.getenv("ORACLE_DSN")

    # A identidade (formato válido) vem da própria sessão DIAG; o alvo inexistente é só o par sid/serial.
    conn = oracledb.connect(user=user_diag, password=pass_diag, dsn=dsn)
    try:
        inst_id, sid, serial = _ler_propria_sessao(conn)
        identidade = _ler_identidade_gv_session(conn, inst_id, sid, serial)
    finally:
        try:
            conn.close()
        except Exception:
            pass
    # Prova da versão instalada pela conta KILL (1.11-sandbox-transicao, C1 §4 G2)
    conn_kill = oracledb.connect(
        user=os.getenv("ORACLE_USER_KILL"), password=os.getenv("ORACLE_PASSWORD_KILL"), dsn=dsn
    )
    try:
        _exigir_versao_pkg_kill(conn_kill, 2)
    finally:
        conn_kill.close()

    res_json = matar_sessao_oracle(
        sid=999999, serial=1, inst_id=1,
        identidade_esperada=identidade, ref_aprovacao=uuid.uuid4().hex,
    )
    res = json.loads(res_json)
    assert res.get("status_banco") == "ALVO_NAO_ENCONTRADO"


@pytest.mark.sandbox_only
def test_sandbox_kill_param_invalido():
    """Validação local: SID -1 dá PARAM_INVALIDO antes de qualquer conexão da conta KILL; não chega ao PKG
    (1.11-sandbox-transicao, C1 F9). A recusa do PKG é provada pelos T6a e T6c."""
    _exigir_pkg_kill_v2()
    user_diag = os.getenv("ORACLE_USER_DIAG")
    pass_diag = os.getenv("ORACLE_PASSWORD_DIAG")
    dsn = os.getenv("ORACLE_DSN")

    # Identidade e ref válidos: o PARAM_INVALIDO vem do SID -1, não da identidade.
    conn = oracledb.connect(user=user_diag, password=pass_diag, dsn=dsn)
    try:
        inst_id, sid, serial = _ler_propria_sessao(conn)
        identidade = _ler_identidade_gv_session(conn, inst_id, sid, serial)
    finally:
        try:
            conn.close()
        except Exception:
            pass
    # Prova da versão instalada pela conta KILL (1.11-sandbox-transicao, C1 §4 G2)
    conn_kill = oracledb.connect(
        user=os.getenv("ORACLE_USER_KILL"), password=os.getenv("ORACLE_PASSWORD_KILL"), dsn=dsn
    )
    try:
        _exigir_versao_pkg_kill(conn_kill, 2)
    finally:
        conn_kill.close()

    res_json = matar_sessao_oracle(
        sid=-1, serial=1, inst_id=1,
        identidade_esperada=identidade, ref_aprovacao=uuid.uuid4().hex,
    )
    res = json.loads(res_json)
    assert res.get("status_banco") == "PARAM_INVALIDO"


@pytest.mark.sandbox_only
def test_sandbox_kill_propria_sessao_ou_usuario_protegido():
    """Sessão STARTUPADMIN (usuário protegido) como alvo, com a conexão alvo ABERTA durante a chamada
    (implantacao.md §5, achado 6.5; 1.11-sandbox-transicao, C1 F8): USUARIO_PROTEGIDO."""
    _exigir_pkg_kill_v2()
    user_mut = os.getenv("ORACLE_USER_MUT")
    pass_mut = os.getenv("ORACLE_PASSWORD_MUT")
    dsn = os.getenv("ORACLE_DSN")

    # Conecta com a conta administrativa de mutação (STARTUPADMIN), que fica aberta até depois da chamada
    conn_alvo = oracledb.connect(user=user_mut, password=pass_mut, dsn=dsn)
    try:
        inst_admin, sid_admin, serial_admin = _ler_propria_sessao(conn_alvo)
        identidade = _ler_identidade_gv_session(conn_alvo, inst_admin, sid_admin, serial_admin)
        # Prova da versão instalada pela conta KILL (1.11-sandbox-transicao, C1 §4 G2)
        conn_kill = oracledb.connect(
            user=os.getenv("ORACLE_USER_KILL"), password=os.getenv("ORACLE_PASSWORD_KILL"), dsn=dsn
        )
        try:
            _exigir_versao_pkg_kill(conn_kill, 2)
        finally:
            conn_kill.close()
        # Tentativa de encerramento contra conta protegida, com a sessão alvo viva
        ref = uuid.uuid4().hex
        res = json.loads(matar_sessao_oracle(
            sid=sid_admin, serial=serial_admin, inst_id=inst_admin,
            identidade_esperada=identidade, ref_aprovacao=ref,
        ))
        # Reforço declarado (C1 §3): com chamador KILL e alvo MUT, PROPRIA_SESSAO é impossível.
        assert res.get("status_banco") == "USUARIO_PROTEGIDO", f"status obtido: {res.get('status_banco')}"
    finally:
        try:
            conn_alvo.close()
        except Exception:
            pass


@pytest.mark.sandbox_only
def test_sandbox_privilegio_negativo_startup_diag():
    """STARTUP_DIAG tentando comando direto é bloqueado com ORA-01031 (privilégio insuficiente)."""
    user = os.getenv("ORACLE_USER_DIAG")
    password = os.getenv("ORACLE_PASSWORD_DIAG")
    dsn = os.getenv("ORACLE_DSN")

    conn = oracledb.connect(user=user, password=password, dsn=dsn)
    cur = conn.cursor()
    comando_proibido = " ".join(["ALTER", "SYSTEM", "KILL", "SESSION", "'1,1'"])

    with pytest.raises(oracledb.DatabaseError) as exc_info:
        cur.execute(comando_proibido)

    assert "ORA-01031" in str(exc_info.value), f"Esperado ORA-01031, obtido: {exc_info.value}"
    cur.close()
    conn.close()


@pytest.mark.sandbox_only
def test_sandbox_privilegio_negativo_startup_kill():
    """STARTUP_KILL tentando comando direto é bloqueado com ORA-01031 (privilégio insuficiente)."""
    user = os.getenv("ORACLE_USER_KILL")
    password = os.getenv("ORACLE_PASSWORD_KILL")
    dsn = os.getenv("ORACLE_DSN")

    conn = oracledb.connect(user=user, password=password, dsn=dsn)
    cur = conn.cursor()
    comando_proibido = " ".join(["ALTER", "SYSTEM", "KILL", "SESSION", "'1,1'"])

    with pytest.raises(oracledb.DatabaseError) as exc_info:
        cur.execute(comando_proibido)

    assert "ORA-01031" in str(exc_info.value), f"Esperado ORA-01031, obtido: {exc_info.value}"
    cur.close()
    conn.close()


# ---- 1.11-sandbox-transicao (decisao_c1.md §3; decisao_c1b.md §2): T1, T2, T3, T5a, T5-expr e T6a a T6d ----
# Só rodam com ORACLE_SANDBOX=1 do operador e OPS_KILL_PKG_VERSAO=2 (gate), depois da prova da versão instalada.
# Mensagens de asserção só com código ou nome de campo (L57).

@pytest.mark.sandbox_only
def test_sandbox_kill_t1_python_v2_contra_pkg_v1(caplog):
    """T1 (C1 §3): Python v2 contra o PKG v1 dá ERRO_ORACLE com ORA-06550 (PLS-00306 no log local), resultado
    desconhecido, alvo vivo e auditoria inalterada. O logon_time divergente faz um PKG trocado para v2 recusar."""
    _exigir_pkg_kill_v2()
    dsn = os.getenv("ORACLE_DSN")
    conn_alvo = oracledb.connect(user=os.getenv("ORACLE_USER_DIAG"), password=os.getenv("ORACLE_PASSWORD_DIAG"), dsn=dsn)
    try:
        inst_alvo, sid_alvo, serial_alvo = _ler_propria_sessao(conn_alvo)
        identidade = _ler_identidade_gv_session(conn_alvo, inst_alvo, sid_alvo, serial_alvo)
        conn_kill = oracledb.connect(
            user=os.getenv("ORACLE_USER_KILL"), password=os.getenv("ORACLE_PASSWORD_KILL"), dsn=dsn
        )
        try:
            _exigir_versao_pkg_kill(conn_kill, 1)
        finally:
            conn_kill.close()
        antes = _contar_auditoria_alvo(inst_alvo, sid_alvo, serial_alvo)
        with caplog.at_level(logging.WARNING, logger=oracle_dba.logger.name):
            res = json.loads(matar_sessao_oracle(
                sid=sid_alvo, serial=serial_alvo, inst_id=inst_alvo,
                identidade_esperada=_com_logon_divergente(identidade), ref_aprovacao=uuid.uuid4().hex,
            ))
        assert res.get("status_banco") == "ERRO_ORACLE", f"status obtido: {res.get('status_banco')}"
        assert res.get("codigo_erro") == "ORA-06550", f"código obtido: {res.get('codigo_erro')}"
        assert res.get("resultado_desconhecido") is True
        assert any("PLS-00306" in r.getMessage() for r in caplog.records), "PLS-00306 ausente do log local"
        viva = _sessao_viva(conn_alvo, inst_alvo, sid_alvo, serial_alvo)
        assert viva, "alvo não está vivo"
        assert _contar_auditoria_alvo(inst_alvo, sid_alvo, serial_alvo) == antes, "auditoria do alvo mudou"
    finally:
        try:
            conn_alvo.close()
        except Exception:
            pass


@pytest.mark.sandbox_only
def test_sandbox_kill_t2_bloco_v1_contra_pkg_v2():
    """T2 (C1 §3): o bloco literal do Python v1 (4 argumentos) contra o PKG v2 dá ORA-06550 com PLS-00306 e não
    grava auditoria. O alvo é inexistente: se o PKG voltar a v1 no meio, nada é encerrado."""
    _exigir_pkg_kill_v2()
    antes = _contar_auditoria_alvo(INST_ID_TESTE, SID_INEXISTENTE, SERIAL_TESTE)
    conn_kill = oracledb.connect(
        user=os.getenv("ORACLE_USER_KILL"), password=os.getenv("ORACLE_PASSWORD_KILL"), dsn=os.getenv("ORACLE_DSN")
    )
    try:
        _exigir_versao_pkg_kill(conn_kill, 2)
        cur = conn_kill.cursor()
        try:
            status_var = cur.var(oracledb.DB_TYPE_VARCHAR, size=128)
            with pytest.raises(oracledb.DatabaseError) as erro:
                cur.execute(
                    BLOCO_V1_LITERAL,
                    p_inst_id=INST_ID_TESTE, p_sid=SID_INEXISTENTE, p_serial=SERIAL_TESTE, p_status=status_var,
                )
        finally:
            cur.close()
    finally:
        conn_kill.close()
    texto = str(erro.value)
    assert "ORA-06550" in texto and "PLS-00306" in texto, "esperado ORA-06550 com PLS-00306"
    assert _contar_auditoria_alvo(INST_ID_TESTE, SID_INEXISTENTE, SERIAL_TESTE) == antes, "auditoria mudou"


@pytest.mark.sandbox_only
@pytest.mark.parametrize("campo", ["program", "logon_time"])
def test_sandbox_kill_t3_divergencia_de_identidade(campo):
    """T3 (C1 §3): program ou logon_time errado dá ALVO_DIVERGENTE, alvo vivo e 1 linha de auditoria com o campo
    divergente e os valores observados."""
    _exigir_pkg_kill_v2()
    dsn = os.getenv("ORACLE_DSN")
    conn_alvo = oracledb.connect(user=os.getenv("ORACLE_USER_DIAG"), password=os.getenv("ORACLE_PASSWORD_DIAG"), dsn=dsn)
    try:
        inst_alvo, sid_alvo, serial_alvo = _ler_propria_sessao(conn_alvo)
        identidade = _ler_identidade_gv_session(conn_alvo, inst_alvo, sid_alvo, serial_alvo)
        if campo == "program":
            esperada = {**identidade, "program": "T3_PROGRAMA_DIVERGENTE"}
        else:
            esperada = _com_logon_divergente(identidade)
        conn_kill = oracledb.connect(
            user=os.getenv("ORACLE_USER_KILL"), password=os.getenv("ORACLE_PASSWORD_KILL"), dsn=dsn
        )
        try:
            _exigir_versao_pkg_kill(conn_kill, 2)
        finally:
            conn_kill.close()
        ref = uuid.uuid4().hex
        res = json.loads(matar_sessao_oracle(
            sid=sid_alvo, serial=serial_alvo, inst_id=inst_alvo,
            identidade_esperada=esperada, ref_aprovacao=ref,
        ))
        assert res.get("status_banco") == "ALVO_DIVERGENTE", f"status obtido: {res.get('status_banco')}"
        assert res.get("resultado_desconhecido") is False
        assert res.get("mensagem") == oracle_dba.MENSAGEM_ALVO_DIVERGENTE
        viva = _sessao_viva(conn_alvo, inst_alvo, sid_alvo, serial_alvo)
        assert viva, "alvo não está vivo"
        linhas = _auditoria_por_ref(ref)
        observados = (identidade["username"], identidade["program"], identidade["machine"], identidade["logon_time"])
        confere = (len(linhas) == 1 and linhas[0][0] == "ALVO_DIVERGENTE" and linhas[0][1] == campo.upper()
                   and linhas[0][2:] == observados)
        assert confere, f"auditoria da ref fora do esperado (campo {campo})"
    finally:
        try:
            conn_alvo.close()
        except Exception:
            pass


@pytest.mark.sandbox_only
@pytest.mark.parametrize("campo", ["program", "machine"])
def test_sandbox_kill_t5a_esperado_nulo_contra_observado(campo):
    """T5a (C1 §3, null-safe): esperado nulo contra observado não nulo dá ALVO_DIVERGENTE, alvo vivo e 1 linha de
    auditoria com o campo. O observado nulo não é provável com o driver thin (P2)."""
    _exigir_pkg_kill_v2()
    dsn = os.getenv("ORACLE_DSN")
    conn_alvo = oracledb.connect(user=os.getenv("ORACLE_USER_DIAG"), password=os.getenv("ORACLE_PASSWORD_DIAG"), dsn=dsn)
    try:
        inst_alvo, sid_alvo, serial_alvo = _ler_propria_sessao(conn_alvo)
        identidade = _ler_identidade_gv_session(conn_alvo, inst_alvo, sid_alvo, serial_alvo)
        if identidade[campo] is None:
            pytest.fail(f"observado de {campo} é nulo: o T5a não se aplica")
        conn_kill = oracledb.connect(
            user=os.getenv("ORACLE_USER_KILL"), password=os.getenv("ORACLE_PASSWORD_KILL"), dsn=dsn
        )
        try:
            _exigir_versao_pkg_kill(conn_kill, 2)
        finally:
            conn_kill.close()
        ref = uuid.uuid4().hex
        res = json.loads(matar_sessao_oracle(
            sid=sid_alvo, serial=serial_alvo, inst_id=inst_alvo,
            identidade_esperada={**identidade, campo: None}, ref_aprovacao=ref,
        ))
        assert res.get("status_banco") == "ALVO_DIVERGENTE", f"status obtido: {res.get('status_banco')}"
        assert res.get("resultado_desconhecido") is False
        viva = _sessao_viva(conn_alvo, inst_alvo, sid_alvo, serial_alvo)
        assert viva, "alvo não está vivo"
        linhas = _auditoria_por_ref(ref)
        confere = len(linhas) == 1 and linhas[0][0] == "ALVO_DIVERGENTE" and linhas[0][1] == campo.upper()
        assert confere, f"auditoria da ref fora do esperado (campo {campo})"
    finally:
        try:
            conn_alvo.close()
        except Exception:
            pass


@pytest.mark.sandbox_only
def test_sandbox_t5_expressao_null_safe_no_banco():
    """T5-expr (C1 §3, P2): a expressão de comparação de texto do PKG v2, DECODE sobre UTL_RAW.CAST_TO_RAW, é
    null-safe no banco real. Só SELECT FROM DUAL pela conta DIAG; não chama o PKG."""
    conn = oracledb.connect(
        user=os.getenv("ORACLE_USER_DIAG"), password=os.getenv("ORACLE_PASSWORD_DIAG"), dsn=os.getenv("ORACLE_DSN")
    )
    try:
        cur = conn.cursor()
        try:
            obtidos = []
            for a, b in ((None, None), ("x", None), (None, "x"), ("x", "x")):
                cur.execute("SELECT DECODE(UTL_RAW.CAST_TO_RAW(:a), UTL_RAW.CAST_TO_RAW(:b), 0, 1) FROM DUAL", a=a, b=b)
                obtidos.append(int(cur.fetchone()[0]))
        finally:
            cur.close()
    finally:
        conn.close()
    assert obtidos == [0, 1, 1, 0]


@pytest.mark.sandbox_only
@pytest.mark.parametrize("campo", ["username", "program", "machine"])
def test_sandbox_kill_t6a_mais_de_128_bytes_no_pkg(campo):
    """T6a (C1b §2): pela chamada direta, 129 bytes num texto de identidade dão PARAM_INVALIDO do PKG e 1 linha de
    auditoria sem campos_divergentes nem alvo_*. Pelo caminho de produção é inalcançável no MODELO (P7)."""
    _exigir_pkg_kill_v2()
    valor = "a" * 129
    ref = uuid.uuid4().hex
    conn_kill = oracledb.connect(
        user=os.getenv("ORACLE_USER_KILL"), password=os.getenv("ORACLE_PASSWORD_KILL"), dsn=os.getenv("ORACLE_DSN")
    )
    try:
        _exigir_versao_pkg_kill(conn_kill, 2)
        _exigir_lengthb(conn_kill, valor, 129)
        textos = {**IDENTIDADE_T6, campo: valor}
        cur = conn_kill.cursor()
        try:
            status_var = cur.var(oracledb.DB_TYPE_VARCHAR, size=128)
            logon_var = cur.var(oracledb.DB_TYPE_DATE)
            logon_var.setvalue(0, IDENTIDADE_T6["logon_time"])
            cur.execute(
                BLOCO_V2_DIRETO,
                p_inst_id=INST_ID_TESTE, p_sid=SID_INEXISTENTE, p_serial=SERIAL_TESTE,
                p_username_esperado=textos["username"], p_program_esperado=textos["program"],
                p_machine_esperado=textos["machine"], p_logon_time_esperado=logon_var,
                p_ref_aprovacao=ref, p_status=status_var,
            )
            status = status_var.getvalue()
        finally:
            cur.close()
    finally:
        conn_kill.close()
    assert status == "PARAM_INVALIDO", f"status obtido: {status}"
    linhas = _auditoria_por_ref(ref)
    confere = len(linhas) == 1 and linhas[0][0] == "PARAM_INVALIDO" and all(v is None for v in linhas[0][1:])
    assert confere, f"auditoria da ref fora do esperado (campo {campo})"


@pytest.mark.sandbox_only
@pytest.mark.parametrize("campo", ["username", "program", "machine"])
def test_sandbox_kill_t6b_128_bytes_no_pkg(campo):
    """T6b (C1b §2): pela chamada direta, 128 bytes passam no limite do PKG (é > e não >=), e o alvo inexistente
    dá ALVO_NAO_ENCONTRADO, com 1 linha de auditoria."""
    _exigir_pkg_kill_v2()
    valor = "a" * 128
    ref = uuid.uuid4().hex
    conn_kill = oracledb.connect(
        user=os.getenv("ORACLE_USER_KILL"), password=os.getenv("ORACLE_PASSWORD_KILL"), dsn=os.getenv("ORACLE_DSN")
    )
    try:
        _exigir_versao_pkg_kill(conn_kill, 2)
        _exigir_lengthb(conn_kill, valor, 128)
        textos = {**IDENTIDADE_T6, campo: valor}
        cur = conn_kill.cursor()
        try:
            status_var = cur.var(oracledb.DB_TYPE_VARCHAR, size=128)
            logon_var = cur.var(oracledb.DB_TYPE_DATE)
            logon_var.setvalue(0, IDENTIDADE_T6["logon_time"])
            cur.execute(
                BLOCO_V2_DIRETO,
                p_inst_id=INST_ID_TESTE, p_sid=SID_INEXISTENTE, p_serial=SERIAL_TESTE,
                p_username_esperado=textos["username"], p_program_esperado=textos["program"],
                p_machine_esperado=textos["machine"], p_logon_time_esperado=logon_var,
                p_ref_aprovacao=ref, p_status=status_var,
            )
            status = status_var.getvalue()
        finally:
            cur.close()
    finally:
        conn_kill.close()
    assert status == "ALVO_NAO_ENCONTRADO", f"status obtido: {status}"
    linhas = _auditoria_por_ref(ref)
    assert len(linhas) == 1 and linhas[0][0] == "ALVO_NAO_ENCONTRADO", f"auditoria da ref fora do esperado ({campo})"


@pytest.mark.sandbox_only
def test_sandbox_kill_t6c_ref_maiuscula_no_pkg():
    """T6c (C1 §3): pela chamada direta, a ref em hexadecimal maiúsculo dá PARAM_INVALIDO do PKG e 1 linha de
    auditoria com essa ref."""
    _exigir_pkg_kill_v2()
    ref = ("f" + uuid.uuid4().hex[1:]).upper()
    conn_kill = oracledb.connect(
        user=os.getenv("ORACLE_USER_KILL"), password=os.getenv("ORACLE_PASSWORD_KILL"), dsn=os.getenv("ORACLE_DSN")
    )
    try:
        _exigir_versao_pkg_kill(conn_kill, 2)
        cur = conn_kill.cursor()
        try:
            status_var = cur.var(oracledb.DB_TYPE_VARCHAR, size=128)
            logon_var = cur.var(oracledb.DB_TYPE_DATE)
            logon_var.setvalue(0, IDENTIDADE_T6["logon_time"])
            cur.execute(
                BLOCO_V2_DIRETO,
                p_inst_id=INST_ID_TESTE, p_sid=SID_INEXISTENTE, p_serial=SERIAL_TESTE,
                p_username_esperado=IDENTIDADE_T6["username"], p_program_esperado=IDENTIDADE_T6["program"],
                p_machine_esperado=IDENTIDADE_T6["machine"], p_logon_time_esperado=logon_var,
                p_ref_aprovacao=ref, p_status=status_var,
            )
            status = status_var.getvalue()
        finally:
            cur.close()
    finally:
        conn_kill.close()
    assert status == "PARAM_INVALIDO", f"status obtido: {status}"
    linhas = _auditoria_por_ref(ref)
    assert len(linhas) == 1 and linhas[0][0] == "PARAM_INVALIDO", "auditoria da ref fora do esperado"


@pytest.mark.sandbox_only
@pytest.mark.parametrize("caractere", ["é", "ś"], ids=["dentro_do_cp1252", "fora_do_cp1252"])
def test_sandbox_kill_t6d_128_caracteres_pelo_caminho_de_producao(caractere):
    """T6d (C1b §2): no MODELO (WE8MSWIN1252, leitura P4), 128 caracteres medem 128 bytes no banco, dentro e fora
    do cp1252; pelo caminho de produção o PKG não recusa por tamanho e dá ALVO_NAO_ENCONTRADO (alvo inexistente)."""
    _exigir_pkg_kill_v2()
    valor = caractere * 128
    ref = uuid.uuid4().hex
    conn_kill = oracledb.connect(
        user=os.getenv("ORACLE_USER_KILL"), password=os.getenv("ORACLE_PASSWORD_KILL"), dsn=os.getenv("ORACLE_DSN")
    )
    try:
        _exigir_versao_pkg_kill(conn_kill, 2)
        _exigir_lengthb(conn_kill, valor, 128)
    finally:
        conn_kill.close()
    res = json.loads(matar_sessao_oracle(
        sid=SID_INEXISTENTE, serial=SERIAL_TESTE, inst_id=INST_ID_TESTE,
        identidade_esperada={**IDENTIDADE_T6, "program": valor}, ref_aprovacao=ref,
    ))
    assert res.get("status_banco") == "ALVO_NAO_ENCONTRADO", f"status obtido: {res.get('status_banco')}"
    assert res.get("resultado_desconhecido") is False
    linhas = _auditoria_por_ref(ref)
    assert len(linhas) == 1 and linhas[0][0] == "ALVO_NAO_ENCONTRADO", "auditoria da ref fora do esperado"


# =============================================================================
# R1 ampliada fase 2, K1 (fase2/decisao_c1.md §2): gate de produção OPS_KILL_PKG_VERSAO=2
# =============================================================================

TEXTOS_FORA_DO_LLM_K1 = ("OPS_KILL_PKG_VERSAO", "PKG_OPS_KILL", "OPS_OWNER")
NOMES_ORACLE_DIAG_K1 = {"coletar_sessoes_ativas", "coletar_top_sql", "coletar_plano_execucao"}
INSTANTE_K1 = datetime(2026, 11, 25, 12, 0, 0, tzinfo=timezone.utc)
PREPARADO_K1 = "2026-11-25T11:59:30+00:00"  # 30 s antes de INSTANTE_K1: dentro do TTL


def _proibido_k1(nome):
    def _falha(*a, **k):
        pytest.fail(f"{nome} chamado com o kill desabilitado")
    return _falha


def _nomes_catalogo_k1(catalogo):
    return {s["function"]["name"] for s in catalogo}


@pytest.mark.parametrize(
    "valor",
    [None, "", "0", "1", "3", " 2", "2 ", "02", "2.0", "v2", "\uff12", "2\n", '"2"', "'2'"],
    ids=["ausente", "vazio", "0", "1", "3", "espaco_antes", "espaco_depois", "02", "2.0", "v2", "largo", "quebra",
         "aspas_duplas", "aspas_simples"],  # K6-T5 (fase 2, R1_M9): aspas não habilitam
)
def test_k1_t1_gate_so_com_o_valor_exato_2(monkeypatch, valor):
    """K1-T1 (mata M_K1_STRIP, M_K1_PERMISSIVO e M_K1_DEFAULT_2): todo valor diferente do exato "2", e a ausência,
    deixam o kill indisponível. "0" é a sentinela do operador (L22)."""
    if valor is None:
        monkeypatch.delenv("OPS_KILL_PKG_VERSAO", raising=False)
    else:
        monkeypatch.setenv("OPS_KILL_PKG_VERSAO", valor)
    assert oracle_dba.kill_habilitado() is False


def test_k1_t1_gate_lido_a_cada_chamada(monkeypatch):
    """K1-T1 (mata M_K1_CACHE_IMPORT): "2" habilita e a retirada desabilita no mesmo processo, sem reimport."""
    monkeypatch.setenv("OPS_KILL_PKG_VERSAO", "2")
    assert oracle_dba.kill_habilitado() is True
    monkeypatch.delenv("OPS_KILL_PKG_VERSAO")
    assert oracle_dba.kill_habilitado() is False
    monkeypatch.setenv("OPS_KILL_PKG_VERSAO", "2")
    assert oracle_dba.kill_habilitado() is True


def test_k1_t2_catalogo_sem_gate_tira_o_kill_tambem_no_local(monkeypatch):
    """K1-T2, unidade (mata M_K1_CAT_LOCAL): sem o gate, o kill sai do catálogo também com o coordenador local, e
    as outras 3 Oracle ficam (positivo). Com o gate, aparece no local e não na nuvem. Entrada malformada é pulada."""
    monkeypatch.delenv("OPS_KILL_PKG_VERSAO", raising=False)
    local = _nomes_catalogo_k1(oracle_dba.ferramentas_do_coordenador(oracle_tools_schema, True))
    assert "matar_sessao_oracle" not in local
    assert NOMES_ORACLE_DIAG_K1 <= local

    monkeypatch.setenv("OPS_KILL_PKG_VERSAO", "2")
    assert "matar_sessao_oracle" in _nomes_catalogo_k1(oracle_dba.ferramentas_do_coordenador(oracle_tools_schema, True))
    nuvem = _nomes_catalogo_k1(oracle_dba.ferramentas_do_coordenador(oracle_tools_schema, False))
    assert not (nuvem & (NOMES_ORACLE_DIAG_K1 | {"matar_sessao_oracle"}))
    assert oracle_dba.ferramentas_do_coordenador([{}, {"function": {"name": 3}}, None], True) == []


def test_k1_t5_preparar_e_conduzir_sem_gate_sem_pre_consulta(monkeypatch, tmp_path, ambiente_fake, caplog):
    """K1-T5 (mata M_K1_PREP): parâmetros válidos e sem o gate: preparar e conduzir devolvem KILL_DESABILITADO, sem
    pré-consulta DIAG, sem prompt, sem conexão e sem JSONL. O JSON fixo não cita variável, pacote nem OPS_OWNER."""
    monkeypatch.delenv("OPS_KILL_PKG_VERSAO")
    monkeypatch.setattr(oracle_dba, "consultar_alvo_sessao_diag", _proibido_k1("consultar_alvo_sessao_diag"))
    monkeypatch.setattr(oracledb, "connect", _proibido_k1("oracledb.connect"))
    log = tmp_path / "kill.log"

    with caplog.at_level(logging.WARNING, logger=oracle_dba.logger.name):
        prep = oracle_dba.preparar_intervencao_kill(dict(ARGS_ALVO), caminho_log=log)
        desfecho = conduzir_kill_hitl(
            dict(ARGS_ALVO), solicitar_aprovacao=_proibido_k1("solicitar_aprovacao"), canal="TESTE", caminho_log=log
        )

    assert prep == {
        "requer_aprovacao": False,
        "motivo": "KILL_DESABILITADO",
        "resultado_tool": oracle_dba.RESULTADO_KILL_DESABILITADO,
    }
    assert desfecho["prompt_exibido"] is False and desfecho["motivo"] == "KILL_DESABILITADO"
    assert desfecho["executado"] is False and desfecho["resultado_desconhecido"] is False
    assert desfecho["resultado_tool"] == oracle_dba.RESULTADO_KILL_DESABILITADO
    assert json.loads(oracle_dba.RESULTADO_KILL_DESABILITADO) == {
        "status": "recusado",
        "motivo": "KILL_DESABILITADO",
        "status_banco": "KILL_DESABILITADO",
        "resultado_desconhecido": False,
        "mensagem": "Encerramento de sessão indisponível nesta instalação. Nenhuma consulta nem conexão foi feita.",
    }
    for texto in TEXTOS_FORA_DO_LLM_K1:
        assert texto not in oracle_dba.RESULTADO_KILL_DESABILITADO
    assert not log.exists()
    assert ambiente_fake == []
    assert caplog.text.count("HITL RECUSADO LOCALMENTE: KILL_DESABILITADO") == 2


def _afirmar_resultado_kill_desabilitado_k1(log, desfecho, aprovador="dba_teste"):
    registros = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines()]
    assert len(registros) == 1, f"só a RESULTADO, sem INTENCAO: {[r.get('fase') for r in registros]}"
    (reg,) = registros
    assert reg["fase"] == "RESULTADO" and reg["decisao"] == "APROVADO" and reg["aprovador"] == aprovador
    assert reg["resultado_banco"] == "KILL_DESABILITADO" and reg["motivo"] == "KILL_DESABILITADO"
    assert reg["resultado_desconhecido"] is False
    assert desfecho["decisao"] == "APROVADO" and desfecho["executado"] is False
    assert desfecho["motivo"] == "KILL_DESABILITADO" and desfecho["resultado_banco"] == "KILL_DESABILITADO"
    assert desfecho["resultado_desconhecido"] is False and desfecho["falha_registro"] is None
    assert desfecho["id_intervencao"] == reg["id_intervencao"]
    assert desfecho["email_enviado"] is None and desfecho["assunto_email"] is None
    tool = json.loads(desfecho["resultado_tool"])
    assert tool["status"] == "abortado" and tool["decisao"] == "APROVADO" and tool["executado"] is False
    assert tool["motivo"] == "KILL_DESABILITADO" and tool["resultado_banco"] == "KILL_DESABILITADO"
    assert aprovador not in desfecho["resultado_tool"], "aprovador vai ao LLM (V5)"
    for texto in TEXTOS_FORA_DO_LLM_K1:
        assert texto not in desfecho["resultado_tool"]


def test_k1_t6a_registrar_aprovado_sem_gate_so_resultado(monkeypatch, tmp_path, ambiente_fake, caplog):
    """K1-T6a (mata M_K1_REG e M_K1_REG_APOS_INTENCAO): APROVADO, no TTL e com aprovador, mas sem o gate: uma
    RESULTADO KILL_DESABILITADO sem INTENCAO; sem execução, sem e-mail e sem conexão."""
    monkeypatch.delenv("OPS_KILL_PKG_VERSAO")
    monkeypatch.setattr(oracle_dba, "executar_kill_verificado", _proibido_k1("executar_kill_verificado"))
    monkeypatch.setattr(oracle_dba, "enviar_alerta_email", _proibido_k1("enviar_alerta_email"))
    monkeypatch.setattr(oracledb, "connect", _proibido_k1("oracledb.connect"))
    log = tmp_path / "kill.log"

    with caplog.at_level(logging.WARNING, logger=oracle_dba.logger.name):
        desfecho = registrar_decisao_kill(
            decisao="APROVADO", aprovador="dba_teste", inst_id=1, sid=101, serial=202, alvo={},
            hash_aprovado="hash-fake", canal="TESTE", preparado_em=PREPARADO_K1, caminho_log=log,
            agora=lambda: INSTANTE_K1,
        )

    _afirmar_resultado_kill_desabilitado_k1(log, desfecho)
    assert "AUDITORIA HITL: APROVADO por dba_teste (TESTE), mas KILL_DESABILITADO" in caplog.text


def test_k1_t6b_variavel_retirada_durante_o_prompt(monkeypatch, tmp_path, ambiente_fake):
    """K1-T6b: dentro de conduzir_kill_hitl, a variável é retirada durante o prompt da CLI e a decisão é APROVADO:
    mesmo desfecho do T6a; só a pré-consulta DIAG de antes do prompt, nenhuma conta KILL."""
    oracle_fake = _instalar_oracle(monkeypatch, _OracleFake([_linha_alvo(), _linha_alvo()], status_pkg="ENCERRADA"))
    monkeypatch.setattr(oracle_dba, "executar_kill_verificado", _proibido_k1("executar_kill_verificado"))

    def _solicitar(prep):
        monkeypatch.delenv("OPS_KILL_PKG_VERSAO")
        return "APROVADO", "dba_teste", None

    log = tmp_path / "kill.log"
    desfecho = conduzir_kill_hitl(dict(ARGS_ALVO), solicitar_aprovacao=_solicitar, canal="TESTE", caminho_log=log)

    assert desfecho["prompt_exibido"] is True
    _afirmar_resultado_kill_desabilitado_k1(log, desfecho)
    assert oracle_fake.conexoes_kill == []
    assert oracle_fake.conexoes.count(USER_DIAG_FAKE) == 1
    assert ambiente_fake == []


def test_k1_t6c_rejeitado_sem_gate_grava_como_sempre(monkeypatch, tmp_path, ambiente_fake):
    """K1-T6c (controle): REJEITADO sem o gate grava a RESULTADO REJEITADO de sempre, sem KILL_DESABILITADO."""
    monkeypatch.delenv("OPS_KILL_PKG_VERSAO")
    log = tmp_path / "kill.log"
    desfecho = registrar_decisao_kill(
        decisao="REJEITADO", aprovador="dba_teste", inst_id=1, sid=101, serial=202, alvo={},
        hash_aprovado="hash-fake", canal="TESTE", preparado_em=PREPARADO_K1, caminho_log=log,
        agora=lambda: INSTANTE_K1,
    )
    (reg,) = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines()]
    assert reg["fase"] == "RESULTADO" and reg["decisao"] == "REJEITADO"
    assert reg["resultado_banco"] != "KILL_DESABILITADO" and reg.get("motivo") != "KILL_DESABILITADO"
    assert desfecho["decisao"] == "REJEITADO" and desfecho["motivo"] != "KILL_DESABILITADO"
    assert desfecho["executado"] is False
    assert ambiente_fake == []


def test_k1_t6d_falha_ao_gravar_a_resultado_do_gate(monkeypatch, tmp_path, ambiente_fake, caplog):
    """K1-T6d (além da lista do §2.4; padrão de falha de gravação da RESULTADO): a gravação falha, o desfecho marca
    falha_registro="RESULTADO" e o registro completo vai ao log de erro; nada é executado."""
    monkeypatch.delenv("OPS_KILL_PKG_VERSAO")
    monkeypatch.setattr(oracle_dba, "executar_kill_verificado", _proibido_k1("executar_kill_verificado"))

    def _falha_gravacao(*a, **k):
        raise OSError(28, "disco cheio simulado")

    monkeypatch.setattr(oracle_dba, "registrar_log_aprovacao_kill", _falha_gravacao)
    with caplog.at_level(logging.WARNING, logger=oracle_dba.logger.name):
        desfecho = registrar_decisao_kill(
            decisao="APROVADO", aprovador="dba_teste", inst_id=1, sid=101, serial=202, alvo={},
            hash_aprovado="hash-fake", canal="TESTE", preparado_em=PREPARADO_K1, caminho_log=tmp_path / "kill.log",
            agora=lambda: INSTANTE_K1,
        )

    assert desfecho["falha_registro"] == "RESULTADO" and desfecho["registro"] is None
    assert desfecho["executado"] is False and desfecho["motivo"] == "KILL_DESABILITADO"
    erros = [r.getMessage() for r in caplog.records if r.levelno >= logging.ERROR]
    (erro,) = [m for m in erros if "FALHA AO GRAVAR RESULTADO (APROVADO/KILL_DESABILITADO, TESTE)" in m]
    registro = json.loads(erro.split("registro=", 1)[1])
    assert registro["resultado_banco"] == "KILL_DESABILITADO" and registro["resultado_desconhecido"] is False
    assert registro["id_intervencao"] == desfecho["id_intervencao"] and registro["aprovador"] == "dba_teste"
    assert ambiente_fake == []


def test_k1_t8_matar_sem_gate_antes_da_sonda(monkeypatch, ambiente_fake, caplog):
    """K1-T8 (mata M_K1_MATAR e M_K1_MATAR_APOS_SONDA): parâmetros e identidade válidos, sem o gate:
    KILL_DESABILITADO antes da sonda de rede e de oracledb.connect."""
    monkeypatch.delenv("OPS_KILL_PKG_VERSAO")
    sondas = []

    def _sonda(dsn, timeout=3.0):
        sondas.append(dsn)
        return {"acessivel": True, "host": "host-teste", "porta": 1521, "latencia_ms": 0.1}

    monkeypatch.setattr(oracle_dba, "verificar_acessibilidade_host", _sonda)
    monkeypatch.setattr(oracledb, "connect", _proibido_k1("oracledb.connect"))

    with caplog.at_level(logging.WARNING, logger=oracle_dba.logger.name):
        bruto = matar_sessao_oracle(
            sid=101, serial=202, inst_id=1, identidade_esperada=dict(IDENTIDADE_VALIDA), ref_aprovacao=REF_VALIDO,
        )

    assert bruto == oracle_dba.RESULTADO_KILL_DESABILITADO
    assert json.loads(bruto)["resultado_desconhecido"] is False
    assert sondas == []
    assert "KILL BLOQUEADO: KILL_DESABILITADO" in caplog.text
    assert ambiente_fake == []


def test_k1_t9_env_example_nao_habilita_o_kill():
    """K1-T9 (mata M_K1_ENV_EXAMPLE_2): o .env.example tem a linha OPS_KILL_PKG_VERSAO= vazia e nenhuma linha
    atribui valor a ela (copiar o exemplo não pode habilitar o kill)."""
    linhas = (ROOT_DIR_TESTE / ".env.example").read_text(encoding="utf-8").splitlines()
    atribuicoes = [l for l in linhas if re.match(r"\s*(export\s+)?OPS_KILL_PKG_VERSAO\s*=", l)]
    assert atribuicoes == ["OPS_KILL_PKG_VERSAO="]


# =============================================================================
# R1 ampliada fase 2, K6 (fase2/decisao_c1.md §8.5): gate em executar_kill_verificado, D2 e R1_M3
# =============================================================================

def test_k6_t1_executar_kill_verificado_sem_gate_antes_de_toda_e_s(monkeypatch, tmp_path, ambiente_fake, caplog):
    """K6-T1 (A6.1; mata M_K6_EXEC_SEM_GATE e M_K6_EXEC_GATE_DEPOIS): chamado direto sem o gate, devolve
    KILL_DESABILITADO antes da reconsulta: zero conexão (DIAG ou KILL), zero sonda, zero SMTP e nenhum JSONL."""
    monkeypatch.delenv("OPS_KILL_PKG_VERSAO")
    monkeypatch.chdir(tmp_path)
    sondas = []
    monkeypatch.setattr(oracle_dba, "verificar_acessibilidade_host", lambda *a, **k: sondas.append(1) or {"acessivel": True})
    monkeypatch.setattr(oracle_dba, "consultar_alvo_sessao_diag", _proibido_k1("consultar_alvo_sessao_diag"))
    monkeypatch.setattr(oracledb, "connect", _proibido_k1("oracledb.connect"))

    with caplog.at_level(logging.WARNING, logger=oracle_dba.logger.name):
        bruto = oracle_dba.executar_kill_verificado(
            inst_id=1, sid=101, serial=202, hash_aprovado="hash-fake",
            aprovacao_expirada=lambda: False, ref_aprovacao=REF_VALIDO,
        )

    assert bruto == oracle_dba.RESULTADO_KILL_DESABILITADO
    assert sondas == [] and ambiente_fake == []
    assert list(tmp_path.iterdir()) == []
    assert "KILL BLOQUEADO NA VERIFICAÇÃO: KILL_DESABILITADO" in caplog.text


def test_k6_t2_matar_sem_gate_e_sem_credenciais_da_kill_desabilitado(monkeypatch):
    """K6-T2, D2 (assinatura de produção; mata M_K6_GATE_DEPOIS_CREDENCIAIS): sem o gate e sem ORACLE_USER_KILL,
    ORACLE_PASSWORD_KILL e ORACLE_DSN, matar_sessao_oracle devolve KILL_DESABILITADO, nunca ERRO_CONFIG; controle:
    com o gate, ERRO_CONFIG. Sem sonda e sem conexão nos dois casos."""
    monkeypatch.setattr(oracledb, "connect", _proibido_k1("oracledb.connect"))
    monkeypatch.setattr(oracle_dba, "verificar_acessibilidade_host", _proibido_k1("verificar_acessibilidade_host"))
    for nome in ("ORACLE_USER_KILL", "ORACLE_PASSWORD_KILL", "ORACLE_DSN", "OPS_KILL_PKG_VERSAO"):
        monkeypatch.delenv(nome, raising=False)

    argumentos = dict(sid=101, serial=202, inst_id=1, identidade_esperada=dict(IDENTIDADE_VALIDA), ref_aprovacao=REF_VALIDO)
    sem_gate = json.loads(matar_sessao_oracle(**argumentos))
    assert sem_gate["motivo"] == "KILL_DESABILITADO" and sem_gate["status"] == "recusado"

    monkeypatch.setenv("OPS_KILL_PKG_VERSAO", "2")
    com_gate = json.loads(matar_sessao_oracle(**argumentos))
    assert com_gate["motivo"] == "ERRO_CONFIG"


def _um_registro_k6(log):
    (reg,) = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines()]
    return reg


def test_k6_t3_sem_gate_timeout_e_sem_aprovador_seguem_a_regra_de_sempre(monkeypatch, tmp_path, ambiente_fake):
    """K6-T3 (mata R1_M3): sem o gate, a validação do aprovador e o TTL vêm antes do gate: APROVADO expirado grava
    TIMEOUT/APROVACAO_EXPIRADA e APROVADO com aprovador vazio grava REJEITADO/SEM_IDENTIFICACAO; nenhum vira
    "APROVADO" com KILL_DESABILITADO (a auditoria não é adulterada)."""
    monkeypatch.delenv("OPS_KILL_PKG_VERSAO")
    monkeypatch.setattr(oracle_dba, "executar_kill_verificado", _proibido_k1("executar_kill_verificado"))
    comum = dict(inst_id=1, sid=101, serial=202, alvo={}, hash_aprovado="hash-fake", canal="TESTE")

    log_expirado = tmp_path / "expirado.log"
    expirado = registrar_decisao_kill(
        decisao="APROVADO", aprovador="dba_teste", preparado_em="2026-11-25T11:00:00+00:00", caminho_log=log_expirado,
        agora=lambda: INSTANTE_K1, **comum,
    )
    reg = _um_registro_k6(log_expirado)
    assert expirado["decisao"] == "TIMEOUT" and expirado["motivo"] == "APROVACAO_EXPIRADA"
    assert reg["decisao"] == "TIMEOUT" and reg["motivo"] == "APROVACAO_EXPIRADA"

    log_vazio = tmp_path / "vazio.log"
    vazio = registrar_decisao_kill(
        decisao="APROVADO", aprovador="   ", preparado_em=PREPARADO_K1, caminho_log=log_vazio,
        agora=lambda: INSTANTE_K1, **comum,
    )
    reg = _um_registro_k6(log_vazio)
    assert vazio["decisao"] == "REJEITADO" and vazio["motivo"] == "SEM_IDENTIFICACAO"
    assert reg["decisao"] == "REJEITADO" and reg["motivo"] == "SEM_IDENTIFICACAO"
    for desfecho in (expirado, vazio):
        assert desfecho["motivo"] != "KILL_DESABILITADO" and desfecho["executado"] is False
    assert ambiente_fake == []


# =============================================================================
# SQL v2, parte A (docs/entregas/1.11/sqlv2/decisao_c1.md §4): estrutura do kill_session, cópia literal e fake
# =============================================================================

ARQUIVOS_SQL_V2 = [
    ROOT_DIR_TESTE / "docs" / "entregas" / "1.11" / "item6" / "ops_kill.sql",
    ROOT_DIR_TESTE / "docs" / "entregas" / "1.11" / "item6" / "ops_kill_v2_migracao_parte2.sql",
]


def _kill_session_do_body(caminho):
    sql = caminho.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    body = sql[sql.index("CREATE OR REPLACE PACKAGE BODY"):]
    p = body[body.index("PROCEDURE kill_session"):body.index("END kill_session;") + len("END kill_session;")]
    return re.sub(r"--[^\n]*", "", p)


@pytest.mark.parametrize("caminho", ARQUIVOS_SQL_V2, ids=["ops_kill", "parte2"])
def test_c1_pkg_estrutura_do_kill_session(caminho):
    """SQL v2, parte A (§4b; mata M1 a M6, M8 e M14): um só comando de encerramento (EXECUTE IMMEDIATE), depois do WHEN OTHERS do
    bloco pré-kill (ERRO_PRE_KILL) e antes do WHEN OTHERS do comando; a flag só vira TRUE dentro do bloco, antes do
    handler; o kill exige a flag; registra fica fora dos dois handlers; todo v_status é literal; -30 dá
    ALVO_AUSENTE_NO_KILL; ALVO_NAO_ENCONTRADO só no SELECT; v_type nulo recusa (A1)."""
    p = _kill_session_do_body(caminho)
    assert len(re.findall(r"EXECUTE\s+IMMEDIATE", p)) == 1 and len(re.findall(r"ALTER\s+SYSTEM", p)) == 1
    pos_exec = re.search(r"EXECUTE\s+IMMEDIATE", p).start()
    others = [m.start() for m in re.finditer(r"WHEN\s+OTHERS\s+THEN", p)]
    assert len(others) == 2 and others[0] < pos_exec < others[1]
    assert re.match(r"WHEN\s+OTHERS\s+THEN\s+v_status\s*:=\s*'ERRO_PRE_KILL'\s*;", p[others[0]:])
    verdadeiros = [m.start() for m in re.finditer(r"v_pode_encerrar\s*:=\s*TRUE\s*;", p)]
    assert len(verdadeiros) == 1 and verdadeiros[0] < others[0]
    assert re.search(r"v_pode_encerrar\s+BOOLEAN\s*:=\s*FALSE\s*;", p)
    # C7 (mata M15 a M17): a flag só recebe TRUE ou FALSE literal, e nenhum SELECT ... INTO grava v_status.
    assert set(re.findall(r"\bv_pode_encerrar\s*:=\s*([^;]+?)\s*;", p)) <= {"TRUE", "FALSE"}
    assert not re.search(r"\bINTO\b[^;]*\bv_status\b", p)
    assert re.search(r"IF\s+v_pode_encerrar\s+AND\s+v_status\s+IS\s+NULL\s+THEN\s+BEGIN\s+EXECUTE\s+IMMEDIATE", p)
    chamadas = [m.start() for m in re.finditer(r"\bregistra\s*\(", p)]
    assert len(chamadas) == 1 and chamadas[0] > others[1]
    assert re.findall(r"\bp_status\s*:=\s*([^;]+);", p) == ["v_status"]
    assert len(re.findall(r"\bv_status\s*:=", p)) == len(re.findall(r"\bv_status\s*:=\s*'[A-Z_]+'\s*;", p))
    assert re.search(r"SQLCODE\s*=\s*-30\s+THEN\s+v_status\s*:=\s*'ALVO_AUSENTE_NO_KILL'\s*;", p)
    assert len(re.findall(r"'ALVO_NAO_ENCONTRADO'", p)) == 1
    assert re.search(r"IF\s+v_type\s+IS\s+NULL\s+OR\s+v_type\s*<>\s*'USER'\s+THEN", p)


def test_c1_parte2_e_copia_literal():
    """SQL v2, parte A (§4c; guarda, mata M7): spec e body da parte 2 (o que roda no MODELO) são cópia literal dos
    do ops_kill.sql."""
    blocos = []
    for caminho in ARQUIVOS_SQL_V2:
        sql = caminho.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
        blocos.append(re.findall(r"CREATE OR REPLACE PACKAGE (?:BODY )?pkg_ops_kill AS.*?END pkg_ops_kill;\n/", sql, re.S))
    assert len(blocos[0]) == 2 and blocos[0] == blocos[1]


def test_c1_o2_contagem_da_flag_na_conferencia_dba_source():
    """SQL v2, O2 do C7 (mata M_O2_*): a parte 2 confere em DBA_SOURCE quantas linhas do body citam v_pode_encerrar,
    e o número esperado no comentário é o do body nos dois arquivos SQL."""
    sql = ARQUIVOS_SQL_V2[1].read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    esperado = re.findall(r"^-- \(1 linha: (\d+)\) Linhas do body com a flag v_pode_encerrar", sql, re.M)
    assert len(esperado) == 1
    assert re.search(r"SELECT COUNT\(\*\) AS linhas_v_pode_encerrar\s+FROM dba_source\s+WHERE owner = 'OPS_OWNER' "
                     r"AND name = 'PKG_OPS_KILL' AND type = 'PACKAGE BODY'\s+AND INSTR\(text, 'v_pode_encerrar'\) > 0;", sql)
    for caminho in ARQUIVOS_SQL_V2:
        texto = caminho.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
        corpo = re.findall(r"CREATE OR REPLACE PACKAGE BODY pkg_ops_kill AS.*?END pkg_ops_kill;\n/", texto, re.S)
        assert len(corpo) == 1
        assert sum("v_pode_encerrar" in l for l in corpo[0].split("\n")) == int(esperado[0]), caminho.name


@pytest.mark.parametrize("status", ["", None, "encerrada", "ERRO_PRE_KILL", "ALVO_AUSENTE_NO_KILL", "ERRO_ORACLE"])
def test_c1_fake_aceita_status_do_contrato_e_injecoes(status):
    """SQL v2, parte A (§4d): o fake aceita os códigos do contrato do PKG e as injeções de falha (vazio, nulo,
    minúscula)."""
    _OracleFake([], status_pkg=status)


def test_c1_fake_recusa_codigo_fora_do_contrato(monkeypatch):
    """SQL v2, parte A (§4d; mata M12 e M13): código com forma de status fora do contrato lido do SQL levanta, salvo
    com o kwarg explícito; acrescentar o código só à lista do Python não o põe no contrato."""
    with pytest.raises(AssertionError):
        _OracleFake([], status_pkg="ALVO_SAIU_ANTES_DO_KILL")
    _OracleFake([], status_pkg="ALVO_SAIU_ANTES_DO_KILL", status_fora_do_contrato=True)
    monkeypatch.setattr(oracle_dba, "RECUSAS_PKG_SEM_KILL", oracle_dba.RECUSAS_PKG_SEM_KILL + ("FANTASMA",))
    with pytest.raises(AssertionError):
        _OracleFake([], status_pkg="FANTASMA")
