"""Testes sem conexão de tools/comparar_sql_tokens.py (plano 1.11-sqlv2-revisao-parte-c, K1)."""
import importlib.util
from pathlib import Path

import pytest

_RAIZ = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("comparar_sql_tokens", _RAIZ / "tools" / "comparar_sql_tokens.py")
cst = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cst)

ITEM6 = _RAIZ / "docs" / "entregas" / "1.11" / "item6"


def _rodar(tmp_path, a, b, *opcoes, binario=False):
    pa, pb = tmp_path / "a.sql", tmp_path / "b.sql"
    if binario:
        pa.write_bytes(a)
        pb.write_bytes(b)
    else:
        pa.write_bytes(a.encode("utf-8"))
        pb.write_bytes(b.encode("utf-8"))
    return cst.main([*opcoes, str(pa), str(pb)])


# ---- o que some -----------------------------------------------------------------------------------------------

def test_comentario_com_acento_igual_a_sem_acento(tmp_path):
    a = "-- Usuários que esta rotina não derruba — v1\nSELECT 1 FROM dual; -- índice\n"
    b = "-- Usuarios que esta rotina nao derruba - v1\nSELECT 1 FROM dual; -- indice\n"
    assert _rodar(tmp_path, a, b) == cst.IGUAIS


def test_espacos_e_fim_de_linha_nao_contam(tmp_path):
    assert _rodar(tmp_path, "v_x  :=  1 ;\r\n\tEND;", "v_x:=1;\nEND;") == cst.IGUAIS


def test_palavras_separadas_por_espaco_continuam_separadas(tmp_path):
    assert _rodar(tmp_path, "END pkg;", "ENDpkg;") == cst.DIFERENTES


def test_comentario_de_bloco_some_e_dica_fica(tmp_path):
    assert _rodar(tmp_path, "SELECT /* nota */ 1 FROM dual;", "SELECT 1 FROM dual;") == cst.IGUAIS
    assert _rodar(tmp_path, "SELECT /*+ INDEX(t) */ 1 FROM dual;", "SELECT 1 FROM dual;") == cst.DIFERENTES


def test_rem_e_prompt_ficam_exatos(tmp_path):
    """C7 (P2): a linha REM deixou de sumir. Expectativa mudada de propósito: uma linha `rem := 1;` dentro de
    PL/SQL é código, e descartá-la escondia mudança. Agora REM conta como lexema exato (falso alarme seguro)."""
    assert _rodar(tmp_path, "REM nota\nSELECT 1 FROM dual;", "SELECT 1 FROM dual;") == cst.DIFERENTES
    assert _rodar(tmp_path, "REM nota\nSELECT 1 FROM dual;", "REM nota\nSELECT 1 FROM dual;") == cst.IGUAIS
    assert _rodar(tmp_path, "PROMPT Conferência\n", "PROMPT Conferencia\n") == cst.DIFERENTES


@pytest.mark.parametrize("comando", ["REM", "REMARK", "PROMPT", "PRO"])
def test_linha_sqlplus_conta_inteira_mesmo_com_traco_ou_apostrofo(tmp_path, comando):
    """C7: a linha REM/PROMPT é um lexema só; `--` e apóstrofo no texto dela não viram comentário nem literal."""
    assert _rodar(tmp_path, f"{comando} a -- x\n", f"{comando} a -- y\n") == cst.DIFERENTES
    assert _rodar(tmp_path, f"{comando} it's\n", f"{comando} it's\n") == cst.IGUAIS


def test_linha_rem_dentro_de_plsql_nao_some(tmp_path):
    """C7 (P2): `rem` como variável no começo da linha não pode esconder a mudança do valor."""
    assert _rodar(tmp_path, "BEGIN\nrem := 1;\nEND;\n/", "BEGIN\nrem := 2;\nEND;\n/") == cst.DIFERENTES


# ---- o que fica exato -----------------------------------------------------------------------------------------

@pytest.mark.parametrize(
    "b",
    ["v := 'ENCERRADA';", "v := 'encerrada';", "v := 'ENCERRADA ';", "v := 'ENCERRADO';", "v := q;"],
    ids=["igual", "caixa", "espaco_interno", "letra", "codigo"],
)
def test_literal_e_comparado_exato(tmp_path, b):
    esperado = cst.IGUAIS if b == "v := 'ENCERRADA';" else cst.DIFERENTES
    assert _rodar(tmp_path, "v := 'ENCERRADA';", b) == esperado


def test_traco_duplo_dentro_de_literal_nao_e_comentario(tmp_path):
    toks = cst.tokens_sql("SELECT '--x' FROM dual;")
    assert ("literal", "'--x'") in toks and ("palavra", "dual") in toks
    assert _rodar(tmp_path, "SELECT '--x' FROM dual;", "SELECT '--y' FROM dual;") == cst.DIFERENTES


def test_aspas_duplicadas_ficam_dentro_do_literal(tmp_path):
    toks = cst.tokens_sql("v := 'it''s -- ok'; w := 1;")
    assert ("literal", "'it''s -- ok'") in toks
    assert ("palavra", "w") in toks
    assert _rodar(tmp_path, "v := 'it''s'; w := 1;", "v := 'it''s'; w := 2;") == cst.DIFERENTES


def test_identificador_entre_aspas_e_exato(tmp_path):
    assert _rodar(tmp_path, 'SELECT "Col" FROM t;', 'SELECT "COL" FROM t;') == cst.DIFERENTES


def test_token_a_mais_no_fim_e_diferenca(tmp_path):
    assert _rodar(tmp_path, "SELECT 1 FROM dual;", "SELECT 1 FROM dual; /") == cst.DIFERENTES


# ---- falha fechada --------------------------------------------------------------------------------------------

@pytest.mark.parametrize(
    "texto",
    ["v := 'sem fim;", 'SELECT "sem fim FROM t;', "SELECT 1 /* sem fim", "v := q'[x]';", "v := Q'[x]';",
     "x := nq'[it's -- ]'; y := 1;", "x := NQ'[x]';"],
    ids=["literal", "identificador", "bloco", "q_quote", "q_maiusculo", "nq_quote", "nq_maiusculo"],
)
def test_entrada_insegura_da_erro(tmp_path, texto):
    assert _rodar(tmp_path, texto, "SELECT 1 FROM dual;") == cst.ERRO


def test_arquivo_que_nao_e_utf8_da_erro(tmp_path):
    assert _rodar(tmp_path, "-- Usu\xe1rio\n".encode("cp1252"), b"-- Usuario\n", binario=True) == cst.ERRO


def test_metadata_sem_blocos_da_erro(tmp_path):
    assert _rodar(tmp_path, "SELECT 1 FROM dual;", "SELECT 1 FROM dual;", "--metadata") == cst.ERRO


def test_blocos_pkg_sem_pacote_da_erro(tmp_path):
    assert _rodar(tmp_path, "SELECT 1 FROM dual;", "SELECT 1 FROM dual;", "--blocos-pkg") == cst.ERRO


# ---- blocos de pacote e cabeçalho do DBMS_METADATA ------------------------------------------------------------

# Cabeçalho na forma do backup do ensaio 4.1 (ensaio/p2_backup_dbms_metadata.sql) e na forma do rollback.
_SPEC_METADATA = 'CREATE OR REPLACE EDITIONABLE PACKAGE "OPS_OWNER"."PKG_OPS_KILL" AS\n  PROCEDURE p (x IN NUMBER);\nEND pkg_ops_kill;\n/\n'
_SPEC_FONTE = "SET ECHO ON\nCREATE OR REPLACE PACKAGE pkg_ops_kill AS\n  PROCEDURE p (x IN NUMBER);\nEND pkg_ops_kill;\n/\n"


def test_metadata_normaliza_so_o_cabecalho(tmp_path):
    assert _rodar(tmp_path, _SPEC_METADATA, _SPEC_FONTE, "--blocos-pkg", "--metadata") == cst.IGUAIS
    assert _rodar(tmp_path, _SPEC_METADATA, _SPEC_FONTE, "--blocos-pkg") == cst.DIFERENTES
    corpo_mudado = _SPEC_FONTE.replace("x IN NUMBER", "X IN NUMBER")
    assert _rodar(tmp_path, _SPEC_METADATA, corpo_mudado, "--blocos-pkg", "--metadata") == cst.DIFERENTES


def test_metadata_recusa_dono_diferente_de_ops_owner(tmp_path):
    """C7 (P5): o --metadata não pode apagar o dono quando ele não é OPS_OWNER."""
    outro = _SPEC_METADATA.replace('"OPS_OWNER"', '"STARTUPADMIN"')
    assert _rodar(tmp_path, outro, _SPEC_FONTE, "--blocos-pkg", "--metadata") == cst.ERRO
    sem_aspas = _SPEC_METADATA.replace('"OPS_OWNER"."PKG_OPS_KILL"', "ops_owner.pkg_ops_kill")
    assert _rodar(tmp_path, sem_aspas, _SPEC_FONTE, "--blocos-pkg", "--metadata") == cst.IGUAIS


def test_metadata_nome_entre_aspas_e_exato(tmp_path):
    """C7 (P5b): "pkg_ops_kill" entre aspas é outro objeto que pkg_ops_kill (que o Oracle guarda em maiúsculas)."""
    minusculo = _SPEC_METADATA.replace('"PKG_OPS_KILL"', '"pkg_ops_kill"')
    assert _rodar(tmp_path, minusculo, _SPEC_FONTE, "--blocos-pkg", "--metadata") == cst.DIFERENTES


def test_blocos_pkg_ignora_o_que_esta_fora_do_pacote(tmp_path):
    fora = "SELECT 1 FROM dual;\n" + _SPEC_FONTE + "SELECT 2 FROM dual;\n"
    assert _rodar(tmp_path, fora, _SPEC_FONTE, "--blocos-pkg") == cst.IGUAIS
    assert _rodar(tmp_path, fora, _SPEC_FONTE) == cst.DIFERENTES


def test_bloco_sem_end_do_pacote_da_erro(tmp_path):
    assert _rodar(tmp_path, "CREATE OR REPLACE PACKAGE pkg AS\n PROCEDURE p;\nEND outro;\n", _SPEC_FONTE, "--blocos-pkg") == cst.ERRO


# ---- controle com os arquivos reais (F4 do plano) ----------------------------------------------------------------

@pytest.mark.parametrize(
    "a, b, opcoes, esperado",
    [
        (ITEM6 / "ops_kill.sql", ITEM6 / "ops_kill.sql", [], cst.IGUAIS),
        (ITEM6 / "ops_kill.sql", ITEM6 / "ops_kill_v2_migracao_parte2.sql", ["--blocos-pkg"], cst.IGUAIS),
        # J1 (plano 1.11-v2-db-e-janela): db/ops_kill.sql passou a ser o v2. A referência do v1 é o backup do
        # pacote instalado (DBMS_METADATA), comparado ao rollback com --metadata; o v2 × v1 continua DIFERENTE.
        (ITEM6 / "backup_instalado_v1.sql", ITEM6 / "rollback_ops_kill_v1.sql", ["--blocos-pkg", "--metadata"], cst.IGUAIS),
        (ITEM6 / "ops_kill.sql", ITEM6 / "rollback_ops_kill_v1.sql", ["--blocos-pkg"], cst.DIFERENTES),
        (_RAIZ / "db" / "ops_kill.sql", ITEM6 / "ops_kill.sql", [], cst.IGUAIS),
    ],
    ids=["v2_consigo", "v2_x_parte2", "v1_backup_x_rollback", "v2_x_v1", "db_x_v2_aprovado"],
)
def test_arquivos_reais(a, b, opcoes, esperado):
    assert cst.main([*opcoes, str(a), str(b)]) == esperado
