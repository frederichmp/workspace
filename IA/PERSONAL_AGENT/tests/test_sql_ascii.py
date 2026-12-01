"""Testes estáticos (sem conexão) dos SQL do kill (plano 1.11-sqlv2-revisao-parte-c).

K2 (A4/D8): os SQL do pacote ficam só em ASCII. O SQL*Plus do operador lê o arquivo no charset do cliente
(cp1252 no ensaio 4.1), e os acentos chegavam corrompidos ao DBA_SOURCE (ensaio/conferencia.md, A4).
K3 (S1): a parte 2 e o rollback param (EXIT FAILURE) se spec e body não ficarem ambos VALID.
"""
import re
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


# ---- K3 (S1): falha fechada se o pacote não ficar VALID ---------------------------------------------------------

SQL_COM_S1 = ["ops_kill_v2_migracao_parte2.sql", "rollback_ops_kill_v1.sql"]

# O bloco inteiro, com a contagem dos 2 objetos VALID (P3) e o RAISE que aciona o WHENEVER SQLERROR.
BLOCO_S1 = re.compile(
    r"^DECLARE\n"
    r"  v_validos PLS_INTEGER;\n"
    r"BEGIN\n"
    r"  SELECT COUNT\(\*\) INTO v_validos FROM dba_objects\n"
    r"   WHERE owner = 'OPS_OWNER' AND object_name = 'PKG_OPS_KILL'\n"
    r"     AND object_type IN \('PACKAGE', 'PACKAGE BODY'\) AND status = 'VALID';\n"
    r"  IF v_validos <> 2 THEN\n"
    r"    RAISE_APPLICATION_ERROR\(-20001, '[^'\n]+'\);\n"
    r"  END IF;\n"
    r"END;\n"
    r"/\n",
    re.M,
)


def _texto(nome):
    return (_ITEM6 / nome).read_bytes().decode("ascii").replace("\r\n", "\n")


@pytest.mark.parametrize("nome", SQL_COM_S1)
def test_k3_bloco_s1_presente_e_no_lugar(nome):
    """K3 (S1): um só bloco, depois do SHOW ERRORS do body e antes da primeira conferência pós-compilação."""
    sql = _texto(nome)
    blocos = list(BLOCO_S1.finditer(sql))
    assert len(blocos) == 1, f"{nome}: {len(blocos)} blocos S1"
    pos = blocos[0].start()
    show = sql.index("SHOW ERRORS PACKAGE BODY pkg_ops_kill")
    conferencia = sql.index("SELECT name, type, line, text FROM dba_errors")
    assert show < pos < conferencia, nome
    # Fora do pacote: o último END pkg_ops_kill; vem antes do bloco.
    assert sql.rindex("END pkg_ops_kill;") < pos, nome


@pytest.mark.parametrize("nome", SQL_COM_S1)
def test_k3_whenever_sqlerror_exit_ativo_no_bloco(nome):
    """K3 (S1): o RAISE do bloco só encerra o script se o WHENEVER SQLERROR EXIT FAILURE estiver ativo antes dele."""
    sql = _texto(nome)
    pos = BLOCO_S1.search(sql).start()
    diretivas = re.findall(r"^WHENEVER SQLERROR (\w+)", sql[:pos], re.M | re.I)
    assert diretivas, f"{nome}: sem WHENEVER SQLERROR antes do bloco"
    assert diretivas[-1].upper() == "EXIT", f"{nome}: última diretiva antes do bloco: {diretivas[-1]}"
    assert re.search(r"^WHENEVER SQLERROR EXIT FAILURE", sql[:pos], re.M), nome


@pytest.mark.parametrize("nome", SQL_COM_S1)
def test_k3_bloco_s1_so_leitura(nome):
    """K3 (S1): o bloco não grava nem muda nada no banco (sem DML, DDL, grant nem SQL dinâmico)."""
    bloco = BLOCO_S1.search(_texto(nome)).group(0).upper()
    proibidos = ["INSERT", "UPDATE", "DELETE", "MERGE", "CREATE", "DROP", "GRANT", "REVOKE", "EXECUTE", "COMMIT",
                 "TRUNCATE", "ALTER"]
    achados = [p for p in proibidos if re.search(rf"\b{p}\b", bloco)]
    assert achados == [], f"{nome}: {achados}"
