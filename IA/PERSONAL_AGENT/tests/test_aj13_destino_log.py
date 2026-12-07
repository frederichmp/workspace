"""AJ13 (plano 1.11-aj13-b7): ponto de diagnóstico do destino do kill_approval.log.

`descrever_destino_log_aprovacao` diz o caminho que o próximo registro de aprovação usaria (o mesmo de
`_caminho_log_efetivo(None)`) e de onde ele vem, na mesma precedência da gravação: gancho de teste,
AGENTDBA_LOG_DIR não vazio, padrão do código (C002, AJ1). Só leitura. A ordem em relação à carga do .env nas
duas entradas é provada em `tests/test_carga_env_entrada.py` (C002, AJ2).
"""
from pathlib import Path

import pytest

from src.tools import oracle_dba
from tests.test_fluxo_web import montar_web, snapshot_logs_reais  # noqa: F401  (fixtures do harness Web)

_PREFIXO = "Log de aprovação de kill: "


def _texto(caminho, origem, existe):
    return f"{_PREFIXO}{caminho} (origem: {origem}; arquivo existe: {existe})"


def test_aj13_origem_agentdba_log_dir(monkeypatch, tmp_path):
    pasta = tmp_path / "log_aj13"
    monkeypatch.setattr(oracle_dba, "CAMINHO_LOG_APROVACAO_PADRAO", None)
    monkeypatch.setenv("AGENTDBA_LOG_DIR", str(pasta))
    esperado = pasta / "kill_approval.log"
    assert oracle_dba._caminho_log_efetivo(None) == esperado
    assert oracle_dba.descrever_destino_log_aprovacao() == _texto(esperado, "AGENTDBA_LOG_DIR", "não")
    assert not pasta.exists(), "a função criou a pasta"


@pytest.mark.parametrize("valor", [None, ""], ids=["ausente", "vazia"])
def test_aj13_origem_padrao_do_codigo(monkeypatch, valor):
    monkeypatch.setattr(oracle_dba, "CAMINHO_LOG_APROVACAO_PADRAO", None)
    if valor is None:
        monkeypatch.delenv("AGENTDBA_LOG_DIR", raising=False)
    else:
        monkeypatch.setenv("AGENTDBA_LOG_DIR", valor)
    esperado = Path(r"C:\AgentDBA\logs") / "kill_approval.log"
    assert oracle_dba._caminho_log_efetivo(None) == esperado
    texto = oracle_dba.descrever_destino_log_aprovacao()
    assert texto.startswith(f"{_PREFIXO}{esperado} (origem: padrao do codigo; arquivo existe: "), texto
    assert texto.endswith(("sim)", "não)")), texto


def test_aj13_gancho_vence_o_ambiente(monkeypatch, tmp_path):
    """C002, AJ1: com o gancho e AGENTDBA_LOG_DIR definidos, vale o gancho, como em _caminho_log_efetivo."""
    gancho = tmp_path / "gancho" / "kill_approval_gancho.log"
    monkeypatch.setenv("AGENTDBA_LOG_DIR", str(tmp_path / "do_ambiente"))
    monkeypatch.setattr(oracle_dba, "CAMINHO_LOG_APROVACAO_PADRAO", gancho)
    assert oracle_dba._caminho_log_efetivo(None) == gancho
    assert oracle_dba.descrever_destino_log_aprovacao() == _texto(gancho, "gancho de teste", "não")
    assert not gancho.parent.exists() and not (tmp_path / "do_ambiente").exists()


def test_aj13_existe_sim_e_texto_sem_outros_valores(monkeypatch, tmp_path):
    pasta = tmp_path / "log_existe"
    pasta.mkdir()
    (pasta / "kill_approval.log").write_text("", encoding="utf-8")
    monkeypatch.setattr(oracle_dba, "CAMINHO_LOG_APROVACAO_PADRAO", None)
    monkeypatch.setenv("AGENTDBA_LOG_DIR", str(pasta))
    monkeypatch.setenv("SEGREDO_FICTICIO_AJ13", "valor_unico_aj13_funcao")
    texto = oracle_dba.descrever_destino_log_aprovacao()
    assert texto == _texto(pasta / "kill_approval.log", "AGENTDBA_LOG_DIR", "sim")
    assert "valor_unico_aj13_funcao" not in texto


def test_aj13_web_barra_lateral_mostra_o_destino(montar_web):
    """A barra lateral mostra 1 caption com o destino; no harness Web vale o gancho (origem gancho de teste)."""
    amb = montar_web([])
    amb.at.run()
    assert not amb.at.exception, [str(e.value) for e in amb.at.exception]
    captions = [c.value for c in amb.at.sidebar.caption if c.value.startswith(_PREFIXO)]
    assert captions == [_texto(amb.log_aprovacao, "gancho de teste", "não")], captions
