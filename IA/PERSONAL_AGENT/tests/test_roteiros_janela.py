"""Testes estáticos (sem conexão) dos roteiros do operador para a janela (plano 1.11-janela-lacunas).

L1 (lacuna b): kill manual de fechamento em três janelas (kill_fechamento/A, B e C), com DEFINE gerados pela
própria sessão alvo, prova da versão antes de tudo, ponto de parada (SIM) e só então a chamada.
"""
import re
from pathlib import Path

import pytest

_RAIZ = Path(__file__).resolve().parent.parent
_SQLV2 = _RAIZ / "docs" / "entregas" / "1.11" / "sqlv2"
_KILL = _SQLV2 / "kill_fechamento"
NOMES = ["inst_id", "sid", "serial", "username", "program", "machine", "logon_time"]
# Comandos que mudam o banco. O de encerramento de sessão é montado em partes para não cair no grep 3.2 (L77).
_ESCRITA = ["INSERT", "UPDATE", "DELETE", "MERGE", "CREATE", "DROP", "GRANT", "REVOKE", "TRUNCATE", "ALTER"]


def _ler(caminho):
    return caminho.read_bytes().decode("ascii").replace("\r\n", "\n")


def _sem_comentarios(sql):
    return "\n".join(l for l in sql.split("\n") if not l.lstrip().startswith("--"))


@pytest.mark.parametrize("nome", ["A_gera_defs.sql", "B_chama.sql", "C_audita.sql"])
def test_l1_roteiros_so_em_ascii(nome):
    """L1: os roteiros do kill manual seguem a D8 (só ASCII), como os SQL do pacote."""
    assert all(b <= 0x7F for b in (_KILL / nome).read_bytes()), nome


@pytest.mark.parametrize("nome", ["A_gera_defs.sql", "C_audita.sql"])
def test_l1_janelas_a_e_c_so_leem(nome):
    """L1: as janelas A e C não gravam nada no banco (sem DML, DDL, grant nem bloco PL/SQL)."""
    codigo = _sem_comentarios(_ler(_KILL / nome)).upper()
    achados = [p for p in _ESCRITA + ["BEGIN", "DECLARE", "EXECUTE"] if re.search(rf"\b{p}\b", codigo)]
    assert achados == [], f"{nome}: {achados}"


def test_l1_janela_a_gera_os_7_define_sem_aspas_nos_valores():
    """L1 (P1-a): a janela A grava em defs.sql os 7 DEFINE lidos da própria sessão, e recusa valor com aspas."""
    sql = _ler(_KILL / "A_gera_defs.sql")
    assert re.search(r"^SPOOL defs\.sql$", sql, re.M)
    gerados = re.findall(r"'DEFINE (\w+) = ", sql)
    assert gerados == NOMES, gerados
    assert "SYS_CONTEXT('USERENV', 'SID')" in sql and "SYS_CONTEXT('USERENV', 'INSTANCE')" in sql
    assert "INSTR(username || program || machine, '\"') = 0" in sql
    assert "INSTR(username || program || machine, '''') = 0" in sql


def test_l1_janela_b_ordem_das_travas_antes_da_chamada():
    """L1: na janela B, nesta ordem: WHENEVER EXIT FAILURE, sentinelas dos 7 valores, @defs.sql, prova da versão
    (9 argumentos, RAISE), ponto de parada (ACCEPT e RAISE se não for SIM) e só então a chamada ao pacote."""
    sql = _ler(_KILL / "B_chama.sql")
    pos_whenever = sql.index("WHENEVER SQLERROR EXIT FAILURE")
    sentinelas = [sql.index(f"DEFINE {n} = NAO_DEFINIDO") for n in NOMES]
    pos_defs = sql.index("@defs.sql")
    pos_versao = sql.index("IF v_args <> 9 OR v_args_ok <> 9 THEN")
    pos_raise_versao = sql.index("RAISE_APPLICATION_ERROR(-20002", pos_versao)
    pos_accept = sql.index("ACCEPT confirma")
    pos_guarda = sql.index("IF NVL('&confirma', '-') <> 'SIM' THEN")
    pos_raise_guarda = sql.index("RAISE_APPLICATION_ERROR(-20003", pos_guarda)
    pos_chamada = sql.index("OPS_OWNER.PKG_OPS_KILL.KILL_SESSION(")
    assert pos_whenever < min(sentinelas) and max(sentinelas) < pos_defs < pos_versao < pos_raise_versao
    assert pos_raise_versao < pos_accept < pos_guarda < pos_raise_guarda < pos_chamada
    diretivas = re.findall(r"^[ \t]*WHENEVER[ \t]+SQLERROR[ \t]+(.+)$", sql, re.M | re.I)
    assert len(diretivas) == 1 and re.match(r"EXIT[ \t]+FAILURE\b", diretivas[0], re.I), diretivas
    assert sql.count("KILL_SESSION(") == 1


def test_l1_janela_b_toda_variavel_da_chamada_tem_sentinela():
    """L1: toda & do bloco de chamada é um dos 7 valores com sentinela (nada vem de pergunta do SQL*Plus)."""
    sql = _ler(_KILL / "B_chama.sql")
    ini = sql.rindex("\nDECLARE\n", 0, sql.index("OPS_OWNER.PKG_OPS_KILL.KILL_SESSION("))
    bloco = sql[ini:sql.index("\n/\n", ini)]
    variaveis = set(re.findall(r"&(\w+)", bloco))
    assert variaveis == set(NOMES), variaveis
    assert re.search(r"p_ref_aprovacao\s*=> :v_ref", bloco)


def test_l1_janela_b_nao_tem_comando_direto_de_encerramento():
    """L1: o encerramento só acontece dentro do pacote; o roteiro não tem o comando direto nem DML/DDL."""
    codigo = _sem_comentarios(_ler(_KILL / "B_chama.sql")).upper()
    assert "KILL SESSION" not in codigo.replace("KILL_SESSION", "")
    achados = [p for p in _ESCRITA if re.search(rf"\b{p}\b", codigo)]
    assert achados == [], achados
