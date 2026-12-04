"""Plano 1.11-ensaio-geral-ajustes, passo 7 (R4): prova reproduzível do ORA-20004 pelo bloco do próprio B.

O `kill_fechamento/ensaio_releitura.ps1` monta o bloco de releitura a partir do `B_chama.sql`, pelos marcadores que
já existem nele (o B não muda). Aqui:
- os marcadores existem no B com a contagem esperada;
- o bloco que o script grava é idêntico aos trechos do B, extraídos em Python de forma independente;
- o bloco acompanha o B (uma comparação alterada no B aparece no bloco) e o script para com marcador ausente ou
  repetido, sem gravar;
- o script só monta o arquivo: não chama o SQL*Plus nem lê o script de conexão.
Nada aqui conecta ao banco.
"""
import re
import shutil
import subprocess
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
KILL = RAIZ / "docs" / "entregas" / "1.11" / "sqlv2" / "kill_fechamento"
B = KILL / "B_chama.sql"
SCRIPT = KILL / "ensaio_releitura.ps1"
CONEXAO = r"@C:\app\oracle\conn_startup_diag.sql"  # conta sem EXECUTE no pacote (decisão do responsável)
COMPARACAO = "  IF NVL('&ref', '-') <> :v_ref THEN"


_MOTORES = [m for m in ("pwsh", "powershell") if shutil.which(m)]  # PowerShell 7 e Windows PowerShell 5.1


@pytest.fixture(params=_MOTORES or [None], ids=lambda m: m or "sem_powershell")
def motor(request):
    if request.param is None:
        pytest.skip("PowerShell ausente nesta máquina")
    return shutil.which(request.param)


def _rodar(motor, pasta, b=None):
    args = [motor, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(SCRIPT), "-Pasta", str(pasta)]
    if b is not None:
        args += ["-BChama", str(b)]
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)


def _esperado(linhas):
    """Extração independente: os mesmos trechos que o roteiro do R4 define, na ordem do B."""
    limpas = [l.rstrip() for l in linhas]

    def unico(texto):
        achados = [i for i, l in enumerate(limpas) if l.strip() == texto]
        assert len(achados) == 1, (texto, achados)
        return achados[0]

    def contendo(texto):
        achados = [i for i, l in enumerate(limpas) if texto in l]
        assert len(achados) == 1, (texto, achados)
        return achados[0]

    def proxima(texto, depois):
        return next(i for i in range(depois + 1, len(limpas)) if limpas[i].strip() == texto)

    cab0 = unico("WHENEVER OSERROR EXIT FAILURE")
    cab1 = proxima("SET VERIFY OFF", cab0)
    sent = unico("DEFINE ref = NAO_DEFINIDO")
    ger0 = unico("VARIABLE v_ref VARCHAR2(32)")
    ger1 = proxima("/", contendo(":v_ref := LOWER(RAWTOHEX(SYS_GUID()));"))
    rel0 = unico("@ref.sql")
    rel1 = proxima("/", contendo("RAISE_APPLICATION_ERROR(-20004"))
    return (["SET ECHO OFF", CONEXAO] + limpas[cab0:cab1 + 1] + [limpas[sent], "SELECT USER AS conta FROM dual;"]
            + limpas[ger0:ger1 + 1] + limpas[rel0:rel1 + 1] + ["PROMPT RELEITURA_OK", "PROMPT FIM", "EXIT"])


def _ler_bloco(pasta):
    return (pasta / "bloco_releitura.sql").read_text(encoding="utf-8").splitlines()


def test_marcadores_existem_no_b_com_a_contagem_esperada():
    texto = B.read_text(encoding="utf-8")
    linhas = [l.strip() for l in texto.splitlines()]
    for marcador in ("WHENEVER OSERROR EXIT FAILURE", "DEFINE ref = NAO_DEFINIDO", "VARIABLE v_ref VARCHAR2(32)",
                     "@ref.sql"):
        assert linhas.count(marcador) == 1, marcador
    assert linhas.count("SET VERIFY OFF") == 2  # a primeira fecha o cabeçalho
    assert texto.count(":v_ref := LOWER(RAWTOHEX(SYS_GUID()));") == 1
    assert texto.count("RAISE_APPLICATION_ERROR(-20004") == 1
    assert texto.count(COMPARACAO) == 1


def test_bloco_montado_e_identico_aos_trechos_do_b(motor, tmp_path):
    res = _rodar(motor, tmp_path)
    assert res.returncode == 0, res.stdout + res.stderr
    bloco = _ler_bloco(tmp_path)
    assert bloco == _esperado(B.read_text(encoding="utf-8").splitlines())
    # O bloco tem a releitura e a comparação, e nada da chamada ao pacote nem do SPOOL do ref.sql.
    assert "@ref.sql" in bloco and COMPARACAO in bloco
    assert not any("KILL_SESSION" in l or l.strip().upper().startswith("SPOOL") or "ACCEPT" in l for l in bloco)
    assert bloco.index("DEFINE ref = NAO_DEFINIDO") < bloco.index("@ref.sql")


def test_bloco_acompanha_o_b(motor, tmp_path):
    """Uma comparação mudada no B muda o bloco: a prova vale para o texto atual do B."""
    b = tmp_path / "B_mudado.sql"
    b.write_text(B.read_text(encoding="utf-8").replace(COMPARACAO, "  IF NVL('&ref', '-') = :v_ref THEN"),
                 encoding="utf-8")
    pasta = tmp_path / "rodada"
    pasta.mkdir()
    res = _rodar(motor, pasta, b)
    assert res.returncode == 0, res.stdout + res.stderr
    bloco = _ler_bloco(pasta)
    assert "  IF NVL('&ref', '-') = :v_ref THEN" in bloco and COMPARACAO not in bloco


@pytest.mark.parametrize("de,para", [
    ("DEFINE ref = NAO_DEFINIDO\n", "DEFINE ref = NAO_DEFINIDO\nDEFINE ref = NAO_DEFINIDO\n"),
    ("@ref.sql\n", "@ref.sql\n@ref.sql\n"),
    ("VARIABLE v_ref VARCHAR2(32)\n", ""),
    ("WHENEVER OSERROR EXIT FAILURE\n", ""),
    ("RAISE_APPLICATION_ERROR(-20004", "RAISE_APPLICATION_ERROR(-20099"),
    # Conferência do passo 7 (seguranca), T1 a T4: as checagens de ordem e de unicidade do "contendo".
    ("SET SERVEROUTPUT ON\nSET VERIFY OFF\n", "SET SERVEROUTPUT ON\n"),
    ("@ref.sql\nBEGIN\n  IF NVL('&ref', '-') <> :v_ref THEN\n    RAISE_APPLICATION_ERROR(-20004,",
     "BEGIN RAISE_APPLICATION_ERROR(-20004, 'x'); END;\n/\n@ref.sql\nBEGIN\n  IF NVL('&ref', '-') <> :v_ref THEN\n"
     "    RAISE_APPLICATION_ERROR(-20099,"),
    ("VARIABLE v_ref VARCHAR2(32)\nBEGIN\n  :v_ref := LOWER(RAWTOHEX(SYS_GUID()));",
     "BEGIN :v_ref := LOWER(RAWTOHEX(SYS_GUID())); END;\n/\nVARIABLE v_ref VARCHAR2(32)\nBEGIN\n"
     "  :v_ref := LOWER(RAWTOHEX(SYS_GUID(1)));"),
    ("RAISE_APPLICATION_ERROR(-20004", "RAISE_APPLICATION_ERROR(-20004, 'x');\n    RAISE_APPLICATION_ERROR(-20004"),
], ids=["sentinela_repetida", "releitura_repetida", "sem_variable", "sem_cabecalho", "sem_20004",
        "sem_primeira_set_verify", "releitura_fora_de_ordem", "geracao_fora_de_ordem", "20004_em_duas_linhas"])
def test_marcador_ausente_ou_repetido_para_sem_gravar(motor, tmp_path, de, para):
    original = B.read_text(encoding="utf-8").replace("\r\n", "\n")
    assert original.count(de) == 1, de
    b = tmp_path / "B_mudado.sql"
    b.write_text(original.replace(de, para, 1), encoding="utf-8")
    pasta = tmp_path / "rodada"
    pasta.mkdir()
    res = _rodar(motor, pasta, b)
    assert res.returncode == 1 and "PARAR:" in res.stdout, res.stdout + res.stderr
    assert not (pasta / "bloco_releitura.sql").exists()


def test_recusa_pasta_ausente_e_bloco_existente(motor, tmp_path):
    res = _rodar(motor, tmp_path / "nao_existe")
    assert res.returncode == 1 and "pasta da rodada ausente" in res.stdout
    (tmp_path / "bloco_releitura.sql").write_text("antigo\n", encoding="utf-8")
    res = _rodar(motor, tmp_path)
    assert res.returncode == 1 and "ja existe" in res.stdout
    assert (tmp_path / "bloco_releitura.sql").read_text(encoding="utf-8") == "antigo\n"


def test_script_so_monta_o_arquivo():
    """Sem SQL*Plus, sem leitura do script de conexão (só o texto do @ no bloco), em ASCII."""
    dados = SCRIPT.read_bytes()
    assert all(b <= 0x7F for b in dados)
    codigo = [l for l in dados.decode("ascii").splitlines() if l.strip() and not l.lstrip().startswith("#")]
    assert not any("sqlplus" in l.lower() for l in codigo)
    conn = [l for l in codigo if "conn_" in l]
    assert conn == ["$bloco = @('SET ECHO OFF', '@C:\\app\\oracle\\conn_startup_diag.sql')"], conn
    for leitor in ("Get-Content", "Select-String", "Get-FileHash", "Copy-Item", "Invoke-", "Start-Process"):
        assert leitor not in "\n".join(codigo), leitor
    assert "WriteAllLines($destino" in "\n".join(codigo)
    # T5 (conferência do passo 7): só estas duas chamadas de .NET ao disco.
    io = re.findall(r"\[(?:System\.)?IO\.\w+\]::\w+\([^)]*", "\n".join(codigo))
    assert io == ["[System.IO.File]::ReadAllLines($BChama",
                  "[System.IO.File]::WriteAllLines($destino, [string[]]$bloco"], io
    # F1: erro de .NET encerra o script; a preferência vem antes de qualquer leitura ou gravação.
    assert codigo.index("$ErrorActionPreference = 'Stop'") < next(i for i, l in enumerate(codigo) if "ReadAllLines" in l)


def test_caminho_do_provedor_grava_onde_o_test_path_conferiu(motor, tmp_path):
    """T6 e F2: com o caminho qualificado pelo provedor, o OK só sai se o arquivo foi gravado na pasta conferida."""
    res = _rodar(motor, "Microsoft.PowerShell.Core\\FileSystem::" + str(tmp_path))
    gravado = (tmp_path / "bloco_releitura.sql").exists()
    assert (res.returncode == 0) == gravado and ("OK bloco" in (res.stdout or "")) == gravado, res
    assert gravado, res.stdout + res.stderr
