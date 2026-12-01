"""Testes estáticos (sem conexão) dos SQL do kill (plano 1.11-sqlv2-revisao-parte-c).

K2 (A4/D8): os SQL do pacote ficam só em ASCII. O SQL*Plus do operador lê o arquivo no charset do cliente
(cp1252 no ensaio 4.1), e os acentos chegavam corrompidos ao DBA_SOURCE (ensaio/conferencia.md, A4).
K3 (S1): a parte 2 e o rollback param (EXIT FAILURE) se spec e body não ficarem ambos VALID.
"""
import importlib.util
import re
from pathlib import Path

import pytest

_RAIZ = Path(__file__).resolve().parent.parent
_ITEM6 = _RAIZ / "docs" / "entregas" / "1.11" / "item6"

_spec = importlib.util.spec_from_file_location("comparar_sql_tokens", _RAIZ / "tools" / "comparar_sql_tokens.py")
cst = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cst)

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


def _fora_do_ascii(dados):
    """[(linha, byte)] de cada byte acima de 0x7F."""
    return [(dados.count(b"\n", 0, i) + 1, hex(b)) for i, b in enumerate(dados) if b > 0x7F]


def test_k2_detector_pega_bytes_fora_do_ascii():
    """C7 (mutante "> 0xFF" que faltava): o detector acusa bytes UTF-8 de acento e o primeiro byte acima de 0x7F."""
    assert _fora_do_ascii("-- Usuário".encode("utf-8")) == [(1, "0xc3"), (1, "0xa1")]
    assert _fora_do_ascii(b"a\n\x80") == [(2, "0x80")]
    assert _fora_do_ascii(b"abc\x7f") == []


@pytest.mark.parametrize("rel", _sql_cobertos())
def test_k2_sql_do_kill_so_em_ascii(rel):
    """K2 (A4/D8): nenhum byte acima de 0x7F em db/*.sql nem em docs/entregas/1.11/item6/*.sql."""
    dados = (_RAIZ / rel).read_bytes()
    assert dados, f"{rel} vazio"
    fora = _fora_do_ascii(dados)
    assert fora == [], f"{rel}: bytes fora do ASCII (linha, byte): {fora[:10]}"


# ---- K3 (S1): falha fechada se o pacote não ficar VALID ---------------------------------------------------------

# Arquivo -> número de argumentos de KILL_SESSION na versão que ele instala (v2: 9; v1: 4).
ARGS_POR_SQL = {"ops_kill_v2_migracao_parte2.sql": 9, "rollback_ops_kill_v1.sql": 4}
SQL_COM_S1 = list(ARGS_POR_SQL)


def _bloco_s1(n):
    """O bloco inteiro: SYS.DBA_OBJECTS com 2 objetos VALID (P3, R2) e SYS.DBA_ARGUMENTS com a assinatura da versão
    (R1: n argumentos de nível 0, sem sobrecarga e sem DEFAULT), e o RAISE que aciona o WHENEVER SQLERROR."""
    return re.compile(
        r"^DECLARE\n"
        r"  v_validos PLS_INTEGER;\n"
        r"  v_args    PLS_INTEGER;\n"
        r"  v_args_ok PLS_INTEGER;\n"
        r"BEGIN\n"
        r"  SELECT COUNT\(\*\) INTO v_validos FROM sys\.dba_objects\n"
        r"   WHERE owner = 'OPS_OWNER' AND object_name = 'PKG_OPS_KILL'\n"
        r"     AND object_type IN \('PACKAGE', 'PACKAGE BODY'\) AND status = 'VALID';\n"
        r"  SELECT COUNT\(\*\), COUNT\(CASE WHEN overload IS NULL AND defaulted = 'N' THEN 1 END\)\n"
        r"    INTO v_args, v_args_ok FROM sys\.dba_arguments\n"
        r"   WHERE owner = 'OPS_OWNER' AND package_name = 'PKG_OPS_KILL' AND object_name = 'KILL_SESSION'\n"
        r"     AND data_level = 0;\n"
        rf"  IF v_validos <> 2 OR v_args <> {n} OR v_args_ok <> {n} THEN\n"
        r"    RAISE_APPLICATION_ERROR\(-20001, '[^'\n]+'\);\n"
        r"  END IF;\n"
        r"END;\n"
        r"/\n",
        re.M,
    )


def _bloco_do(nome):
    return _bloco_s1(ARGS_POR_SQL[nome])


def _texto(nome):
    return (_ITEM6 / nome).read_bytes().decode("ascii").replace("\r\n", "\n")


def test_k3b_numero_de_argumentos_bate_com_o_pacote_do_arquivo():
    """K3b (R1): o n do S1 é o número de formais do KILL_SESSION que o próprio arquivo cria."""
    for nome, n in ARGS_POR_SQL.items():
        sql = _texto(nome)
        spec = re.search(r"CREATE OR REPLACE PACKAGE pkg_ops_kill AS.*?END pkg_ops_kill;", sql, re.S).group(0)
        assinatura = re.search(r"PROCEDURE kill_session\s*\((.*?)\);", spec, re.S).group(1)
        formais = re.findall(r"^\s*(p_\w+)\s+(?:IN|OUT)\b", assinatura, re.M)
        assert len(formais) == n, f"{nome}: {formais}"


@pytest.mark.parametrize("nome", SQL_COM_S1)
def test_k3_bloco_s1_presente_e_no_lugar(nome):
    """K3 (S1): um só bloco, depois do SHOW ERRORS do body e antes da primeira conferência pós-compilação."""
    sql = _texto(nome)
    blocos = list(_bloco_do(nome).finditer(sql))
    assert len(blocos) == 1, f"{nome}: {len(blocos)} blocos S1"
    pos = blocos[0].start()
    show = sql.index("SHOW ERRORS PACKAGE BODY pkg_ops_kill")
    conferencia = sql.index("SELECT name, type, line, text FROM dba_errors")
    assert show < pos < conferencia, nome
    # Fora do pacote: o último END pkg_ops_kill; vem antes do bloco.
    assert sql.rindex("END pkg_ops_kill;") < pos, nome


@pytest.mark.parametrize("nome", SQL_COM_S1)
def test_k3_whenever_sqlerror_exit_ativo_no_bloco(nome):
    """K3 (S1): o RAISE do bloco só encerra o script se o WHENEVER SQLERROR EXIT FAILURE estiver ativo antes dele.
    C7: vale a ÚLTIMA diretiva antes do bloco, com recuo ou sem, e ela tem de ser EXIT FAILURE (EXIT SUCCESS,
    EXIT 0 e CONTINUE deixam o script seguir com código 0 ou sem parar)."""
    sql = _texto(nome)
    pos = _bloco_do(nome).search(sql).start()
    diretivas = re.findall(r"^[ \t]*WHENEVER[ \t]+SQLERROR[ \t]+(.+)$", sql[:pos], re.M | re.I)
    assert diretivas, f"{nome}: sem WHENEVER SQLERROR antes do bloco"
    assert re.match(r"EXIT[ \t]+FAILURE\b", diretivas[-1], re.I), f"{nome}: última diretiva: {diretivas[-1]}"


@pytest.mark.parametrize("nome", SQL_COM_S1)
def test_k3_bloco_s1_ativo_fora_de_comentario(nome):
    """C7: o bloco tem de ser código, não texto dentro de /* */. Os lexemas dele (comentários fora) aparecem uma
    vez, contíguos, nos lexemas do arquivo."""
    sql = _texto(nome)
    lex_bloco = cst.tokens_sql(_bloco_do(nome).search(sql).group(0))
    lex_sql = cst.tokens_sql(sql)
    n = len(lex_bloco)
    ocorrencias = [i for i in range(len(lex_sql) - n + 1) if lex_sql[i:i + n] == lex_bloco]
    assert len(ocorrencias) == 1, f"{nome}: bloco S1 ativo {len(ocorrencias)} vez(es)"


def test_k4_passo1_compara_backup_por_lexemas():
    """K4 (S2): o PASSO 1 da parte 1 manda comparar o backup com o rollback pela ferramenta de lexemas, com as duas
    opções, e parar em DIFERENTES ou ERRO. A ferramenta citada existe."""
    sql = _texto("ops_kill_v2_migracao_parte1.sql")
    passo1 = sql[sql.index("-- PASSO 1 "):sql.index("-- PASSO 2 ")]
    comando = re.search(
        r"^--\s+python -I tools/comparar_sql_tokens\.py (.+?) <spool do PASSO 1> "
        r"docs/entregas/1\.11/item6/rollback_ops_kill_v1\.sql$", passo1, re.M)
    assert comando, "PASSO 1 sem o comando de comparação por lexemas"
    assert set(comando.group(1).split()) == {"--blocos-pkg", "--metadata"}, comando.group(1)
    assert re.search(r"^-- Esperado: IGUAIS \(codigo 0\)\. DIFERENTES \(1\) ou ERRO \(2\): PARAR\.$", passo1, re.M)
    assert "ignorando espacos" not in passo1.lower()
    assert (_RAIZ / "tools" / "comparar_sql_tokens.py").is_file()


# Parte C (pendência 1 da implantacao.md §6), aprovada pelo responsável em 2026-12-01 por este sha256.
SHA256_V2_APROVADO = "886e02537442b1a73fe25aa569e1e0a0e24447f05f66bd38c90556cdec9b5f6f"


def test_j1_db_ops_kill_e_o_v2_aprovado_byte_a_byte():
    """J1 do plano 1.11-v2-db-e-janela (P1-a): db/ops_kill.sql é cópia byte a byte do item6/ops_kill.sql, e esse é o
    texto aprovado na parte C (sha256). Mudar qualquer byte de um dos dois exige nova aprovação."""
    import hashlib

    db = (_RAIZ / "db" / "ops_kill.sql").read_bytes()
    aprovado = (_ITEM6 / "ops_kill.sql").read_bytes()
    assert hashlib.sha256(aprovado).hexdigest() == SHA256_V2_APROVADO, "item6/ops_kill.sql não é o texto aprovado"
    assert db == aprovado, "db/ops_kill.sql difere do v2 aprovado"


_ROTEIRO_JANELA = _RAIZ / "docs" / "entregas" / "1.11" / "sqlv2" / "roteiro_janela.md"


def test_c7_roteiro_janela_nao_omite_a_conta_mut():
    """C7 do plano 1.11-v2-db-e-janela (A1): a linha do roteiro que resume o EXECUTE ANY PROCEDURE efetivo cita o
    STARTUPADMIN como conta MUT e o risco aceito na decisão 4, e não diz "nenhuma conta de aplicação"."""
    texto = _ROTEIRO_JANELA.read_bytes().decode("utf-8")
    linhas = [l for l in texto.splitlines() if "EXECUTE ANY PROCEDURE" in l]
    assert linhas, "roteiro sem a linha do EXECUTE ANY PROCEDURE"
    assert "nenhuma conta de aplicação com EXECUTE ANY PROCEDURE" not in texto
    bloco = texto[texto.index(linhas[0]):texto.index(linhas[0]) + 800]
    assert "STARTUPADMIN também é a conta MUT" in bloco and "decisão 4" in bloco, bloco[:300]


@pytest.mark.parametrize(
    "rel",
    ["ops_kill_v2_migracao_parte1.sql", "ops_kill_v2_migracao_parte2.sql", "rollback_ops_kill_v1.sql"],
)
def test_c7_roteiro_janela_traz_o_sha256_aprovado_de_cada_script(rel):
    """C7 (O1): o roteiro manda conferir o sha256 antes do @ e traz o valor; o valor é o do arquivo (o aprovado)."""
    import hashlib

    texto = _ROTEIRO_JANELA.read_bytes().decode("utf-8")
    m = re.search(rf"`{re.escape(rel)}`: `([0-9a-f]{{64}})`", texto)
    assert m, f"roteiro sem o sha256 de {rel}"
    assert m.group(1) == hashlib.sha256((_ITEM6 / rel).read_bytes()).hexdigest(), rel


def test_k5_roteiro_t4_define_e_ponto_de_parada_antes_da_chamada():
    """K5 (A2, L78): no roteiro do T4, toda variável & do bloco que chama o PKG tem DEFINE antes dele (nada vem
    de pergunta do SQL*Plus), e um DEFINE sem argumentos (ponto de parada) fica entre as definições e o bloco."""
    sql = (_RAIZ / "docs" / "entregas" / "1.11" / "sqlv2" / "roteiro_t4_nls.sql").read_bytes().decode("utf-8")
    sql = sql.replace("\r\n", "\n")
    chamada = sql.index("OPS_OWNER.PKG_OPS_KILL.KILL_SESSION(")
    bloco_ini = sql.rindex("\nDECLARE\n", 0, chamada)
    bloco = sql[bloco_ini:sql.index("\n/\n", chamada)]
    variaveis = set(re.findall(r"&(\w+)", bloco))
    assert variaveis, "bloco sem variáveis de substituição"
    antes = sql[:bloco_ini]
    definidas = {m.group(1).lower(): m.start() for m in re.finditer(r"^DEFINE (\w+) =", antes, re.M)}
    faltam = sorted(v for v in variaveis if v.lower() not in definidas)
    assert faltam == [], f"variáveis sem DEFINE antes da chamada: {faltam}"
    paradas = [m.start() for m in re.finditer(r"^DEFINE[ \t]*$", antes, re.M)]
    assert paradas, "sem DEFINE de conferência (ponto de parada) antes da chamada"
    assert max(definidas[v.lower()] for v in variaveis) < paradas[-1], "ponto de parada antes de alguma definição"


@pytest.mark.parametrize("nome", SQL_COM_S1)
def test_k3_bloco_s1_so_leitura(nome):
    """K3 (S1): o bloco não grava nem muda nada no banco (sem DML, DDL, grant nem SQL dinâmico)."""
    bloco = _bloco_do(nome).search(_texto(nome)).group(0).upper()
    proibidos = ["INSERT", "UPDATE", "DELETE", "MERGE", "CREATE", "DROP", "GRANT", "REVOKE", "EXECUTE", "COMMIT",
                 "TRUNCATE", "ALTER"]
    achados = [p for p in proibidos if re.search(rf"\b{p}\b", bloco)]
    assert achados == [], f"{nome}: {achados}"
