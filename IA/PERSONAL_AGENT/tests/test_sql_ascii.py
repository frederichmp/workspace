"""Testes estáticos (sem conexão) dos SQL do kill (plano 1.11-sqlv2-revisao-parte-c).

K2 (A4/D8): os SQL do pacote ficam só em ASCII. O SQL*Plus do operador lê o arquivo no charset do cliente
(cp1252 no ensaio 4.1), e os acentos chegavam corrompidos ao DBA_SOURCE (ensaio/conferencia.md, A4).
"""
from pathlib import Path

import pytest

_RAIZ = Path(__file__).resolve().parent.parent
_ITEM6 = _RAIZ / "docs" / "entregas" / "1.11" / "item6"

# Os arquivos que o plano nomeia: o glob não pode encolher sem o teste perceber.
SQL_NOMEADOS = {
    "db/ops_kill.sql",
    "docs/entregas/1.11/item6/ops_kill.sql",
    "docs/entregas/1.11/item6/ops_kill_v2_migracao_parte1.sql",
    "docs/entregas/1.11/item6/ops_kill_v2_migracao_parte2.sql",
    "docs/entregas/1.11/item6/rollback_ops_kill_v1.sql",
    "docs/entregas/1.11/item6/backup_instalado_v1.sql",
}


def _sql_cobertos():
    arquivos = sorted((_RAIZ / "db").glob("*.sql")) + sorted(_ITEM6.glob("*.sql"))
    return [p.relative_to(_RAIZ).as_posix() for p in arquivos]


def test_k2_glob_cobre_os_sql_nomeados():
    """K2: o conjunto varrido contém todos os SQL do plano (o teste de ASCII não passa no vazio)."""
    cobertos = set(_sql_cobertos())
    assert SQL_NOMEADOS <= cobertos, f"faltam: {sorted(SQL_NOMEADOS - cobertos)}"


@pytest.mark.parametrize("rel", _sql_cobertos())
def test_k2_sql_do_kill_so_em_ascii(rel):
    """K2 (A4/D8): nenhum byte acima de 0x7F em db/*.sql nem em docs/entregas/1.11/item6/*.sql."""
    dados = (_RAIZ / rel).read_bytes()
    assert dados, f"{rel} vazio"
    fora = [(dados.count(b"\n", 0, i) + 1, hex(b)) for i, b in enumerate(dados) if b > 0x7F]
    assert fora == [], f"{rel}: bytes fora do ASCII (linha, byte): {fora[:10]}"
