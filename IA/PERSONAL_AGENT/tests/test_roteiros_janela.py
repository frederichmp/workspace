"""Testes estáticos (sem conexão) dos roteiros do operador para a janela (plano 1.11-janela-lacunas).

L1 (lacuna b): kill manual de fechamento em três janelas (kill_fechamento/A, B e C), com DEFINE gerados pela
própria sessão alvo, prova da versão antes de tudo, ponto de parada (SIM) e só então a chamada.
L2 (lacuna c): conferência manual do R-S3 (conferencia_r_s3/), só leitura, com a ref e o trio lidos do
kill_approval.log e a conclusão calculada pelo cruzamento de OPS_KILL_AUDIT com GV$SESSION.
L3 (lacuna d): critérios de rollback dos passos 4 a 8 no roteiro_janela.md, com o limite de 30 minutos.
"""
import json
import os
import re
import shutil
import subprocess
from datetime import datetime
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


_R_S3 = _SQLV2 / "conferencia_r_s3"


@pytest.mark.parametrize("nome", ["conferencia_r_s3.sql", "gera_defs_r_s3.ps1", "conferencia_janela.sql", "t0_janela.sql"])
def test_l2_arquivos_so_em_ascii(nome):
    """L2: os arquivos da conferência do R-S3 seguem a D8 (só ASCII)."""
    assert all(b <= 0x7F for b in (_R_S3 / nome).read_bytes()), nome


def test_l2_conferencia_so_le_e_carrega_os_valores_com_sentinela():
    """L2: o SQL só lê; os 4 valores têm sentinela antes do @r_s3_defs.sql e são listados para conferência."""
    sql = _ler(_R_S3 / "conferencia_r_s3.sql")
    codigo = _sem_comentarios(sql).upper()
    achados = [p for p in _ESCRITA + ["BEGIN", "DECLARE", "EXECUTE"] if re.search(rf"\b{p}\b", codigo)]
    assert achados == [], achados
    nomes = ["ref", "inst_id", "sid", "serial"]
    pos_defs = sql.index("@r_s3_defs.sql")
    assert all(sql.index(f"DEFINE {n} = NAO_DEFINIDO") < pos_defs for n in nomes)
    assert all(re.search(rf"^DEFINE {n}$", sql[pos_defs:], re.M) for n in nomes)
    assert set(re.findall(r"&(\w+)", sql)) == set(nomes)


def test_l2_conclusao_cobre_a_tabela_do_plano():
    """L2: a conclusão cruza auditoria (pela ref) e sessão (pelo trio) e cobre todas as linhas da tabela do plano;
    ENCERRADA só com a sessão ausente."""
    sql = _ler(_R_S3 / "conferencia_r_s3.sql")
    assert "WHERE ref_aprovacao = '&ref'" in sql
    # O trio completo (com serial#, que distingue SID reaproveitado) nas duas consultas da GV$SESSION.
    assert sql.count("WHERE inst_id = &inst_id AND sid = &sid AND serial# = &serial") == 2
    assert sql.upper().count("FROM GV$SESSION") == 2
    for rotulo in ["MAIS DE UMA LINHA", "SEM REGISTRO, SESSAO VIVA", "SEM REGISTRO, SESSAO AUSENTE", "'ENCERRADA'",
                   "MARCADA, AINDA PRESENTE", "ERRO_ORACLE: ler a mensagem", "NAO ENCERRADA (recusa do pacote, sessao viva)",
                   "NAO ENCERRADA PELO PACOTE (recusa)"]:
        assert rotulo in sql, rotulo
    assert ("WHEN a.status IN ('ENCERRADA', 'MARCADA_PARA_KILL') AND s.presente = 0 THEN 'ENCERRADA'" in sql)


def test_l2_gerador_so_le_o_log_e_valida_a_entrada():
    """L2 (P2-a): o gerador lê o kill_approval.log, valida a ref (32 hex minúsculos) e o trio numérico, grava só
    r_s3_defs.sql e não conecta a banco."""
    ps1 = _ler(_R_S3 / "gera_defs_r_s3.ps1")
    codigo = "\n".join(l for l in ps1.split("\n") if not l.lstrip().startswith("#"))
    assert "kill_approval.log" in codigo and "ConvertFrom-Json" in codigo
    assert "'^[0-9a-f]{32}$'" in codigo and "'^[0-9]+$'" in codigo
    gravacoes = re.findall(r"WriteAllText\(\(Join-Path \(Get-Location\) \"([^\"]+)\"\)", codigo)
    assert gravacoes == ["r_s3_defs.sql"], gravacoes
    assert not re.search(r"sqlplus|Set-Content|Out-File|Remove-Item|Invoke-Expression|\biex\b", codigo, re.I)


_ROTEIRO = _SQLV2 / "roteiro_janela.md"


def _ler_roteiro():
    """Roteiro com LF: no checkout com core.autocrlf=true (e no git archive) ele vem com CRLF (G5 de 1.11-janela-gemini)."""
    return _ROTEIRO.read_bytes().decode("utf-8").replace("\r\n", "\n")


def _secao_criterios():
    texto = _ler_roteiro()
    ini = texto.index("## Critérios de rollback")
    return texto[ini:texto.index("\n## ", ini + 3)]


def test_l3_limite_da_janela_e_secao_antes_do_rollback():
    """L3 (P4): a seção de critérios declara o limite de 30 minutos e vem antes da seção de rollback."""
    texto = _ROTEIRO.read_bytes().decode("utf-8")
    assert texto.index("## Critérios de rollback") < texto.index("## Rollback (implantacao.md §4)")
    assert "**Limite da janela: 30 minutos**" in _secao_criterios()


@pytest.mark.parametrize("passo", ["4–5", "6", "7", "7 (manual, A2)", "8"])
def test_l3_todo_passo_de_4_a_8_tem_criterio(passo):
    """L3 (lacuna d): cada passo de 4 a 8 tem ao menos uma linha de critério na tabela."""
    linhas = [l for l in _secao_criterios().split("\n") if l.startswith(f"| {passo} |")]
    assert linhas, f"passo {passo} sem critério"


@pytest.mark.parametrize(
    "situacao, acao",
    [
        ("`passed` (ENCERRADA)", "Fim da janela"),
        ("`skipped` por versão", "**rollback imediato**"),
        ("PLS-00306, ORA-04063 ou ORA-06508", "**Rollback imediato**"),
        # C7 (F3): expectativa alterada de propósito. Na janela não há kill_approval.log, então o passo 7 usa a
        # conferência da janela (conferencia_janela.sql), e não o gerador do R-S3.
        ("resultado desconhecido ou ERRO_ORACLE", "**Primeiro a conferência da janela** (`conferencia_r_s3/conferencia_janela.sql`"),
        ("`skipped` por ambiente", "**voltar ao passo 6**"),
        ("\"PKG_OPS_KILL não reconhecido\"", "**rollback imediato**"),
        ("`ORA-20002`", "**Rollback imediato**"),
        ("Algum teste falha", "Não há rollback automático"),
    ],
)
def test_l3_acao_de_cada_situacao_do_passo_7_e_8(situacao, acao):
    """L3 (P3): a ação de cada situação é a da decisão do responsável (a mesma linha tem situação e ação)."""
    linhas = [l for l in _secao_criterios().split("\n") if situacao in l]
    assert len(linhas) == 1, (situacao, linhas)
    assert acao in linhas[0], linhas[0]


def test_l3_recusas_do_passo_7_sao_as_da_lista_fechada_do_python():
    """L3: a linha de recusas do passo 7 cita exatamente RECUSAS_PKG_SEM_KILL (src/tools/oracle_dba.py)."""
    import ast

    fonte = (_RAIZ / "src" / "tools" / "oracle_dba.py").read_text(encoding="utf-8")
    arvore = ast.parse(fonte)
    recusas = None
    for no in ast.walk(arvore):
        if isinstance(no, ast.AnnAssign) and getattr(no.target, "id", "") == "RECUSAS_PKG_SEM_KILL":
            recusas = {e.value for e in no.value.elts}
    assert recusas, "RECUSAS_PKG_SEM_KILL não encontrada"
    linha = [l for l in _secao_criterios().split("\n") if "com código de recusa" in l]
    assert len(linha) == 1
    citadas = set(re.findall(r"\b[A-Z][A-Z_]{4,}\b", linha[0].split("|")[2])) - {"OPS_KILL_AUDIT"}
    assert citadas == recusas, (citadas ^ recusas)


# ---- Plano 1.11-janela-ajustes, J2: âncora, proibição de DDL e saída salva antes do rollback ------------------------


def test_aj_j2_motivo_da_ordem_conferencia_antes_do_rollback():
    """J2: a seção de critérios explica que a âncora é o LAST_DDL_TIME e que o rollback a move."""
    secao = _secao_criterios()
    assert "**Por que a conferência vem antes do rollback**" in secao
    assert "`LAST_DDL_TIME` do `PKG_OPS_KILL`" in secao and "O rollback recria o pacote" in secao


def test_aj_j2_proibe_ddl_no_pacote_e_na_auditoria_durante_a_janela():
    """J2: durante a janela, proibidos GRANT, REVOKE, ALTER PACKAGE … COMPILE (inclusive o da parte 1:84) e DDL no
    pacote ou na OPS_KILL_AUDIT; INVALID vai para rollback, não para recompilação manual."""
    secao = _secao_criterios()
    ini = secao.index("**Proibido durante a janela")
    bloco = secao[ini:secao.index("**Saída da conferência salva", ini)]
    for trecho in ["GRANT ou REVOKE no `PKG_OPS_KILL`", "`ALTER PACKAGE … COMPILE`",
                   "`ops_kill_v2_migracao_parte1.sql:84`", "`OPS_KILL_AUDIT`", "recompilação automática",
                   "a saída é o rollback, não a recompilação manual"]:
        assert trecho in bloco, trecho


def test_aj_j2_saida_da_conferencia_salva_antes_de_qualquer_rollback():
    """J2: SPOOL, @conferencia_janela.sql e SPOOL OFF, nesta ordem; o passo 7 desconhecido cita o arquivo; e a seção de
    rollback tem o passo 0, antes do 1, exigindo o arquivo gravado."""
    secao = _secao_criterios()
    ini = secao.index("**Saída da conferência salva antes de qualquer rollback.**")
    pos = [secao.index(t, ini) for t in ["`SPOOL j7_conferencia_janela.txt`", "`@conferencia_janela.sql`", "`SPOOL OFF`",
                                          "O rollback só começa com esse arquivo gravado."]]
    assert pos == sorted(pos), pos
    linha7 = [l for l in secao.split("\n") if "resultado desconhecido ou ERRO_ORACLE" in l]
    assert len(linha7) == 1 and "j7_conferencia_janela.txt" in linha7[0]
    texto = _ROTEIRO.read_bytes().decode("utf-8")
    rollback = texto[texto.index("## Rollback (implantacao.md §4)"):]
    # C7 de 1.11-janela-ajustes (A1): expectativa alterada de propósito. A conferência salva passa a vir DEPOIS de
    # desligar o gate (ordem do implantacao.md §4) e ANTES do script de rollback, que é o que move a âncora.
    pos_gate = rollback.index("1. **Desligar o gate:**")
    pos_conf = rollback.index("2. **Conferência da janela salva**")
    pos_script = rollback.index("3. `SPOOL` e depois `@rollback_ops_kill_v1.sql`")
    assert pos_gate < pos_conf < pos_script
    assert "j7_conferencia_janela.txt" in rollback[pos_conf:pos_script]


_ANCORA = ("(SELECT MAX(o.last_ddl_time) FROM sys.dba_objects o WHERE o.owner = 'OPS_OWNER' "
           "AND o.object_name = 'PKG_OPS_KILL')")


_FMT_T0 = "'YYYY-MM-DD HH24:MI:SS.FF6'"
_INICIO = f"NVL(TO_TIMESTAMP(NULLIF('&t0', 'NAO_DEFINIDO'), {_FMT_T0}), {_ANCORA})"


def test_aj_j3_conferencia_exibe_a_ancora_igual_ao_filtro():
    """J3: o início da lista aparece exibido antes da lista e como coluna de cada linha, com a MESMA expressão do filtro
    (espaços normalizados); o filtro continua sendo dt_evento >= essa expressão."""
    # G6 de 1.11-janela-gemini (B3, P1): expectativa alterada de propósito. O início da lista passa a ser o t0 da rodada
    # (t0.sql) com a âncora LAST_DDL_TIME como reserva; a âncora pura continua exibida uma vez, ao lado do início.
    sql = _ler(_R_S3 / "conferencia_janela.sql")
    normal = re.sub(r"\s+", " ", _sem_comentarios(sql))
    assert normal.count(_INICIO) == 3, normal.count(_INICIO)
    assert normal.count(_ANCORA) == 4, normal.count(_ANCORA)
    assert f"WHERE a.dt_evento >= {_INICIO}" in normal
    assert normal.count(f"TO_CHAR({_INICIO}, {_FMT_T0}) AS inicio_da_lista") == 2
    assert normal.count(f"TO_CHAR({_ANCORA}, 'YYYY-MM-DD HH24:MI:SS') AS ancora FROM dual") == 1
    pos_exibida = normal.index("AS ancora FROM dual")
    assert pos_exibida < normal.index("FROM ops_owner.ops_kill_audit a")
    assert "movem a" in sql and "ancora e a tentativa some da lista" in sql


# ---- Correção do C7 (F1 a F3; cegueiras T1 a T6) -----------------------------------------------------------------


def test_c7_f1_ref_gravada_antes_da_chamada():
    """C7 (F1): a ref é gerada depois do SIM e gravada em ref.sql ANTES da chamada; a chamada usa :v_ref."""
    sql = _ler(_KILL / "B_chama.sql")
    pos_guarda = sql.index("RAISE_APPLICATION_ERROR(-20003")
    pos_gera = sql.index(":v_ref := LOWER(RAWTOHEX(SYS_GUID()));")
    pos_spool = sql.index("SPOOL ref.sql")
    pos_spool_off = sql.index("SPOOL OFF", pos_spool)
    pos_chamada = sql.index("OPS_OWNER.PKG_OPS_KILL.KILL_SESSION(")
    assert pos_guarda < pos_gera < pos_spool < pos_spool_off < pos_chamada
    assert sql.count(":v_ref :=") == 1
    # C7 de 1.11-janela-ajustes (M3): o SELECT que escreve a ref fica DENTRO do spool do ref.sql.
    assert pos_spool < sql.index("SELECT 'DEFINE ref = ' || :v_ref FROM dual;") < pos_spool_off


def test_c7_t1_prova_da_versao_le_all_arguments_de_verdade():
    """C7 (T1): o bloco da prova da versão consulta ALL_ARGUMENTS do KILL_SESSION com nível 0, sem sobrecarga e sem
    DEFAULT (não pode virar um SELECT fixo)."""
    sql = _ler(_KILL / "B_chama.sql")
    ini = sql.rindex("\nDECLARE\n", 0, sql.index("IF v_args <> 9 OR v_args_ok <> 9 THEN"))
    bloco = sql[ini:sql.index("\n/\n", ini)]
    for trecho in ["SELECT COUNT(*), COUNT(CASE WHEN overload IS NULL AND defaulted = 'N' THEN 1 END)",
                   "INTO v_args, v_args_ok FROM all_arguments",
                   "WHERE owner = 'OPS_OWNER' AND package_name = 'PKG_OPS_KILL' AND object_name = 'KILL_SESSION'",
                   "AND data_level = 0;"]:
        assert trecho in bloco, trecho


def test_c7_t2_nada_redefine_a_identidade_depois_do_defs():
    """C7 (T2): depois de @defs.sql, nenhum DEFINE nem ACCEPT dos 7 nomes (só a listagem DEFINE <nome> sem '=')."""
    sql = _ler(_KILL / "B_chama.sql")
    depois = sql[sql.index("@defs.sql"):]
    for n in NOMES:
        assert not re.search(rf"^\s*DEFINE\s+{n}\s*=", depois, re.M | re.I), n
        assert not re.search(rf"^\s*ACCEPT\s+{n}\b", depois, re.M | re.I), n


def test_c7_t2b_ponto_de_parada_nao_e_contornado():
    """C7 de 1.11-janela-ajustes (M1, M2): um único ACCEPT (o do confirma, sem DEFAULT), nenhum DEFINE do confirma e,
    depois do @defs.sql, nenhum DEFINE <nome> = nem COLUMN … NEW_VALUE, inclusive nas abreviações do SQL*Plus."""
    sql = _ler(_KILL / "B_chama.sql")
    linhas = sql.split("\n")
    accepts = [l for l in linhas if re.match(r"^\s*ACC(E(P(T)?)?)?\s", l, re.I)]
    assert len(accepts) == 1 and re.match(r"^\s*ACCEPT\s+confirma\b", accepts[0], re.I), accepts
    assert "DEFAULT" not in accepts[0].upper()
    assert not re.search(r"^\s*DEF(I(N(E)?)?)?\s+confirma\b", sql, re.M | re.I)
    depois = sql[sql.index("@defs.sql"):]
    assert not re.search(r"^\s*DEF(I(N(E)?)?)?\s+\w+\s*=", depois, re.M | re.I)
    assert not re.search(r"^\s*COL(U(M(N)?)?)?\b.*\bNEW_V", depois, re.M | re.I)


def test_c7_t3_ponto_de_parada_sem_default():
    """C7 (T3): o ACCEPT do ponto de parada não tem DEFAULT (ENTER não pode virar SIM)."""
    linhas = [l for l in _ler(_KILL / "B_chama.sql").split("\n") if l.lstrip().upper().startswith("ACCEPT")]
    assert len(linhas) == 1 and "DEFAULT" not in linhas[0].upper(), linhas


def test_c7_t4_encerrada_so_depois_da_unicidade():
    """C7 (T4): na conferência R-S3, o rótulo ENCERRADA aparece uma vez e só depois do teste de mais de uma linha."""
    sql = _ler(_R_S3 / "conferencia_r_s3.sql")
    assert sql.count("THEN 'ENCERRADA'") == 1
    assert sql.index("WHEN a.linhas > 1") < sql.index("THEN 'ENCERRADA'")


def test_c7_t5_janela_c_sentinelas_antes_dos_arquivos():
    """C7 (T5, F1): a janela C define sentinelas antes de @defs.sql e @ref.sql, e só usa as variáveis delas."""
    sql = _ler(_KILL / "C_audita.sql")
    nomes = ["ref", "inst_id", "sid", "serial"]
    pos_defs, pos_ref = sql.index("@defs.sql"), sql.index("@ref.sql")
    assert all(sql.index(f"DEFINE {n} = NAO_DEFINIDO") < min(pos_defs, pos_ref) for n in nomes)
    assert set(re.findall(r"&(\w+)", sql)) == set(nomes)


def test_c7_t6_gerador_padrao_so_pega_desconhecido():
    """C7 (T6): sem -IdIntervencao, o gerador só escolhe RESULTADO com resultado_desconhecido = true."""
    ps1 = _ler(_R_S3 / "gera_defs_r_s3.ps1")
    ramo = ps1[ps1.index("} else {"):ps1.index("if (-not $alvo)")]
    assert "Where-Object { $_.resultado_desconhecido -eq $true }" in ramo


def test_c7_f3_conferencia_da_janela_so_le_e_nao_pede_digitacao():
    """C7 (F3): a conferência da janela só lê, não tem variável de substituição (nada digitado), parte da instalação
    atual do pacote e cruza pelo trio completo; ENCERRADA só com a sessão ausente."""
    sql = _ler(_R_S3 / "conferencia_janela.sql")
    codigo = _sem_comentarios(sql).upper()
    achados = [p for p in _ESCRITA + ["BEGIN", "DECLARE", "EXECUTE"] if re.search(rf"\b{p}\b", codigo)]
    assert achados == [], achados
    # G6 de 1.11-janela-gemini (B3): expectativa alterada de propósito. A única substituição é o &t0, que vem do t0.sql
    # gravado pelo t0_janela.sql (ou da sentinela NAO_DEFINIDO): continua sem nada digitado.
    assert sorted(set(re.findall(r"&+\w*", _sem_comentarios(sql)))) == ["&t0"]
    assert not re.search(r"^\s*ACC(E(P(T)?)?)?\s", codigo, re.M)
    assert "SELECT MAX(o.last_ddl_time) FROM sys.dba_objects o" in sql
    assert "ON s.inst_id = a.inst_id AND s.sid = a.sid AND s.serial# = a.serial_no" in sql
    assert sql.count("THEN 'ENCERRADA'") == 1
    assert "WHEN a.status_codigo IN ('ENCERRADA', 'MARCADA_PARA_KILL') AND s.sid IS NULL THEN 'ENCERRADA'" in sql


def test_c7_f3b_consulta_da_janela_inteira():
    """C7 de 1.11-janela-ajustes (M4 a M7): FROM, JOIN pelo trio completo, filtro pela âncora e ORDER, exatos e uma vez
    (sem sufixo que anule o JOIN, inverta a ordem, desloque a âncora ou esconda sessão viva)."""
    normal = re.sub(r"\s+", " ", _sem_comentarios(_ler(_R_S3 / "conferencia_janela.sql")))
    # G6 de 1.11-janela-gemini (B3): expectativa alterada de propósito; o filtro passa a ser o início da lista (t0 ou âncora).
    clausula = ("FROM ops_owner.ops_kill_audit a LEFT JOIN gv$session s ON s.inst_id = a.inst_id AND s.sid = a.sid "
                f"AND s.serial# = a.serial_no WHERE a.dt_evento >= {_INICIO} ORDER BY a.dt_evento;")
    assert normal.count(clausula) == 1, "cláusula da conferência da janela alterada"


def test_c7aj_textos_dos_residuais_r1_r2():
    """C7 de 1.11-janela-ajustes (R1, R2): a janela C manda conferir a ref contra a tela de B, e o passo 6 proíbe o kill
    do agente até a conferência do passo 7."""
    texto = _ROTEIRO.read_bytes().decode("utf-8")
    assert "**Conferir que a `ref` exibida pela C é a mesma da linha `DEFINE ref = …` mostrada na tela da janela B.**" in texto
    # G4 de 1.11-janela-gemini (J-01): expectativa alterada de propósito. O passo 6 deixa de subir a sessão do operador
    # com o gate; vira a janela própria do pytest, e a CLI e a Web só ganham o gate no passo 9. O motivo do R2 continua.
    linha6 = [l for l in texto.split("\n") if l.startswith("| 6 | **Janela própria do pytest**")]
    assert len(linha6) == 1
    assert ("A CLI e a Web continuam **sem** `OPS_KILL_PKG_VERSAO` até o passo 9: o kill do agente usa a mesma conta e "
            "viraria a \"última tentativa de STARTUP_KILL\" da conferência (R2 do C7 de `1.11-janela-ajustes`)") in linha6[0]


def test_c7_f2_f3_roteiro_separa_janela_e_agente():
    """C7 (F2, F3): o roteiro manda a janela para a conferencia_janela.sql e restringe o gerador ao agente, com
    conferência do timestamp, sid e serial."""
    texto = _ROTEIRO.read_bytes().decode("utf-8")
    secao = texto[texto.index("## Resultado desconhecido (R-S3)"):texto.index("## Parte 1 já aplicada")]
    assert "**não grava o `kill_approval.log`**" in secao and "conferencia_r_s3/conferencia_janela.sql" in secao
    assert "**só para o resultado desconhecido do agente**" in secao
    assert "Conferir o timestamp, o sid e o serial" in secao and "-IdIntervencao" in secao


def test_l1_janela_b_nao_tem_comando_direto_de_encerramento():
    """L1: o encerramento só acontece dentro do pacote; o roteiro não tem o comando direto nem DML/DDL."""
    codigo = _sem_comentarios(_ler(_KILL / "B_chama.sql")).upper()
    assert "KILL SESSION" not in codigo.replace("KILL_SESSION", "")
    achados = [p for p in _ESCRITA if re.search(rf"\b{p}\b", codigo)]
    assert achados == [], achados


# --- Plano 1.11-janela-gemini, G1 (J-04 e J-05(3) da revisão do Gemini) ---
# R3 do C7 de 1.11-janela-gemini (decisão do responsável, 2026-12-03, "aplica"): expectativa alterada de propósito.
# O cabeçalho ganha SET TERMOUT ON e SET ECHO OFF: um login.sql com SET TERMOUT OFF escondia os valores e o ponto de
# parada (c7_r3_ensaio.txt).
_CABECALHO = ["WHENEVER OSERROR EXIT FAILURE", "WHENEVER SQLERROR EXIT FAILURE ROLLBACK", "SET DEFINE ON", "SET ESCAPE OFF",
              "SET TERMOUT ON", "SET ECHO OFF"]
_SCRIPTS_JANELA = [_KILL / "A_gera_defs.sql", _KILL / "B_chama.sql", _KILL / "C_audita.sql",
                   _R_S3 / "conferencia_janela.sql", _R_S3 / "conferencia_r_s3.sql", _R_S3 / "t0_janela.sql"]


@pytest.mark.parametrize("caminho", _SCRIPTS_JANELA, ids=lambda p: p.name)
def test_g1_cabecalho_comum_no_topo_e_sem_contorno(caminho):
    """G1 (J-04, J-05(3); M_J6a, M_J6b): os 4 primeiros comandos são o cabeçalho comum, nesta ordem; há um só WHENEVER
    de cada tipo e nenhum outro SET de DEFINE, SCAN ou ESCAPE no arquivo (abreviações incluídas)."""
    linhas = [l.strip() for l in _sem_comentarios(_ler(caminho)).split("\n") if l.strip()]
    assert linhas[:6] == _CABECALHO, linhas[:6]
    tela = [l for l in linhas if re.match(r"SET\s+(TERM(O(U(T)?)?)?|ECHO)\b", l, re.I)]
    assert tela == ["SET TERMOUT ON", "SET ECHO OFF"], tela
    oserror = [l for l in linhas if re.match(r"WHENEVER\s+OSERROR\b", l, re.I)]
    if caminho.name == "conferencia_janela.sql":
        # G6 de 1.11-janela-gemini (B3): expectativa alterada de propósito. Só aqui, e só para o @t0.sql, a trinca
        # CONTINUE / @t0.sql / EXIT FAILURE (o rearme vem na linha seguinte); nenhum outro WHENEVER OSERROR.
        assert oserror == ["WHENEVER OSERROR EXIT FAILURE", "WHENEVER OSERROR CONTINUE", "WHENEVER OSERROR EXIT FAILURE"]
        i = linhas.index("WHENEVER OSERROR CONTINUE")
        assert linhas[i - 1:i + 3] == ["DEFINE t0 = NAO_DEFINIDO", "WHENEVER OSERROR CONTINUE", "@t0.sql",
                                       "WHENEVER OSERROR EXIT FAILURE"], linhas[i - 1:i + 3]
    else:
        assert len(oserror) == 1
    assert len([l for l in linhas if re.match(r"WHENEVER\s+SQLERROR\b", l, re.I)]) == 1
    sets = [l for l in linhas if re.match(r"SET\s+(DEF(I(N(E)?)?)?|SCAN|ESC(A(P(E)?)?)?)\b", l, re.I)]
    assert sets == ["SET DEFINE ON", "SET ESCAPE OFF"], sets


def test_g1_b_rele_o_ref_sql_antes_da_chamada():
    """G1 (J-04): a sentinela da ref vem com as outras, antes do @defs.sql; depois do SPOOL OFF do ref.sql, o B relê o
    arquivo e para (-20004) se a ref lida não for a gerada, sempre antes da chamada."""
    sql = _ler(_KILL / "B_chama.sql")
    assert sql.index("DEFINE ref = NAO_DEFINIDO") < sql.index("@defs.sql")
    pos_spool_off = sql.index("SPOOL OFF", sql.index("SPOOL ref.sql"))
    pos_rele = sql.index("\n@ref.sql\n")
    pos_compara = sql.index("IF NVL('&ref', '-') <> :v_ref THEN")
    pos_raise = sql.index("RAISE_APPLICATION_ERROR(-20004", pos_compara)
    pos_chamada = sql.index("OPS_OWNER.PKG_OPS_KILL.KILL_SESSION(")
    assert pos_spool_off < pos_rele < pos_compara < pos_raise < pos_chamada
    assert sql.count("@ref.sql") == 1 and sql.count("RAISE_APPLICATION_ERROR(-20004") == 1


def test_g1_a_spool_do_defs_envolve_so_o_select():
    """G1 (M_J5): entre SPOOL defs.sql e o primeiro SPOOL OFF há só o SELECT dos 7 DEFINE, inteiro (até o ';')."""
    sql = _ler(_KILL / "A_gera_defs.sql")
    ini = sql.index("SPOOL defs.sql\n")
    trecho = sql[ini:sql.index("SPOOL OFF", ini)]
    assert re.fullmatch(r"SPOOL defs\.sql\nSELECT 'DEFINE inst_id = '[^;]*;\n", trecho), trecho
    # G3 de 1.11-janela-gemini (decisão 3): expectativa alterada de propósito; o WHERE agora termina na trava de conta.
    assert trecho.rstrip().endswith("AND username = 'STARTUP_DIAG';")


def test_g1_roteiro_conferencia_em_sessao_propria_e_aborto():
    """G1 (decisão 2 da triagem): a conferência roda em sessão SQL*Plus própria, e o arquivo com o erro de um aborto
    conta como gravado para o rollback."""
    texto = _ROTEIRO.read_bytes().decode("utf-8")
    paragrafo = texto[texto.index("O rollback só começa com esse arquivo gravado."):]
    paragrafo = paragrafo[:paragrafo.index("\n")]
    assert "**sessão SQL\\*Plus própria**" in paragrafo
    assert "o `j7_conferencia_janela.txt` com o erro conta como gravado" in paragrafo


# --- Plano 1.11-janela-gemini, G2 (J-06 da revisão do Gemini) ---
def test_g2_b_nenhum_bloco_engole_erro():
    """G2 (M_J1, M_J3): nenhum bloco do B tem seção EXCEPTION nem WHEN OTHERS; um ORA-20002, -20003 ou -20004 engolido
    deixaria o SQL*Plus seguir até a chamada."""
    codigo = _sem_comentarios(_ler(_KILL / "B_chama.sql")).upper()
    assert not re.search(r"\bEXCEPTION\b", codigo)
    assert not re.search(r"\bWHEN\s+OTHERS\b", codigo)


def test_g2_b_accept_numa_linha_so_e_sem_default():
    """G2 (M_J2): o ACCEPT do ponto de parada é um comando de uma linha só (sem continuação '-' que esconda um DEFAULT
    na linha seguinte), e nenhuma linha de comando SQL*Plus do B termina em continuação."""
    linhas = _sem_comentarios(_ler(_KILL / "B_chama.sql")).split("\n")
    acc = [i for i, l in enumerate(linhas) if re.match(r"^\s*ACC(E(P(T)?)?)?\s", l, re.I)]
    assert len(acc) == 1
    assert not linhas[acc[0]].rstrip().endswith("-") and "DEFAULT" not in linhas[acc[0]].upper()
    continuacoes = [l for l in linhas if re.search(r"\s-$", l.rstrip())]
    assert continuacoes == [], continuacoes


def test_g2_b_nenhum_column_depois_do_defs_e_undefine_antes_do_accept():
    """G2 (M_J4): depois do @defs.sql não há nenhum COLUMN (NEW_VALUE ou OLD_VALUE atribuiriam variáveis), e a linha
    imediatamente antes do ACCEPT é o UNDEFINE do confirma."""
    sql = _sem_comentarios(_ler(_KILL / "B_chama.sql"))
    depois = sql[sql.index("@defs.sql"):]
    assert not re.search(r"^\s*COL(U(M(N)?)?)?\b", depois, re.M | re.I)
    linhas = [l.strip() for l in sql.split("\n") if l.strip()]
    i = [n for n, l in enumerate(linhas) if l.upper().startswith("ACCEPT ")][0]
    assert linhas[i - 1] == "UNDEFINE confirma", linhas[i - 1]
    assert sum(1 for l in linhas if re.match(r"UNDEF(I(N(E)?)?)?\s", l, re.I)) == 1


# --- Plano 1.11-janela-gemini, G3 (J-05 (1)(2)(4) da revisão do Gemini; decisão 3 da triagem) ---
def test_g3_a_so_gera_defs_para_startup_diag_e_sem_caracteres_perigosos():
    """G3 (J-05 (1)(2)): o WHERE do A recusa aspas, & (por CHR(38), sem & literal no código), CR e LF nos valores e
    qualquer conta que não seja STARTUP_DIAG; fora disso o defs.sql sai vazio."""
    sql = _ler(_KILL / "A_gera_defs.sql")
    normal = re.sub(r"\s+", " ", _sem_comentarios(sql))
    where = ("WHERE inst_id = SYS_CONTEXT('USERENV', 'INSTANCE') AND sid = SYS_CONTEXT('USERENV', 'SID') "
             "AND INSTR(username || program || machine, '\"') = 0 AND INSTR(username || program || machine, '''') = 0 "
             "AND INSTR(username || program || machine, CHR(38)) = 0 AND INSTR(username || program || machine, CHR(10)) = 0 "
             "AND INSTR(username || program || machine, CHR(13)) = 0 AND username = 'STARTUP_DIAG';")
    assert normal.count(where) == 1, "WHERE do A alterado"
    assert "&" not in _sem_comentarios(sql)


def test_g3_b_trava_de_conta_logo_depois_do_defs():
    """G3 (decisão 3): logo depois do @defs.sql, antes da prova da versão, o B para (-20005) se a conta-alvo não for
    STARTUP_DIAG (defs.sql de outra conta, vazio ou editado à mão)."""
    sql = _ler(_KILL / "B_chama.sql")
    pos_defs = sql.index("@defs.sql")
    pos_conta = sql.index("  IF NVL('&username', '-') <> 'STARTUP_DIAG' THEN")
    pos_raise = sql.index("RAISE_APPLICATION_ERROR(-20005", pos_conta)
    pos_versao = sql.index("IF v_args <> 9 OR v_args_ok <> 9 THEN")
    assert pos_defs < pos_conta < pos_raise < pos_versao
    entre = _sem_comentarios(sql[pos_defs + len("@defs.sql"):pos_conta]).split()
    assert entre == ["BEGIN"], entre
    assert sql.count("'STARTUP_DIAG'") == 1 and sql.count("RAISE_APPLICATION_ERROR(-20005") == 1


def test_g3_b_verify_ligado_so_no_bloco_da_chamada():
    """G3 (J-05(4)): SET VERIFY OFF no início, ON imediatamente antes do DECLARE da chamada e OFF logo depois do '/'
    dela; a tela mostra os valores efetivamente substituídos só nesse bloco."""
    sql = _sem_comentarios(_ler(_KILL / "B_chama.sql"))
    linhas = [l.strip() for l in sql.split("\n") if l.strip()]
    verify = [l for l in linhas if re.match(r"SET\s+VER(I(F(Y)?)?)?\b", l, re.I)]
    assert verify == ["SET VERIFY OFF", "SET VERIFY ON", "SET VERIFY OFF"], verify
    i_on = linhas.index("SET VERIFY ON")
    assert linhas[i_on + 1] == "DECLARE" and "OPS_OWNER.PKG_OPS_KILL.KILL_SESSION(" in linhas[i_on + 4]
    i_off = len(linhas) - 1 - linhas[::-1].index("SET VERIFY OFF")
    assert linhas[i_off - 1] == "/" and linhas[i_off - 2] == "END;" and i_off > i_on


# --- Plano 1.11-janela-gemini, G4 (J-01 da revisão do Gemini): o gate só na janela do pytest até o passo 9 ---
def _passos():
    """Células das linhas da tabela de ## Passos do roteiro, na ordem."""
    texto = _ler_roteiro()
    ini = texto.index("\n## Passos\n")
    secao = texto[ini:texto.index("\n## ", ini + 3)]
    linhas = [l for l in secao.split("\n") if l.startswith("| ") and not l.startswith("| # |")]
    celulas = [[c.strip() for c in l.strip().strip("|").split("|")] for l in linhas]
    assert all(len(c) == 5 for c in celulas), [len(c) for c in celulas]
    return celulas


def test_g4_ordem_dos_passos():
    """G4 (J-01): o pytest (6, 7) e a conferência (7c) vêm antes do fim da janela, e a CLI e a Web só ganham o gate no
    passo 9, depois do 8."""
    assert [c[0] for c in _passos()] == ["0–2", "—", "3", "▶", "4–5", "6", "7", "7c", "■", "8", "9", "9b"]


def test_g4_coluna_kill_disponivel_coerente_com_a_ordem():
    """G4 (J-01): até o passo 9, o kill do agente (CLI ou Web) não está disponível; só o pytest da janela própria."""
    esperado = {"0–2": "sim (v1)", "—": "sim (v1)", "3": "**não** (gate desligado)", "▶": "não", "4–5": "não",
                "6": "não", "7": "só o pytest da janela do passo 6 (v2); agente não", "7c": "agente não",
                "■": "agente não", "8": "só o pytest da janela do passo 6 (v2); agente não", "9": "**sim (v2)**",
                "9b": "**sim (v2)**, só para esse pedido ao alvo dedicado"}
    assert {c[0]: c[3] for c in _passos()} == esperado


def test_g4_gate_so_na_janela_do_pytest_e_no_passo_9():
    """G4 (J-01; mutante M_J14): o passo 3 é sem a variável; só o 6 (janela própria, sem perfil) e o 9 a ligam; o
    ORACLE_SANDBOX só no 6; o 9 é depois do 8, com a janela do pytest fechada."""
    passos = {c[0]: c for c in _passos()}
    assert "**sem** `OPS_KILL_PKG_VERSAO` no shell" in passos["3"][1]
    ligam = [r for r, c in passos.items() if re.search(r"OPS_KILL_PKG_VERSAO\s*=\s*\"?2", c[1])]
    assert ligam == ["6", "9"], ligam
    sandbox = [r for r, c in passos.items() if re.search(r"ORACLE_SANDBOX\s*=\s*\"?1", c[1])]
    assert sandbox == ["6"], sandbox
    assert '$env:ORACLE_SANDBOX = "1"' in passos["6"][1] and '$env:OPS_KILL_PKG_VERSAO = "2"' in passos["6"][1]
    assert "abrir uma janela **nova** do PowerShell" in passos["6"][1] and "Nunca `setx` nem perfil" in passos["6"][1]
    for escopo in ("'User'", "'Machine'"):
        assert f"[Environment]::GetEnvironmentVariable('OPS_KILL_PKG_VERSAO', {escopo})" in passos["6"][2]
    assert passos["9"][1].startswith("**Só depois do passo 8**, com a janela do passo 6 fechada:")
    assert '$env:OPS_KILL_PKG_VERSAO = "2"' in passos["9"][1] and "sem `ORACLE_SANDBOX`" in passos["9"][1]
    assert "HABILITADO" in passos["9"][2]


def test_g4_comandos_dos_passos_7_e_8_em_powershell():
    """G4 (J-01): nenhum comando com prefixo POSIX (VAR=valor python); os passos 7 e 8 rodam na janela do passo 6,
    que fecha ao fim do 8; o teste e o marcador citados existem."""
    passos = {c[0]: c for c in _passos()}
    assert not re.search(r"\b[A-Z_]+=\S+\s+python\b", " ".join(" ".join(c) for c in passos.values()))
    cmds = {r: re.findall(r"`(python [^`]+)`", passos[r][1]) for r in ("7", "8")}
    assert cmds == {
        "7": ["python -m pytest -q -rs -p no:cacheprovider "
              "tests/test_oracle_kill.py::test_sandbox_kill_sessao_valida_encerrada"],
        "8": ["python -m pytest -q -rs -p no:cacheprovider -m sandbox_only tests/test_oracle_kill.py"]}, cmds
    assert "**na janela do passo 6**" in passos["7"][1] and "**na janela do passo 6**" in passos["8"][1]
    assert "fechar essa janela (`exit`)" in passos["8"][1]
    fonte = (_RAIZ / "tests" / "test_oracle_kill.py").read_text(encoding="utf-8")
    assert "def test_sandbox_kill_sessao_valida_encerrada(" in fonte and "sandbox_only" in fonte


def test_g4_conferencia_7c_salva_e_encerrada():
    """G4 (J-01): a conferência do passo 7 é uma linha própria, em sessão SQL*Plus própria, salva em arquivo."""
    c7 = {c[0]: c for c in _passos()}["7c"]
    pos = [c7[1].index(t) for t in ("`SPOOL j7_conferencia_janela.txt`", "`@conferencia_janela.sql`", "`SPOOL OFF`")]
    assert pos == sorted(pos), pos
    assert r"numa sessão SQL\*Plus própria como STARTUPADMIN" in c7[1]
    # C7 de 1.11-janela-gemini (F3): expectativa alterada de propósito. A 7c só vale com a lista partindo do t0 da
    # rodada; sem isso, uma ENCERRADA de antes da janela fecharia o passo 7 (e a decisão 1) como sucesso.
    assert c7[2] == ("`referencia` = `T0 (t0.sql)` e `inicio_da_lista` igual ao t0 anotado no `j_veredito.md`; a última "
                     "tentativa de STARTUP_KILL é a do passo 7, com conclusão ENCERRADA. Com outra `referencia` ou outro "
                     "início, a lista pode trazer tentativas de antes da janela: refazer a 7c na pasta da rodada, sem "
                     "valer a decisão 1 (C7 de `1.11-janela-gemini`, F3). No pytest, a sessão alvo some de qualquer "
                     "jeito, porque o teste a fecha no `finally`: a prova do kill é o `status_codigo` ENCERRADA gravado "
                     "pelo pacote, não a ausência da sessão (F4, decisão (a) do responsável)"), c7[2]
    assert "**na pasta da rodada**" in c7[1]
    assert c7[4] == "`j7_conferencia_janela.txt`"


def test_g4_criterios_dos_passos_6_e_9_e_dos_codigos_novos_do_b():
    """G4: critérios do novo passo 6 e do 9, o passed que passa pela 7c, os códigos -20004 (G1) e -20005 (G3) do B e
    o passo 1 do rollback fechando a janela do pytest."""
    linhas = _secao_criterios().split("\n")

    def uma(trecho):
        achadas = [x for x in linhas if trecho in x]
        assert len(achadas) == 1, (trecho, achadas)
        return achadas[0]

    linha6 = uma("| 6 | A variável está no perfil (User ou Machine)")
    assert "**rollback**" in linha6
    # C7 restrita de 1.11-janela-gemini (A1): as conferências novas do passo 6 têm ação.
    for trecho in ["ou a conferência de processos mostra processo que não é do passo 3",
                   "algum `settings.json` cita a variável", "o `Select-String` dá erro",
                   "`Stop-Process -Id <ProcessId>`", "erro do `Select-String`: seguir o passo 1 da seção Rollback"]:
        assert trecho in linha6, trecho
    assert uma("| 9 | O aviso \"HABILITADO\" não aparece").endswith("Sem rollback |")
    assert "Conferência do passo 7 (linha 7c); com ela ENCERRADA, Fim da janela" in uma("`passed` (ENCERRADA)")
    for cod in ("`ORA-20004`", "`ORA-20005`"):
        linha = uma(f"`B_chama.sql` deu {cod}")
        assert linha.startswith("| 7 (manual, A2) |") and linha.endswith("O pacote não foi chamado |"), linha
    texto = _ler_roteiro()
    rollback = texto[texto.index("## Rollback (implantacao.md §4)"):]
    assert "1. **Desligar o gate:** fechar a janela do pytest (passo 6)." in rollback


def test_g4_lista_da_janela_b_na_ordem_do_script():
    """G4: a lista da janela B no roteiro segue a ordem real do B_chama.sql (conta, versão, parada, ref, chamada)."""
    texto = _ler_roteiro()
    ini = texto.index("2. **Janela B**, conectada como STARTUP_KILL")
    bloco = texto[ini:texto.index("\n3. **Janela A:**", ini)]
    pos = [bloco.index(m) for m in ("sentinelas e `@defs.sql`", "`ORA-20005`", "`ORA-20002`", "`ORA-20003`",
                                    "`ORA-20004`", "chamada, com esperado `p_status=ENCERRADA`")]
    assert pos == sorted(pos), pos
    b = _sem_comentarios(_ler(_KILL / "B_chama.sql"))
    pos_b = [b.index(m) for m in ("@defs.sql", "-20005", "-20002", "-20003", "-20004",
                                  "OPS_OWNER.PKG_OPS_KILL.KILL_SESSION(")]
    assert pos_b == sorted(pos_b), pos_b


# --- Plano 1.11-janela-gemini, G5 (J-03 da revisão do Gemini; decisão 1 da triagem): passo 7 e rollback ---
def test_g5_passo7_desconhecido_conferencia_e_acao_por_conclusao():
    """G5 (J-03 (1)(2)(4); decisão 1): no failed desconhecido, a conferência salva vem primeiro; ENCERRADA com a
    sessão ausente fecha como sucesso sem repetir o kill; MARCADA repete só a conferência, no máximo 3 vezes; o resto
    vai ao rollback, na ordem da seção."""
    linhas = [l for l in _secao_criterios().split("\n") if "resultado desconhecido ou ERRO_ORACLE" in l]
    assert len(linhas) == 1
    linha = linhas[0]
    marcos = ["**Primeiro a conferência da janela**", "**com a saída salva em `j7_conferencia_janela.txt`** (linha 7c)",
              "Nada roda na janela do pytest enquanto isso",
              "**Só vale a conferência com `referencia` = `T0 (t0.sql)` e `inicio_da_lista` igual ao t0 anotado** "
              "(linha 7c; sem isso, refazê-la na pasta da rodada)",
              "**ENCERRADA**, com a sessão ausente da `GV$SESSION`: **fecha como sucesso, sem repetir o kill**",
              "**`MARCADA, AINDA PRESENTE`**: repetir só a conferência a cada 1 minuto, **no máximo 3 repetições**",
              "**qualquer outra conclusão, ou ainda MARCADA depois da 3ª repetição**: **rollback** pela seção Rollback, "
              "na ordem dela"]
    pos = [linha.index(m) for m in marcos]
    assert pos == sorted(pos), pos
    assert "anotado no `j_veredito.md` (decisão 1 da triagem do plano `1.11-janela-gemini`)" in linha
    assert "`j7_conferencia_janela_r2.txt`, `_r3` e `_r4`, dentro do limite" in linha
    assert re.findall(r"no máximo (\d+) repetições", linha) == ["3"] and linha.count("1 minuto") == 1


def test_g5_rollback_imediato_tambem_segue_1_2_3():
    """G5 (J-03 (1)): toda linha de rollback da tabela, inclusive a "imediata", segue a seção na ordem 1 → 2 → 3."""
    secao = _secao_criterios()
    assert ("Rollback, em toda linha acima, inclusive \"rollback imediato\": seguir a seção abaixo **na ordem 1 → 2 → 3** "
            "(gate desligado e conferido, conferência salva, script). \"Imediato\" quer dizer sem nova tentativa do passo 7, "
            "não pular o passo 1 nem o 2.") in secao
    assert "Rollback: seguir a seção abaixo, sempre com o gate desligado antes." not in secao


def test_g5_rollback_passo1_corpo_desliga_e_confere_antes_do_3():
    """G5 (J-03 (3); mutante M_J15): o corpo do passo 1 do rollback, não só o título, fecha a janela do pytest, sobe a
    CLI e a Web sem a variável e confere processos antigos, perfil User e Machine e o terminal do VS Code antes do 3."""
    texto = _ler_roteiro()
    rollback = texto[texto.index("## Rollback (implantacao.md §4)"):]
    corpo = rollback[rollback.index("1. **Desligar o gate:**"):rollback.index("2. **Conferência da janela salva**")]
    for trecho in ["fechar a janela do pytest (passo 6)", "pará-las e subir sem `OPS_KILL_PKG_VERSAO`",
                   "**Antes do passo 3, conferir no PowerShell**",
                   "`Get-CimInstance Win32_Process -Filter \"Name = 'python.exe' OR Name = 'streamlit.exe'\"`",
                   # C7 de 1.11-janela-gemini (F1, F2): padrão e Select-String alterados de propósito.
                   r"`Where-Object { $_.CommandLine -match 'main\.py|src\.main|app\.py' }`",
                   "`Select-Object ProcessId, CreationDate`",
                   "`Stop-Process -Id <ProcessId>`", "A linha de comando completa não vai para a evidência (L57)",
                   "`[Environment]::GetEnvironmentVariable('OPS_KILL_PKG_VERSAO', 'User')`",
                   "`[Environment]::GetEnvironmentVariable('OPS_KILL_PKG_VERSAO', 'Machine')`",
                   "**nada no terminal do VS Code**, **na raiz do projeto:**",
                   r'''`Select-String -Path "$env:APPDATA\Code\User\settings.json", ".vscode\settings.json", "..\..\.vscode\settings.json" -Pattern 'OPS_KILL_PKG_VERSAO' -ErrorAction Stop`''',
                   "Erro de arquivo não encontrado é falha da conferência, não \"sem resultado\"",
                   "`terminal.integrated.env.windows`", "**sem começar o passo 3**"]:
        assert trecho in corpo, trecho
    assert not re.search(r"OPS_KILL_PKG_VERSAO\s*=\s*\"?2|manter a CLI", corpo)


# --- Plano 1.11-janela-gemini, G6 (J-02 da revisão do Gemini; B3, o t0; decisão 4 da triagem, M_J10) ---
def _linhas_sql(caminho):
    return [l.strip() for l in _sem_comentarios(_ler(caminho)).split("\n") if l.strip()]


def test_g6_t0_janela_so_le_e_grava_t0_sem_sobrescrever():
    """G6 (B3): o t0_janela.sql só lê o banco e grava t0.sql com SPOOL ... CREATE (recusa sobrescrever, SP2-0771 sob
    OSERROR EXIT), com o SYSTIMESTAMP do servidor em FF6, o mesmo relógio do dt_evento (TIMESTAMP DEFAULT SYSTIMESTAMP)."""
    linhas = _linhas_sql(_R_S3 / "t0_janela.sql")
    assert linhas.count("SPOOL t0.sql CREATE") == 1
    codigo = "\n".join(l for l in linhas if l != "SPOOL t0.sql CREATE").upper()
    achados = [p for p in _ESCRITA + ["BEGIN", "DECLARE", "EXECUTE"] if re.search(rf"\b{p}\b", codigo)]
    assert achados == [], achados
    i = linhas.index("SPOOL t0.sql CREATE")
    assert linhas[i:i + 3] == [
        "SPOOL t0.sql CREATE",
        "SELECT 'DEFINE t0 = \"' || TO_CHAR(SYSTIMESTAMP, 'YYYY-MM-DD HH24:MI:SS.FF6') || '\"' FROM dual;",
        "SPOOL OFF"], linhas[i:i + 3]
    assert [l for l in linhas if re.match(r"SPO(O(L)?)?\s", l, re.I)] == ["SPOOL t0.sql CREATE", "SPOOL OFF"]
    assert linhas[-2:] == ["@t0.sql", "DEFINE t0"], linhas[-2:]
    assert not re.search(r"CURRENT_TIMESTAMP|LOCALTIMESTAMP|TO_TIMESTAMP_TZ|SYSDATE|REPLACE|APPEND", codigo)


def test_g6_conferencia_le_o_t0_antes_das_consultas():
    """G6 (B3, P1): a sentinela e o @t0.sql vêm antes de qualquer SELECT; um só @ (o t0.sql) e um só DEFINE do t0."""
    linhas = _linhas_sql(_R_S3 / "conferencia_janela.sql")
    assert [l for l in linhas if l.startswith("@")] == ["@t0.sql"]
    assert [l for l in linhas if re.match(r"DEF(I(N(E)?)?)?\s+t0\b", l, re.I)] == ["DEFINE t0 = NAO_DEFINIDO"]
    assert not [l for l in linhas if re.match(r"UNDEF", l, re.I)]
    primeiro_select = next(n for n, l in enumerate(linhas) if l.upper().startswith("SELECT"))
    assert linhas.index("@t0.sql") < primeiro_select


def test_g6_primeira_consulta_exata():
    """Decisão 4 da triagem (M_J10): a 1ª consulta (instalação atual do pacote, que mostra INVALID) é exata e vem antes
    do início da lista."""
    normal = re.sub(r"\s+", " ", _sem_comentarios(_ler(_R_S3 / "conferencia_janela.sql")))
    consulta = ("SELECT object_type, status, TO_CHAR(last_ddl_time, 'YYYY-MM-DD HH24:MI:SS') AS last_ddl_time "
                "FROM sys.dba_objects WHERE owner = 'OPS_OWNER' AND object_name = 'PKG_OPS_KILL';")
    assert normal.count(consulta) == 1
    assert normal.index(consulta) < normal.index("AS referencia")


def test_g6_referencia_e_inicio_da_lista_exatos():
    """G6 (P1): antes da lista, qual referência valeu (t0 ou âncora), o início da lista e a âncora."""
    normal = re.sub(r"\s+", " ", _sem_comentarios(_ler(_R_S3 / "conferencia_janela.sql")))
    cab = ("SELECT CASE WHEN '&t0' = 'NAO_DEFINIDO' THEN 'ANCORA LAST_DDL_TIME (sem t0.sql)' ELSE 'T0 (t0.sql)' END "
           f"AS referencia, TO_CHAR({_INICIO}, {_FMT_T0}) AS inicio_da_lista, "
           f"TO_CHAR({_ANCORA}, 'YYYY-MM-DD HH24:MI:SS') AS ancora FROM dual;")
    assert normal.count(cab) == 1


def test_g6_lista_exata_com_mensagem_status_e_conclusao():
    """G6 (J-02; M_J8, M_J9): a projeção da lista inteira é exata: mensagem e status da sessão projetados, KILLED
    separado de outro status na MARCADA, e o CASE de sessao_presente sem inversão."""
    normal = re.sub(r"\s+", " ", _sem_comentarios(_ler(_R_S3 / "conferencia_janela.sql")))
    lista = (f"SELECT TO_CHAR({_INICIO}, {_FMT_T0}) AS inicio_da_lista, "
             "TO_CHAR(a.dt_evento, 'YYYY-MM-DD HH24:MI:SS.FF6') AS dt_evento, a.solicitante, a.inst_id, a.sid, a.serial_no, "
             "a.status_codigo, a.campos_divergentes, a.ref_aprovacao, "
             "CASE WHEN s.sid IS NULL THEN 0 ELSE 1 END AS sessao_presente, s.status AS status_sessao, CASE "
             "WHEN a.status_codigo IN ('ENCERRADA', 'MARCADA_PARA_KILL') AND s.sid IS NULL THEN 'ENCERRADA' "
             "WHEN a.status_codigo IN ('ENCERRADA', 'MARCADA_PARA_KILL') AND s.status = 'KILLED' "
             "THEN 'MARCADA, AINDA PRESENTE (KILLED): repetir em 1 minuto' "
             "WHEN a.status_codigo IN ('ENCERRADA', 'MARCADA_PARA_KILL') "
             "THEN 'MARCADA, AINDA PRESENTE (NAO KILLED): repetir em 1 minuto' "
             "WHEN a.status_codigo = 'ERRO_ORACLE' THEN 'ERRO_ORACLE: ler a mensagem; decisao do operador' "
             "WHEN s.sid IS NOT NULL THEN 'NAO ENCERRADA (recusa do pacote, sessao viva)' "
             "ELSE 'NAO ENCERRADA PELO PACOTE (recusa); sessao ja ausente por outro caminho' "
             "END AS conclusao, a.mensagem FROM ops_owner.ops_kill_audit a ")
    assert normal.count(lista) == 1, "lista da conferência da janela alterada"


def test_g6_colunas_formatadas_sem_esconder_nada():
    """G6 (J-02): os COLUMN só dão largura (uma tentativa por linha na evidência); nenhum NOPRINT ou NEW_VALUE."""
    linhas = _linhas_sql(_R_S3 / "conferencia_janela.sql")
    colunas = [l for l in linhas if re.match(r"COL(U(M(N)?)?)?\s", l, re.I)]
    assert colunas == ["COLUMN referencia FORMAT A34", "COLUMN solicitante FORMAT A16", "COLUMN status_codigo FORMAT A22",
                       "COLUMN campos_divergentes FORMAT A24", "COLUMN ref_aprovacao FORMAT A32",
                       "COLUMN status_sessao FORMAT A13", "COLUMN conclusao FORMAT A72 WORD_WRAPPED",
                       "COLUMN mensagem FORMAT A60 WORD_WRAPPED"], colunas
    assert "SET LINESIZE 400" in linhas


def test_g6_roteiro_t0_no_inicio_e_leitura_da_conferencia():
    """G6 (B3, P1, P2): o t0 é gravado no início da janela, antes de qualquer SPOOL de evidência e da parte 2; o roteiro
    explica a referência, o status da sessão e a mensagem, e o passed com MARCADA segue a linha do desconhecido."""
    inicio = {c[0]: c for c in _passos()}["▶"]
    pos = [inicio[1].index(t) for t in ("`@t0_janela.sql`", "**antes** de qualquer `SPOOL` de evidência",
                                        "`@ops_kill_v2_migracao_parte2.sql`")]
    assert pos == sorted(pos), pos
    assert "(`SP2-0771`: já existe um `t0.sql`)" in inicio[2] and "anotado no `j_veredito.md`" in inicio[2]
    secao = _secao_criterios()
    for trecho in ["Ela lê o `t0.sql` da pasta da rodada", "a coluna `referencia` diz qual valeu",
                   "`status_sessao` (`KILLED` ou outro) e a `mensagem` da auditoria",
                   "Com o `t0.sql` da rodada (plano `1.11-janela-gemini`, G6), a lista parte do t0, que o DDL não move"]:
        assert trecho in secao, trecho
    passed = [l for l in secao.split("\n") if "`passed` (ENCERRADA)" in l]
    assert len(passed) == 1
    assert ("O pytest também dá `passed` com `MARCADA_PARA_KILL` (decisão P2 do plano `1.11-janela-gemini`): se a 7c "
            "mostrar `MARCADA, AINDA PRESENTE`, seguir a linha do `failed` desconhecido") in passed[0]


# --- Plano 1.11-janela-gemini, G7 (J-08 da revisão do Gemini): consultas da janela C exatas ---
def test_g7_c_audita_consultas_exatas():
    """G7 (J-08; M_J7): a auditoria filtra pela ref com '=', e a GV$SESSION pelo trio completo com '=' e AND; cada
    consulta exata e uma vez, e só essas duas."""
    normal = re.sub(r"\s+", " ", _sem_comentarios(_ler(_KILL / "C_audita.sql")))
    auditoria = ("SELECT status_codigo, campos_divergentes, alvo_username, "
                 "TO_CHAR(alvo_logon_time, 'YYYY-MM-DD HH24:MI:SS') AS alvo_logon "
                 "FROM ops_owner.ops_kill_audit WHERE ref_aprovacao = '&ref';")
    sessao = "SELECT inst_id, sid, serial#, status FROM gv$session WHERE inst_id = &inst_id AND sid = &sid AND serial# = &serial;"
    assert normal.count(auditoria) == 1, "consulta da auditoria alterada"
    assert normal.count(sessao) == 1, "consulta da GV$SESSION alterada"
    assert len(re.findall(r"\bSELECT\b", normal, re.I)) == 2
    assert normal.index(auditoria) < normal.index(sessao)


def test_g7_c_audita_carrega_e_exibe_os_valores_antes_das_consultas():
    """G7 (J-08): sentinelas, @defs.sql, @ref.sql e a exibição dos 4 valores vêm antes das consultas, nesta ordem."""
    linhas = _linhas_sql(_KILL / "C_audita.sql")
    assert [l for l in linhas if l.startswith("@")] == ["@defs.sql", "@ref.sql"]
    seq = ["DEFINE ref = NAO_DEFINIDO", "DEFINE inst_id = NAO_DEFINIDO", "DEFINE sid = NAO_DEFINIDO",
           "DEFINE serial = NAO_DEFINIDO", "@defs.sql", "@ref.sql"]
    i = linhas.index(seq[0])
    assert linhas[i:i + 6] == seq, linhas[i:i + 6]
    exibe = ["DEFINE ref", "DEFINE inst_id", "DEFINE sid", "DEFINE serial"]
    j = linhas.index("DEFINE ref")
    assert linhas[j:j + 4] == exibe and j > i + 5
    primeiro_select = next(n for n, l in enumerate(linhas) if l.upper().startswith("SELECT"))
    assert j + 4 <= primeiro_select


# --- Plano 1.11-janela-gemini, G8 (J-09 da revisão do Gemini): conclusão do R-S3 exata ---
def test_g8_r_s3_filtro_da_ref_nas_duas_consultas_da_auditoria():
    """G8 (J-09; M_J11): o filtro pela ref aparece nas DUAS consultas da auditoria (a lista e a da conclusão)."""
    normal = re.sub(r"\s+", " ", _sem_comentarios(_ler(_R_S3 / "conferencia_r_s3.sql")))
    assert normal.count("WHERE ref_aprovacao = '&ref'") == 2
    assert normal.upper().count("FROM OPS_OWNER.OPS_KILL_AUDIT") == 2


def test_g8_r_s3_conclusao_exata_e_na_ordem():
    """G8 (J-09; M_J11, M_J12): a consulta da conclusão é exata. Ordem dos WHEN: unicidade, sem registro, ENCERRADA e
    MARCADA, ERRO_ORACLE e só depois a sessão viva (ERRO_ORACLE com sessão viva não vira recusa). O status da sessão é
    exibido sem entrar na classificação."""
    normal = re.sub(r"\s+", " ", _sem_comentarios(_ler(_R_S3 / "conferencia_r_s3.sql")))
    conclusao = (
        "SELECT a.linhas AS linhas_auditoria, a.status AS status_auditoria, s.presente AS sessao_presente, "
        "s.status AS status_sessao, CASE "
        "WHEN a.linhas > 1 THEN 'MAIS DE UMA LINHA PARA A REF: investigar' "
        "WHEN a.linhas = 0 AND s.presente = 1 THEN 'SEM REGISTRO, SESSAO VIVA: tratar como NAO ENCERRADA e investigar' "
        "WHEN a.linhas = 0 AND s.presente = 0 THEN 'SEM REGISTRO, SESSAO AUSENTE: investigar (saiu por outro caminho?)' "
        "WHEN a.status IN ('ENCERRADA', 'MARCADA_PARA_KILL') AND s.presente = 0 THEN 'ENCERRADA' "
        "WHEN a.status IN ('ENCERRADA', 'MARCADA_PARA_KILL') AND s.presente = 1 "
        "THEN 'MARCADA, AINDA PRESENTE: repetir em 1 minuto' "
        "WHEN a.status = 'ERRO_ORACLE' THEN 'ERRO_ORACLE: ler a mensagem da auditoria; decisao do operador' "
        "WHEN s.presente = 1 THEN 'NAO ENCERRADA (recusa do pacote, sessao viva)' "
        "ELSE 'NAO ENCERRADA PELO PACOTE (recusa); sessao ja ausente por outro caminho' END AS conclusao "
        "FROM (SELECT COUNT(*) AS linhas, MAX(status_codigo) AS status "
        "FROM ops_owner.ops_kill_audit WHERE ref_aprovacao = '&ref') a, "
        "(SELECT COUNT(*) AS presente, MAX(status) AS status FROM gv$session "
        "WHERE inst_id = &inst_id AND sid = &sid AND serial# = &serial) s;")
    assert normal.count(conclusao) == 1, "consulta da conclusão do R-S3 alterada"
    caso = normal[normal.index("CASE WHEN a.linhas > 1"):normal.index("END AS conclusao")]
    assert "s.status" not in caso and "KILLED" not in caso
    colunas = [l for l in _linhas_sql(_R_S3 / "conferencia_r_s3.sql") if re.match(r"COL(U(M(N)?)?)?\s", l, re.I)]
    assert colunas == ["COLUMN status_sessao FORMAT A13"], colunas


# --- Plano 1.11-janela-gemini, G9 (J-07 da revisão do Gemini): gerador do R-S3 ---
def _codigo_ps1():
    ps1 = _ler(_R_S3 / "gera_defs_r_s3.ps1")
    return [l.strip() for l in ps1.split("\n") if l.strip() and not l.lstrip().startswith("#")]


def test_g9_gerador_padrao_pega_a_ultima_desconhecida():
    """G9 (M_J13): sem -IdIntervencao, o ramo else escolhe a ÚLTIMA RESULTADO desconhecida; nenhum -First no gerador."""
    linhas = _codigo_ps1()
    i = linhas.index("} else {")
    assert linhas[i - 1] == "}" and linhas[i + 2] == "}"
    assert linhas[i + 1] == ("$alvo = $resultados | Where-Object { $_.resultado_desconhecido -eq $true } "
                             "| Select-Object -Last 1"), linhas[i + 1]
    assert not any(re.search(r"-First\b", l) for l in linhas)


def test_g9_gerador_com_id_aceita_resultado_e_depois_so_a_intencao():
    """G9 (J-07 (1)): com -IdIntervencao, a última RESULTADO da ref; sem ela, só a INTENCAO da mesma ref (nunca outra
    fase, como a RECUSA_PRE_HITL, que tem id de evento)."""
    linhas = _codigo_ps1()
    i = linhas.index("if ($IdIntervencao) {")
    assert linhas[i:i + 6] == [
        "if ($IdIntervencao) {",
        "$alvo = $resultados | Where-Object { $_.id_intervencao -eq $IdIntervencao } | Select-Object -Last 1",
        "if ($null -eq $alvo) {",
        "$alvo = $registros | Where-Object { $_.fase -eq \"INTENCAO\" -and $_.id_intervencao -eq $IdIntervencao } "
        "| Select-Object -Last 1",
        "}",
        "} else {"], linhas[i:i + 6]
    assert "$resultados = @($registros | Where-Object { $_.fase -eq \"RESULTADO\" })" in linhas
    assert not any("RECUSA_PRE_HITL" in l for l in linhas)
    j = linhas.index("if ($alvo.fase -eq \"INTENCAO\") {")
    assert linhas[j + 1] == ("Write-Warning \"Sem linha RESULTADO desta intervencao no log (queda ou falha de registro): o "
                             "resultado so se sabe pela auditoria (conferencia_r_s3.sql).\""), linhas[j + 1]


def test_g9_linha_invalida_ignorada_com_aviso_e_numero():
    """G9 (J-07 (2)): cada linha é convertida isoladamente; a inválida é ignorada e avisada com o número da linha,
    sem derrubar o gerador; o modo padrão avisa que a desconhecida mais recente pode ser a ignorada."""
    linhas = _codigo_ps1()
    assert "try { $reg = $texto | ConvertFrom-Json } catch { $ignoradas += $n; continue }" in linhas
    assert not any("ForEach-Object { $_ | ConvertFrom-Json }" in l for l in linhas)
    assert ('Write-Warning "Linha $i do log ignorada: JSON invalido ou truncado. Se for a intervencao procurada, rodar '
            'com -IdIntervencao <ref>."') in linhas
    j = linhas.index("if ($ignoradas.Count -gt 0 -and -not $IdIntervencao) {")
    assert linhas[j + 1] == ("Write-Warning \"Com linha ignorada, a desconhecida mais recente pode ser ela: conferir a hora "
                             "local contra a tela ou o e-mail e, se nao bater, usar -IdIntervencao.\""), linhas[j + 1]
    k = linhas.index("foreach ($i in $ignoradas) {")
    assert linhas[k + 1].startswith("Write-Warning \"Linha $i do log ignorada:") and linhas[k + 2] == "}"
    assert "$ErrorActionPreference = \"Stop\"" in linhas


def test_g9_hora_local_calculada_do_texto_bruto():
    """G9 (J-07 (3)): o timestamp sai do texto bruto da linha (não do objeto, que o PowerShell 7 converte), em UTC e em
    hora local, igual no 5.1 e no 7."""
    linhas = _codigo_ps1()
    assert "if ($alvo._texto -match '\"timestamp\"\\s*:\\s*\"([^\"]+)\"') { $bruto = $Matches[1] }" in linhas
    assert ("if ($bruto) { $local = [DateTimeOffset]::Parse($bruto, [Globalization.CultureInfo]::InvariantCulture)"
            ".ToLocalTime().ToString(\"yyyy-MM-dd HH:mm:ss zzz\") }") in linhas
    saida = [l for l in linhas if l.startswith('"r_s3_defs.sql gerado a partir de:')]
    assert len(saida) == 1 and "timestamp (log, UTC)=$bruto, hora local=$local" in saida[0]
    assert not any("$alvo.timestamp" in l for l in linhas)


def test_g9_roteiro_hora_local_linha_ignorada_e_intencao():
    """G9: o passo 1 do R-S3 manda comparar pela hora local e usar -IdIntervencao com linha ignorada ou sem RESULTADO."""
    texto = _ler_roteiro()
    secao = texto[texto.index("## Resultado desconhecido (R-S3)"):texto.index("## Parte 1 já aplicada")]
    for trecho in ["a comparação é pela **hora local**", "Se o gerador avisar **linha ignorada**",
                   "o gerador usa a INTENCAO da mesma intervenção e avisa: o resultado vem só da auditoria"]:
        assert trecho in secao, trecho


# --- Plano 1.11-janela-gemini, C7 (F1, F2, F3 e F5 do seguranca): roteiro e textos ---
def _corpo_rollback_passo1():
    texto = _ler_roteiro()
    rollback = texto[texto.index("## Rollback (implantacao.md §4)"):]
    return rollback[rollback.index("1. **Desligar o gate:**"):rollback.index("2. **Conferência da janela salva**")]


def test_c7_f1_filtro_de_processos_acha_todas_as_subidas():
    """C7 F1 (J-03 (3)): o padrão do filtro de processos acha a CLI subida como módulo ou como arquivo (src/main.py põe
    a raiz no sys.path) e a Web, e não acha o pytest."""
    padroes = re.findall(r"\$_\.CommandLine -match '([^']+)'", _corpo_rollback_passo1())
    assert len(padroes) == 1, padroes
    rx = re.compile(padroes[0], re.IGNORECASE)
    for cmd in ["python -m src.main", r"python src\main.py", r'"C:\venv\Scripts\python.exe" c:/proj/src/main.py',
                "python main.py", "streamlit run app.py", r"python -m streamlit run C:\x\app.py"]:
        assert rx.search(cmd), cmd
    assert not rx.search("python -m pytest -q tests/test_oracle_kill.py")


def test_c7_f2_passo6_confere_processos_e_vscode_como_o_rollback():
    """C7 F2 (J-01 (b)): o passo 6 confere também processos antigos e o terminal do VS Code, pelas conferências do
    passo 1 do rollback, na raiz do projeto; o Select-String falha fechado e cobre a raiz do Workspace."""
    p6 = {c[0]: c for c in _passos()}["6"]
    assert ("**na raiz do projeto, também as conferências de processos e do terminal do VS Code do passo 1 da seção "
            "Rollback**") in p6[2]
    assert "só aparecem os processos da CLI e da Web subidos no passo 3 (`CreationDate`)" in p6[2]
    assert "nenhum `settings.json` cita a variável" in p6[2]
    corpo = _corpo_rollback_passo1()
    sel = re.findall(r"`Select-String [^`]+`", corpo)
    assert len(sel) == 1 and sel[0].endswith("-ErrorAction Stop`"), sel
    for caminho in [r'"$env:APPDATA\Code\User\settings.json"', r'".vscode\settings.json"',
                    r'"..\..\.vscode\settings.json"']:
        assert caminho in sel[0], caminho
    # C7 restrita (A2): saída escrita para arquivo que não existe de fato, só com o diretório certo provado.
    assert (r"Se o erro se repetir com `Test-Path src\main.py` True (diretório certo), o caminho cujo `Test-Path` der "
            "False não existe e não injeta a variável: tirá-lo do `-Path`, repetir e anotar no `j_veredito.md`") in corpo


def test_c7_f5_textos_atualizados_depois_do_g1_e_do_g6():
    """C7 F5: a C sem ref.sql/defs.sql encerra por erro de arquivo (G1); a conferência da janela parte do t0 (G6)."""
    texto = _ler_roteiro()
    assert ("Se a C encerrar com erro de arquivo (sem `ref.sql` ou `defs.sql`, pelo cabeçalho comum) ou mostrar "
            "`NAO_DEFINIDO`") in texto
    assert "Se a C mostrar `NAO_DEFINIDO`" not in texto
    assert ("lista toda tentativa registrada desde o t0 da rodada (`t0.sql` da pasta) ou, sem ele, desde a instalação "
            "do pacote (âncora `LAST_DDL_TIME`)") in texto
    c = _ler(_KILL / "C_audita.sql")
    assert "as consultas falham ou nao acham linha" not in c and "o @ falha e o cabecalho comum (G1) encerra" in c


# --- Plano 1.11-ensaio-geral-ajustes, passo 4 (AJ3, AJ4): pre_ambiente.ps1 e a ordem CLI -> Web no passo 9 ---
_PRE = _SQLV2 / "janela" / "pre" / "pre_ambiente.ps1"
# Cmdlets e atalhos que leem, copiam ou executam conteúdo; nenhum pode aparecer no script inteiro.
_LEITORES = r"\b(Get-Content|Select-String|Get-FileHash|Copy-Item|Import-\w+|Invoke-\w+|Start-Process|type|cat|gc|sls|cp|copy|more|iex)\b"
# Cmdlets que mudam o ambiente: o script é só leitura.
_ESCRITORES = r"\b(Set-\w+|New-\w+|Remove-\w+|Stop-\w+|Add-\w+|Clear-\w+|Out-File|Rename-\w+|Move-\w+|setx)\b|SetEnvironmentVariable|&\s*['\"]?\S*sqlplus"


def _codigo_pre(texto=None):
    texto = _ler(_PRE) if texto is None else texto
    return [l.strip() for l in texto.split("\n") if l.strip() and not l.lstrip().startswith("#")]


def _violacoes_conn(texto):
    """Linhas do script que citam conn_ e fazem algo além de Test-Path (cmdlet, atalho, .NET, pipe, @ do SQL*Plus)."""
    achadas = []
    for linha in _codigo_pre(texto):
        if "conn_" not in linha:
            continue
        sem = linha.replace("Test-Path", "")
        if (re.search(r"\b[A-Za-z]+-[A-Za-z]+\b", sem) or re.search(r"[@\[|]", sem) or re.search(_LEITORES, sem)
                or "Test-Path" not in linha):
            achadas.append(linha)
    return achadas


def test_p4_pre_ambiente_so_em_ascii():
    assert all(b <= 0x7F for b in _PRE.read_bytes())


def test_p4_pre_ambiente_um_item_por_linha_com_ok_e_falha():
    """P4: a função Item imprime OK ou FALHA (AUSENTE nos scripts de conexão) e a saída tem uma linha por item."""
    codigo = "\n".join(_codigo_pre())
    assert "Write-Host ('OK     ' + $rotulo)" in codigo and "Write-Host ($rotuloFalha + ' ' + $rotulo)" in codigo
    assert "$rotuloFalha = 'FALHA'" in codigo
    itens = [l for l in _codigo_pre() if l.startswith("Item '")]
    rotulos = [re.match(r"Item '([^']+)'", l).group(1) for l in itens]
    assert rotulos == [
        "ollama instalado", "ollama list tem qwen2.5:7b", "porta 11434 escutando so em loopback",
        "conn_startupadmin.sql", "conn_startup_diag.sql", "conn_startup_kill.sql", "nenhum sqlplus.exe aberto",
        "snapshot do HF na revisao fixa", "config.toml com server.address em loopback", "config.toml com server.port 8501",
        "STREAMLIT_SERVER_ADDRESS ausente no shell", "STREAMLIT_SERVER_ADDRESS ausente em User",
        "STREAMLIT_SERVER_ADDRESS ausente em Machine",
        # Plano 1.11-residuais-9b, C3: item novo (a lista cresce; nenhum item anterior sai nem muda).
        "nenhuma variavel STREAMLIT_* em shell, User e Machine"], rotulos
    assert "exit 1" in codigo and "exit 0" in codigo


def test_p4_pre_ambiente_confere_ollama_porta_e_sqlplus():
    codigo = "\n".join(_codigo_pre())
    assert "Get-Command ollama" in codigo and "& ollama list" in codigo and r"^qwen2\.5:7b\s" in codigo
    assert "Get-NetTCPConnection -State Listen -LocalPort 11434" in codigo
    assert "$_.LocalAddress -notin '127.0.0.1', '::1'" in codigo
    # Sem listener também é FALHA (a resposta vazia não pode passar).
    assert "($escuta.Count -ge 1) -and ($foraDoLoopback.Count -eq 0)" in codigo
    assert "Get-Process -Name sqlplus" in codigo and "$p.Id" in codigo and "$p.StartTime.ToString('yyyy-MM-dd HH:mm')" in codigo


def test_p4_pre_ambiente_snapshot_do_hf_montado_na_execucao_sem_usuario_fixo():
    """P4 (AJ10): a revisão é a do código, o caminho vem do HF_HOME (ou do perfil lido na execução) e nada é fixo."""
    texto = _ler(_PRE)
    fonte = (_RAIZ / "src" / "tools" / "rag_search.py").read_text(encoding="utf-8")
    revisao = re.search(r'EMBEDDING_MODEL_REVISAO = "([0-9a-f]{40})"', fonte).group(1)
    assert f"$revisao = '{revisao}'" in texto
    assert "$hfHome = $env:HF_HOME" in texto and "Join-Path $env:USERPROFILE" in texto
    assert r"hub\models--sentence-transformers--all-MiniLM-L6-v2\snapshots\\" .replace("\\\\", "\\") in texto
    assert "Test-Path -LiteralPath $snapshot -PathType Container" in texto
    assert not re.search(r"Users[\\/]", texto) and not re.search(r"[A-Za-z]:\\Users", texto, re.I)
    assert "ReadAllText" not in "\n".join(l for l in _codigo_pre() if "$snapshot" in l)


def test_p4_pre_ambiente_streamlit_config_e_variavel_em_shell_user_e_machine():
    """P4 (AJ8, item Ambiente do passo 1): config.toml em loopback com a porta e a variável ausente nos 3 escopos."""
    texto = _ler(_PRE)
    assert (_PRE.parent / ("../" * 6)).resolve() == _RAIZ  # a raiz que o script monta é a do projeto
    assert "Join-Path $PSScriptRoot '..\\..\\..\\..\\..\\..'" in texto
    assert "'.streamlit\\config.toml'" in texto and "Item 'config.toml com server.address em loopback' ($endereco -in '127.0.0.1', '::1')" in texto
    assert "(?ms)^\\[server\\]" in texto and "port\\s*=\\s*8501" in texto
    for escopo, rotulo in (("Process", "no shell"), ("User", "em User"), ("Machine", "em Machine")):
        linha = f"Item 'STREAMLIT_SERVER_ADDRESS ausente {rotulo}' ([string]::IsNullOrEmpty([Environment]::GetEnvironmentVariable('STREAMLIT_SERVER_ADDRESS', '{escopo}')))"
        assert linha in texto, escopo


def test_c3_pre_ambiente_falha_com_qualquer_variavel_streamlit():
    """Plano 1.11-residuais-9b, C3: qualquer STREAMLIT_* (não só a do endereço) nos 3 escopos dá FALHA, sem valor na saída."""
    texto = _ler(_PRE)
    assert ("$streamlitVars = @(foreach ($escopo in 'Process', 'User', 'Machine') { [Environment]::GetEnvironmentVariables"
            "($escopo).Keys | Where-Object { $_ -like 'STREAMLIT_*' } })") in texto
    assert "Item 'nenhuma variavel STREAMLIT_* em shell, User e Machine' ($streamlitVars.Count -eq 0)" in texto
    motor = shutil.which("pwsh") or shutil.which("powershell")
    if motor is None:
        pytest.skip("PowerShell ausente nesta máquina")
    env = {k: v for k, v in os.environ.items() if k != "ORACLE_SANDBOX"}
    env["STREAMLIT_SERVER_ENABLE_AGENT_API"] = "valor_que_nao_pode_aparecer"
    res = subprocess.run([motor, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(_PRE)], capture_output=True,
                         text=True, encoding="utf-8", errors="replace", timeout=120, env=env)
    assert "FALHA nenhuma variavel STREAMLIT_* em shell, User e Machine" in res.stdout, res.stdout
    assert "valor_que_nao_pode_aparecer" not in res.stdout + res.stderr
    assert res.returncode == 1


def test_p4_pre_ambiente_so_leitura_e_nunca_le_os_scripts_de_conexao():
    """P4 (correção 5 do coordenador): os 3 scripts de conexão só por Test-Path; nenhum leitor no script inteiro; sem
    cmdlet que grave, mude variável ou chame o SQL*Plus."""
    texto = _ler(_PRE)
    codigo = "\n".join(_codigo_pre())
    conn = [l for l in _codigo_pre() if "conn_" in l]
    assert len(conn) == 3 and all(l.startswith("Item 'conn_") and l.endswith("'AUSENTE'") for l in conn), conn
    assert all("(Test-Path -LiteralPath ($dirConexao + 'conn_" in l for l in conn), conn
    assert _violacoes_conn(texto) == []
    assert re.findall(_LEITORES, codigo) == [], re.findall(_LEITORES, codigo)
    assert re.findall(_ESCRITORES, codigo) == [], re.findall(_ESCRITORES, codigo)
    assert not re.search(r"@\s*['\"]?([A-Za-z]:\\|\$dirConexao)", codigo)  # nenhum @ do SQL*Plus sobre os scripts


@pytest.mark.parametrize("de,para", [
    ("(Test-Path -LiteralPath ($dirConexao + 'conn_startup_kill.sql'))",
     "((Get-Content ($dirConexao + 'conn_startup_kill.sql')) -ne $null)"),
    ("(Test-Path -LiteralPath ($dirConexao + 'conn_startup_diag.sql'))",
     "((Test-Path -LiteralPath ($dirConexao + 'conn_startup_diag.sql')) -and (Get-Item ($dirConexao + 'conn_startup_diag.sql')))"),
    ("(Test-Path -LiteralPath ($dirConexao + 'conn_startupadmin.sql'))",
     "(Test-Path -LiteralPath ($dirConexao + 'conn_startupadmin.sql')) | Get-FileHash"),
    ("(Test-Path -LiteralPath ($dirConexao + 'conn_startupadmin.sql'))",
     "([IO.File]::Exists($dirConexao + 'conn_startupadmin.sql'))"),
    ("(Test-Path -LiteralPath ($dirConexao + 'conn_startup_kill.sql'))",
     "(cat ($dirConexao + 'conn_startup_kill.sql'))"),
])
def test_p4_varredura_de_conn_reprova_outro_cmdlet_na_linha(de, para):
    """P4: o verificador aceita o script real e reprova a linha com conn_ que use outro cmdlet, atalho ou .NET."""
    texto = _ler(_PRE)
    assert de in texto
    assert _violacoes_conn(texto) == []
    assert len(_violacoes_conn(texto.replace(de, para, 1))) == 1


def test_p4_roteiro_pre_requisito_com_a_pre_checagem_do_ambiente():
    """P4 (AJ3): o pré-requisito 5 manda rodar o script, diz o que ele confere e o que fazer com FALHA."""
    texto = _ler_roteiro()
    ini = texto.index("5. **Pré-checagem do ambiente**")
    item = texto[ini:texto.index("\n", ini)]
    for trecho in [r"`docs\entregas\1.11\sqlv2\janela\pre\pre_ambiente.ps1`", "só leitura",
                   "**nenhuma linha pode ser `FALHA` ou `AUSENTE`**", "só por `Test-Path`", "nunca o conteúdo",
                   "`STREAMLIT_SERVER_ADDRESS` ausente no shell, em User e em Machine", "`.streamlit/config.toml`",
                   "nenhum `sqlplus.exe` aberto", "snapshot do HF na revisão fixa", "porta 11434 só em loopback"]:
        assert trecho in item, trecho
    assert texto.index("4. A2 em vigor") < ini < texto.index("- **Pré-checagem (2026-12-01 18:02")


def test_p4_roteiro_passo_9_cli_termina_antes_da_web_e_onde_esta_o_aviso():
    """P4 (AJ4): no passo 9 a CLI sobe e termina antes da Web (Ollama atende um pedido por vez); o aviso da Web fica
    acima do título e o log traz 'Canal: WEB'."""
    p9 = {c[0]: c for c in _passos()}["9"]
    assert "**Uma de cada vez, a CLI primeiro** (o Ollama atende um pedido por vez)" in p9[1]
    assert "a CLI sobe, mostra o aviso e **termina** (`exit`) **antes** de a Web subir" in p9[1]
    assert p9[1].index("**termina**") < p9[1].index("`streamlit run app.py --server.address 127.0.0.1 --server.port 8501`")
    assert "**acima do título** da página" in p9[2] and 'com "Canal: WEB"' in p9[2]
    assert "HABILITADO" in p9[2]


def test_p4_roteiro_todo_streamlit_run_com_endereco_e_porta():
    comandos = re.findall(r"streamlit run[^`|\r\n]*", _ler_roteiro())
    assert comandos and all(
        c.strip() == "streamlit run app.py --server.address 127.0.0.1 --server.port 8501" for c in comandos), comandos


# --- Plano 1.11-ensaio-geral-ajustes, passo 5 (AJ1, AJ2, AJ5, AJ6, AJ7): textos do roteiro e o pre_checagem.sql ---
_PRE_CHECAGEM = _SQLV2 / "janela" / "pre" / "pre_checagem.sql"


def _secao_roteiro(titulo):
    texto = _ler_roteiro()
    ini = texto.index(titulo)
    return texto[ini:texto.index("\n## ", ini + 3)]


def test_p5_aj1_pre_checagem_conecta_pela_conta_de_menor_privilegio():
    """AJ1 (3.2): o pre_checagem.sql conecta por conn_startup_diag.sql (STARTUP_DIAG), em uma só linha de conexão."""
    sql = _ler(_PRE_CHECAGEM)
    conexoes = [l for l in sql.split("\n") if "conn_" in l]
    assert conexoes == [r"@C:\app\oracle\conn_startup_diag.sql"], conexoes
    assert "conn_modelo" not in sql and "conn_modelo" not in _ler_roteiro()


def test_p5_aj1_roteiro_nomeia_os_tres_scripts_por_conta_e_o_que_cada_um_roda():
    secao = _secao_roteiro("## Contas e scripts de conexão")
    linhas = {}
    for l in secao.split("\n"):
        if l.startswith("| `conn_"):
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            linhas[c[0]] = (c[1], c[2])
    assert set(linhas) == {"`conn_startup_diag.sql`", "`conn_startupadmin.sql`", "`conn_startup_kill.sql`"}, linhas
    conta, uso = linhas["`conn_startup_diag.sql`"]
    assert conta == "STARTUP_DIAG" and "pré-checagem" in uso and "janela A" in uso
    conta, uso = linhas["`conn_startupadmin.sql`"]
    assert conta == "STARTUPADMIN" and "▶" in uso and "rollback" in uso and "conferências" in uso
    conta, uso = linhas["`conn_startup_kill.sql`"]
    assert conta == "STARTUP_KILL" and "janela B" in uso
    assert "fora do repositório" in secao and "não é lido" in secao


def test_p5_aj2_passo_8_espera_21_passed_e_1_skipped():
    passo8 = {c[0]: c for c in _passos()}["8"]
    assert passo8[2] == "**21 passed e 1 skipped** (o teste que exige o v1)", passo8[2]
    assert "todos passed" not in _ler_roteiro()


def test_p5_aj5_ref_sql_antigo_so_leitura_da_sp2_0606_e_o_20004_e_do_bloco_isolado():
    secao = _secao_roteiro("## Chamada manual ao PKG (A2)")
    i = secao.index("**`ref.sql` antigo e só leitura**")
    par = secao[i:secao.index("\n", i)]
    for trecho in ["`SP2-0606`", '"No such file or directory"', "**antes** da chamada", "o pacote não é chamado",
                   "`ORA-20004`", "entre o `SPOOL OFF` e o `@ref.sql`", "bloco isolado"]:
        assert trecho in par, trecho


def test_p5_aj6_janela_propria_da_sessao_principal_e_um_pwsh_filho_por_passo_com_a_7c_entre_7_e_8():
    secao = _secao_roteiro("\n## Passos\n")
    i = secao.index("**Janela própria quando a sessão principal executa**")
    par = secao[i:secao.index("\n", i)]
    for trecho in ["**um processo `pwsh` filho por passo**", "somem quando ele termina", "nunca `setx` nem perfil",
                   "A **7c** roda entre o 7 e o 8"]:
        assert trecho in par, trecho


def test_p5_aj7_como_chamar_os_scripts_da_pasta_da_rodada():
    secao = _secao_roteiro("## Contas e scripts de conexão")
    i = secao.index("**Como chamar os scripts da janela a partir da pasta da rodada**")
    trecho = secao[i:]
    assert "**copiar** o script para a pasta da rodada e conferir o `sha256` **da cópia**" in trecho
    assert '`@"caminho completo do script"`' in trecho and "Get-FileHash" in trecho


# --- Plano 1.11-ensaio-geral-ajustes, passo 6 (AJ12): passo 9b opcional, kill de prova pelo agente ---
def _p9b():
    return {c[0]: c for c in _passos()}["9b"]


def _criterios_9b():
    return [l for l in _secao_criterios().split("\n") if l.startswith("| 9b |")]


def test_p6_aj12_9b_vem_depois_do_9_e_e_opcional():
    ordem = [c[0] for c in _passos()]
    assert ordem.index("9b") == ordem.index("9") + 1 and ordem[-1] == "9b"
    assert "(Opcional)" in _p9b()[1]


def test_p6_aj12_alvo_dedicado_startup_diag_aberto_pelo_operador():
    o = _p9b()[1]
    for trecho in ["janela SQL\\*Plus **própria**", "aberta pelo operador como STARTUP_DIAG", "`conn_startup_diag.sql`",
                   "`@A_gera_defs.sql` numa pasta nova", "inst_id, sid e serial", "**Nunca uma sessão de aplicação.**"]:
        assert trecho in o, trecho


def test_p6_aj12_pedido_pela_web_com_hitl_humano_e_comando_de_loopback():
    o = _p9b()[1]
    assert "pela Web" in o and "**aprovação HITL é humana**" in o and "nunca automática" in o
    assert "`streamlit run app.py --server.address 127.0.0.1 --server.port 8501`" in o


def test_p6_aj12_aviso_smtp_real_e_aviso_previo_aos_destinatarios_como_pre_requisito():
    o = _p9b()[1]
    for trecho in ["Pré-requisitos, sem eles o 9b não roda", "**avisou os destinatários de produção**",
                   "antes da janela", "com a data e a hora previstas",
                   "**a notificação SMTP é real e vai para os destinatários de produção**"]:
        assert trecho in o, trecho


def test_p6_aj12_orcamento_de_12_min_fora_dos_30_da_janela():
    o = _p9b()[1]
    assert "cerca de **12 min, fora dos 30 min da janela**" in o
    assert "porque vem depois do ■ e do 8" in o


def test_p6_aj12_conferencias_do_9b():
    c = _p9b()[2]
    for trecho in ["`INTENCAO` e `RESULTADO` no `kill_approval.log`", "auditoria pela `ref`", "**ORA-03113**",
                   "`conferencia_janela.sql` com o t0", "`T0 (t0.sql)`"]:
        assert trecho in c, trecho


def test_p6_aj12_criterios_para_abortar_sem_nova_tentativa_e_janela_do_alvo_fechada():
    linhas = _criterios_9b()
    assert len(linhas) == 2, linhas
    abortar = linhas[0]
    for trecho in ["**Abortar,** sem nova tentativa e com a janela do alvo fechada (`exit`)",
                   "o HITL não aparece em 12 min", "o alvo mostrado no HITL não é o da janela A",
                   "aparece \"resultado desconhecido\"", "a Web não mostra o aviso \"HABILITADO\"",
                   "seção \"Resultado desconhecido (R-S3)\""]:
        assert trecho in abortar, trecho


def test_c7_c1_ordem_do_aborto_do_9b_painel_web_e_so_depois_o_exit():
    """C7 (C1): o aborto recusa a pendência no painel e para a Web antes de fechar a janela do alvo."""
    abortar = _criterios_9b()[0]
    acao = abortar.split(" | ")[2]
    passos = ["(1) se houver cartão HITL, clicar **🛑 Abortar** no painel",
              # Gemini R5-07: a recusa é gravada antes da resposta do LLM.
              "não esperar o fim do spinner para seguir ao (2)",
              "(2) parar a Web (Ctrl+C)",
              # C5 (C7 restrita): sem listener, o cmdlet sem -ErrorAction dá erro, não saída vazia. Plano
              # 1.11-residuais-9b, R1: o -ErrorVariable separa o "não achei" (ObjectNotFound) de uma falha do CIM.
              "`Get-NetTCPConnection -State Listen -LocalPort 8501 -ErrorAction SilentlyContinue -ErrorVariable erros` "
              # Revisão delta do Gemini, D-05: no pwsh 7, imprimir $erros não mostra a categoria.
              "sem saída e `$erros.CategoryInfo.Category` vazio ou só `ObjectNotFound` (no pwsh 7, imprimir `$erros` "
              "não mostra a categoria)",
              "outra categoria é falha da conferência: parar e acionar o responsável",
              "também quando o HITL não apareceu",
              # R2: o processo dono da 8501 é conferido antes do Stop-Process.
              "`$p = Get-CimInstance Win32_Process -Filter \"ProcessId = <OwningProcess>\"; $p.Name; $p.CommandLine` "
              "tem de mostrar `python.exe` ou `streamlit.exe` com `app.py` na linha de comando",
              "só então `Stop-Process -Id <OwningProcess>` e conferir de novo",
              "outro processo: não parar e acionar o responsável",
              # C4 e C6 (e Gemini R5-04): as conferências rodam com o alvo aberto sempre que o ✅ pode ter sido clicado.
              "(2b) **sempre que o ✅ Aprovar Execução foi clicado, ou há dúvida se foi**",
              # C7 do passo 2, m2: a referência não se confunde com o (2) da própria ordem do aborto.
              "fazer as conferências (2), (3) e (4) da coluna \"Conferir\" da linha 9b dos passos",
              "**com a janela do alvo ainda aberta**",
              "com `-IdIntervencao <ref>`",
              "a `conferencia_janela.sql` salva em `j9b_conferencia_janela.txt`",
              "no máximo 3 repetições a cada 1 minuto",
              # Revisão delta do Gemini, D-01: o (2b) não refaz nem sobrescreve o que a linha 9b dos passos salvou.
              # C7 restrita do passo 2c: a guarda vale por conferência, e o teto de repetições é no total.
              "**cada conferência (2), (3) ou (4) que já rodou e foi salva pela linha 9b dos passos não se refaz**",
              "inclusive o `j9b_conferencia_r_s3.txt`",
              "**a que ainda não rodou roda agora**",
              "**até 3 no total, contando as já feitas**",
              "(3) só então o `exit` na janela do alvo",
              # Gemini R5-03: o passo 3 genérico da R-S3 ("ENCERRADA: seguir", repetir sem teto) não vale no 9b.
              "**Nenhuma conclusão autoriza nova tentativa no 9b:** o passo 3 da seção R-S3 não vale aqui"]
    for trecho in passos:
        assert acao.count(trecho) == 1, trecho
    posicoes = [acao.index(t) for t in passos]
    assert posicoes == sorted(posicoes), posicoes
    i_exit = passos.index("(3) só então o `exit` na janela do alvo")
    assert acao.index("`exit`") == posicoes[i_exit] + acao[posicoes[i_exit]:].index("`exit`")
    assert acao.index("Get-CimInstance") < acao.index("Stop-Process")
    assert acao.count("com a janela do alvo ainda aberta") == 1
    assert "a ação segue o passo 3" not in acao
    assert "essas conferências já rodaram" not in acao


def test_p6_aj12_nunca_rollback_automatico():
    abortar = _criterios_9b()[0]
    assert "**Nunca dispara o rollback do v2 automaticamente:**" in abortar
    assert "a janela já fechou no ■, com o passo 7 aprovado" in abortar
    texto = _ler_roteiro()
    assert "**Exceção: as linhas 9b** nunca disparam o rollback automaticamente" in texto


def test_p6_aj12_classificacao_pelo_d1_contrato_infra_e_na_duvida():
    classif = _criterios_9b()[1]
    assert "**classificar pelo critério D1**" in classif and "`1.11-ensaio-geral`, §5" in classif
    for trecho in ["**Contrato app↔PKG**", "PLS-00306", "ORA-06550", "ORA-04063", "ORA-06508",
                   "`p_status` fora das listas", "auditoria sem linha", "`status_codigo` inesperado",
                   "`campos_divergentes` não nulo", "**não é sucesso**",
                   "manter o v2 com o gate desligado", "**pela seção Rollback, na ordem 1 → 2 → 3**",
                   "**Infra ou LLM**", "fila do Ollama", "timeout antes de qualquer chamada",
                   "**não se repete no mesmo dia**", "**Na dúvida: conta como contrato.**"]:
        assert trecho in classif, trecho


def test_p6_aj12_registro_no_veredito_e_no_governanca_log_e_voltam_sem_o_gate():
    classif = _criterios_9b()[1]
    for trecho in ["**Registro:**", "a classe", "a evidência", "a decisão", "`j_veredito.md`", "`GOVERNANCA_LOG`",
                   "`conferencia_janela.sql` com o t0", "A CLI e a Web voltam a subir **sem o gate** até a decisão"]:
        assert trecho in classif, trecho


def test_p6_aj12_9b_nao_liga_o_gate_nem_o_sandbox_por_conta_propria():
    """O 9b usa o shell do passo 9: não define OPS_KILL_PKG_VERSAO nem ORACLE_SANDBOX."""
    o = _p9b()[1]
    assert not re.search(r"OPS_KILL_PKG_VERSAO\s*=|ORACLE_SANDBOX\s*=", o)
    assert "no mesmo shell do passo 9" in o


# --- Plano 1.11-residuais-9b, passo 2 com a emenda E1: achados R5-01 a R5-11 da revisão do Gemini ---
_ORACLE_DBA = _RAIZ / "src" / "tools" / "oracle_dba.py"


def _linha_163():
    linhas = [l for l in _secao_criterios().split("\n") if "**Exceção: as linhas 9b**" in l]
    assert len(linhas) == 1, linhas
    return linhas[0]


def _textos_9b():
    """Tudo o que o operador lê sobre o 9b: as 3 células da linha dos passos, as 2 linhas dos critérios e a 163."""
    return [_p9b()[1], _p9b()[2], *_criterios_9b(), _linha_163()]


def test_r5_prerequisito_smtp_registrado_antes_do_inicio():
    """R5-05: o aviso SMTP do 9b é pré-requisito no topo do roteiro, registrado antes do ▶, não só na linha 9b."""
    texto = _ler_roteiro()
    topo = texto[:texto.index("\n## ")]
    assert "o item 6 só vale quando a janela inclui o 9b" in topo
    item6 = [l for l in topo.split("\n") if l.startswith("  6. ")]
    assert len(item6) == 1, item6
    for trecho in ["**Só com o 9b**", "**registrado no `GOVERNANCA_LOG` antes do ▶**",
                   "com os destinatários e a data e a hora previstas", "Sem esse registro, a janela roda sem o 9b."]:
        assert trecho in item6[0], trecho
    o = _p9b()[1]
    assert "registrado no `GOVERNANCA_LOG` antes do ▶ (Pré-requisitos, item 6)" in o
    assert "a hora atual está dentro da faixa avisada" in o


def test_r5_alvo_dedicado_conferido_antes_do_aprovar():
    """R5-02 e R5-07: alvo de pasta vazia e local, defs.sql conferido, pedido e aprovação só humanos e 7 campos no cartão."""
    o = _p9b()[1]
    for trecho in ["numa pasta nova, **vazia e local, fora do OneDrive**",
                   "**Conferir na tela que o `defs.sql` não saiu vazio e traz as 7 linhas `DEFINE`, com `username` = "
                   "`STARTUP_DIAG`**",
                   "numa **única aba** em `http://127.0.0.1:8501`, **limpa** (**🗑️ Limpar Chat**, sem cartão HITL "
                   "pendente)",
                   "com **Ollama Local: Online** na barra lateral",
                   "o **📧 Alertas HITL** igual aos destinatários avisados",
                   "**com o inst_id, o sid e o serial do `defs.sql`**, nunca pelo botão **⚡ Testar Barreira HITL**",
                   "**Quem pede e quem aprova é o operador humano:** nem a sessão principal nem um script ou uma "
                   "automação de navegador digitam o pedido ou clicam no painel",
                   "**antes do ✅ Aprovar Execução**, conferir no cartão, contra o `defs.sql`, os **7 campos** (inst_id, "
                   "sid, serial#, Usuário Oracle `STARTUP_DIAG`, Programa, Máquina e Logon), a instância e o e-mail do "
                   "alerta",
                   "preencher a **Identificação do Aprovador** com o próprio nome",
                   "Qualquer campo diferente: linha 9b de aborto."]:
        assert o.count(trecho) == 1, trecho
    # Os 7 campos são os mesmos da identidade do alvo (NOMES, A_gera_defs.sql).
    assert len(NOMES) == 7
    assert o.index("**vazia e local") < o.index("**Pedido:**") < o.index("**antes do ✅ Aprovar Execução**")


def test_r5_ttl_do_cartao_no_texto_igual_ao_codigo():
    """R5-04: o roteiro avisa o TTL do cartão, e o número é o do código."""
    ttl = re.findall(r"^APROVACAO_TTL_SEGUNDOS = (\d+)$", _ORACLE_DBA.read_text(encoding="utf-8"), re.MULTILINE)
    assert ttl == ["300"], ttl
    assert "**O cartão expira em 5 min** (TTL de 300 s): depois disso, a aprovação vira TIMEOUT" in _p9b()[1]


def test_r5_conferencias_do_9b_pela_ref_com_o_alvo_aberto_e_na_ordem():
    """R5-01 e R5-03: ref do 9b sempre por -IdIntervencao, conferência na pasta da rodada cruzando ref e trio, MARCADA
    com teto de 3 repetições e o exit do alvo só no fim."""
    c = _p9b()[2]
    ordem = ["Na ordem, **com a janela do alvo ainda aberta**",
             "(1) a tela mostra o banner ✅",
             # C7 do passo 2, m1 e m5: o banner depende do LLM; o detalhe do SMTP é anotado.
             "que só aparece depois da resposta do LLM, e o operador anota o detalhe \"Notificação SMTP\" do banner",
             "(2) `INTENCAO` e `RESULTADO` no `kill_approval.log`",
             "pelo comando da seção \"Resultado desconhecido (R-S3)\" (última INTENCAO, trio igual ao `defs.sql`, hora "
             "do clique)",
             # Revisão delta do Gemini, D-02: o RESULTADO da ref é conferido na saída do gerador.
             "conferido na saída do gerador em (3): `fase=RESULTADO`; com `fase=INTENCAO`, falta o RESULTADO no log",
             "(3) na **pasta da rodada** (a do `t0.sql`)",
             "`conferencia_r_s3\\gera_defs_r_s3.ps1 -IdIntervencao <ref>` (**sempre com `-IdIntervencao`**)",
             "numa sessão SQL\\*Plus própria como STARTUPADMIN na mesma pasta",
             # D-04: a saída da R-S3 tem nome próprio.
             "`SPOOL j9b_conferencia_r_s3.txt`, `@conferencia_r_s3.sql` (só leitura) e `SPOOL OFF`",
             "(4) na mesma sessão e pasta, `SPOOL j9b_conferencia_janela.txt`, `@conferencia_janela.sql` e `SPOOL OFF`",
             "`inicio_da_lista` igual ao t0 anotado",
             "`ref_aprovacao` igual à `ref` do 9b, `inst_id`, `sid` e `serial_no` iguais ao `defs.sql`, "
             "`campos_divergentes` nulo e conclusão ENCERRADA",
             # m6: o texto final da conferencia_janela.sql fala do passo 7.
             "no 9b vale a linha com a `ref` do 9b",
             "repetir só as conferências a cada 1 minuto, **no máximo 3 repetições**",
             "sem novo pedido; ainda MARCADA depois da 3ª: Contrato app↔PKG",
             "(5) **ORA-03113** na janela do alvo",
             "(6) só então o `exit` na janela do alvo",
             "redação L57 antes de qualquer commit"]
    for trecho in ordem:
        assert c.count(trecho) == 1, trecho
    posicoes = [c.index(t) for t in ordem]
    assert posicoes == sorted(posicoes), posicoes
    assert c.count("`exit`") == 1
    assert "(`j9b_conferencia_r_s3_r2.txt` e `j9b_conferencia_janela_r2.txt`, `_r3` e `_r4`)" in c
    # M_D2 do Gemini: a coluna Saída inteira, e o prazo de 12 min explicado (D-04).
    assert _p9b()[4] == ("`j9b_kill_prova.txt`; `j9b_conferencia_r_s3.txt` e `j9b_conferencia_janela.txt` (e `_r2` a "
                         "`_r4`, se houver repetição)"), _p9b()[4]
    assert ("Os 12 min são o prazo para o cartão HITL aparecer; depois do ✅, as conferências seguem até um desfecho "
            "definido (até 3 min de spinner e até 3 repetições de 1 minuto).") in _p9b()[1]
    # Em todo o texto do 9b, o gerador só aparece com -IdIntervencao (sem ele, procura só desconhecidas antigas).
    for t in _textos_9b():
        assert not re.search(r"gera_defs_r_s3\.ps1(?! -IdIntervencao)", t), t[:120]


def _bloco_ref_da_web():
    secao = _secao_roteiro("## Resultado desconhecido (R-S3)")
    i = secao.index("**Achar a `ref` de uma intervenção da Web pelo log**")
    trecho = secao[i:]
    codigo = re.findall(r"```powershell\n(.*?)```", trecho, re.DOTALL)
    assert len(codigo) == 1, codigo
    return trecho, codigo[0]


def test_r5_r_s3_acha_a_ref_da_web_pela_ultima_intencao_sem_o_aprovador():
    trecho, codigo = _bloco_ref_da_web()
    for t in ["usado no passo 9b", "o gerador sem `-IdIntervencao` procura só desconhecidas",
              # C7 do passo 2, M2: o ConvertFrom-Json do pwsh 7 converte a hora; ela sai do texto bruto.
              "Mostra a hora como gravada no log (UTC) e a hora local calculada do texto bruto, como no gerador",
              "**Conferir o trio contra o `defs.sql` e a `hora_local` contra o clique no ✅.**",
              # m3: o log lido pelo comando tem de ser o da Web.
              "o responsável confere se a Web grava o log em outra pasta",
              "não escolher outra linha: anotar e acionar o responsável",
              # Revisão delta do Gemini, D-02 e M_D3.
              "O comando para no primeiro erro (log ausente, hora ilegível) sem mostrar nada; um aviso de **linha "
              "ignorada** quer dizer que a INTENCAO do 9b pode ser justamente a linha truncada: anotar e acionar o "
              "responsável.",
              "um `AGENTDBA_LOG_DIR` no `.env` vale para a Web e não para este shell",
              "apontar `$env:AGENTDBA_LOG_DIR` para ela neste shell antes do comando, e o gerador recebe a mesma pasta "
              "por `-Log <caminho do kill_approval.log>`",
              "os passos 1 e 2 acima rodam **sempre com `-IdIntervencao <ref>`**"]:
        assert t in trecho, t
    assert "Select-Object -Last 1" in codigo and "Format-List" in codigo
    assert "$ts = [regex]::Match($bruta, '\"timestamp\"" in codigo and "hora_utc_gravada = $ts" in codigo
    assert ".ToLocalTime()" in codigo and "Where-Object { $_.fase" not in codigo
    # D-02: o Stop vem no próprio bloco (o operador roda o mesmo que o teste) e a linha ignorada avisa com o número.
    assert codigo.startswith("$ErrorActionPreference = 'Stop'\n"), codigo[:60]
    assert 'Write-Warning -WarningAction Continue "Linha $n do log ignorada' in codigo
    assert "aprovador" not in codigo and "conn_" not in codigo
    assert not re.search(r"\b(Set-Content|Out-File|Add-Content|Remove-Item|New-Item|Set-Item)\b|>", codigo), codigo


@pytest.mark.parametrize("nome_motor", ["pwsh", "powershell"])
def test_r5_comando_da_ref_roda_e_mostra_a_ultima_intencao(tmp_path, nome_motor):
    """O comando do roteiro, rodado de verdade num log fictício: devolve a ref e o trio da última INTENCAO, ignora linha
    truncada e não mostra o aprovador. C7 restrita do passo 2, n2: no PowerShell 7 (que converte a hora no
    ConvertFrom-Json) e no 5.1."""
    _, codigo = _bloco_ref_da_web()
    motor = shutil.which(nome_motor)
    if motor is None:
        pytest.skip(f"{nome_motor} ausente nesta máquina")
    linhas = [
        {"timestamp": "2026-12-04T10:00:00+00:00", "fase": "INTENCAO", "id_intervencao": "1" * 32,
         "aprovador": "aprovador_antigo", "parametros": {"inst_id": 1, "serial": 222, "sid": 111}},
        {"timestamp": "2026-12-04T10:00:05+00:00", "fase": "RESULTADO", "id_intervencao": "1" * 32,
         "resultado_desconhecido": True, "parametros": {"inst_id": 1, "serial": 222, "sid": 111}},
        {"timestamp": "2026-12-04T11:00:00+00:00", "fase": "INTENCAO", "id_intervencao": "a" * 32,
         "aprovador": "aprovador_do_9b", "parametros": {"inst_id": 1, "serial": 888, "sid": 777}},
        {"timestamp": "2026-12-04T11:00:03+00:00", "fase": "RESULTADO", "id_intervencao": "a" * 32,
         "resultado_desconhecido": False, "parametros": {"inst_id": 1, "serial": 888, "sid": 777}},
    ]
    texto = "\n".join(json.dumps(l) for l in linhas) + "\n{\"fase\": \"INTENCAO\", \"id_interv"
    (tmp_path / "kill_approval.log").write_text(texto, encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k != "ORACLE_SANDBOX"}
    env["AGENTDBA_LOG_DIR"] = str(tmp_path)
    script = tmp_path / "ref.ps1"
    script.write_text(codigo, encoding="utf-8-sig")
    res = subprocess.run([motor, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script)], capture_output=True,
                         text=True, encoding="utf-8", errors="replace", timeout=120, env=env, cwd=tmp_path)
    assert res.returncode == 0, res.stderr
    assert "a" * 32 in res.stdout and "1" * 32 not in res.stdout, res.stdout
    # M2: a hora gravada aparece literal (UTC) e a local é a do texto bruto, não a já convertida pelo pwsh 7.
    assert "2026-12-04T11:00:00+00:00" in res.stdout, res.stdout
    local = datetime.fromisoformat("2026-12-04T11:00:00+00:00").astimezone().strftime("%Y-%m-%d %H:%M:%S")
    assert local in res.stdout, (local, res.stdout)
    assert "777" in res.stdout and "888" in res.stdout, res.stdout
    assert "aprovador" not in res.stdout, res.stdout
    # D-02: a linha truncada do fim do log avisa com o número (aqui a 5ª), sem mudar a escolha.
    assert "Linha 5 do log ignorada" in res.stdout + res.stderr, (res.stdout, res.stderr)


@pytest.mark.parametrize("nome_motor", ["pwsh", "powershell"])
@pytest.mark.parametrize("caso", ["log_ausente", "intencao_sem_hora"])
def test_p2c_comando_da_ref_para_sem_mostrar_outra_intencao(tmp_path, nome_motor, caso):
    """C7 restrita do passo 2c (D-02): com o Stop no bloco, log ausente ou INTENCAO nova com hora ilegível param o
    comando (rc diferente de 0) sem mostrar a INTENCAO antiga."""
    _, codigo = _bloco_ref_da_web()
    motor = shutil.which(nome_motor)
    if motor is None:
        pytest.skip(f"{nome_motor} ausente nesta máquina")
    pasta = tmp_path / "logs"
    pasta.mkdir()
    if caso == "intencao_sem_hora":
        linhas = [
            {"timestamp": "2026-12-04T10:00:00+00:00", "fase": "INTENCAO", "id_intervencao": "1" * 32,
             "parametros": {"inst_id": 1, "serial": 222, "sid": 111}},
            {"timestamp": "hora-ilegivel", "fase": "INTENCAO", "id_intervencao": "a" * 32,
             "parametros": {"inst_id": 1, "serial": 888, "sid": 777}},
        ]
        (pasta / "kill_approval.log").write_text("\n".join(json.dumps(l) for l in linhas) + "\n", encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k != "ORACLE_SANDBOX"}
    env["AGENTDBA_LOG_DIR"] = str(pasta)
    script = tmp_path / "ref.ps1"
    script.write_text(codigo, encoding="utf-8-sig")
    res = subprocess.run([motor, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script)], capture_output=True,
                         text=True, encoding="utf-8", errors="replace", timeout=120, env=env, cwd=tmp_path)
    assert res.returncode != 0, (res.returncode, res.stdout)
    assert "1" * 32 not in res.stdout and "a" * 32 not in res.stdout, res.stdout


def test_r5_gatilhos_de_aborto_cobrem_os_desfechos_reais_da_web():
    """R5-04 e R5-05: os desfechos que não dizem "resultado desconhecido" também abortam, sem nova tentativa."""
    situacao = _criterios_9b()[0].split(" | ")[1]
    for trecho in ["(`exit`) só no fim da ordem ao lado",
                   "o turno termina sem cartão HITL (recusa antes do HITL, resposta só em texto ou o Gemini no lugar do "
                   "Ollama)",
                   "(algum dos 7 campos ou a instância diferente do `defs.sql`)",
                   "o cartão expira (\"Aprovação expirada\", TIMEOUT), e aí **não** se segue o \"Peça ao agente para "
                   "reconsultar a sessão\" da tela",
                   "aparece \"resultado desconhecido\", \"estado desconhecido\", \"NÃO executada\" ou \"a linha "
                   "RESULTADO não foi gravada\"",
                   "a Web trava (spinner por mais de 3 min depois do ✅, porque o banner depende da resposta do "
                   "LLM), cai, é parada ou a página é recarregada (F5) depois do ✅",
                   "o banner ✅ aparece, mas as conferências da linha 9b dos passos não fecham como ENCERRADA",
                   "falta o registro do aviso SMTP, o 📧 Alertas HITL difere dos destinatários avisados ou a hora saiu "
                   "da faixa avisada"]:
        assert situacao.count(trecho) == 1, trecho


def test_r5_textos_da_tela_citados_existem_no_app():
    """Os textos da tela que o roteiro manda reconhecer existem no app.py (um rótulo renomeado quebraria o gatilho)."""
    app = (_RAIZ / "app.py").read_text(encoding="utf-8")
    for rotulo in ["Peça ao agente para reconsultar a sessão", "Aprovação expirada", "estado desconhecido",
                   "NÃO executada", "a linha RESULTADO não foi gravada", "🗑️ Limpar Chat", "⚡ Testar Barreira HITL",
                   "✅ Aprovar Execução", "🛑 Abortar", "📧 **Alertas HITL:**", "**Ollama Local:** Online",
                   "Identificação do Aprovador", "executada com sucesso"]:
        assert rotulo in app, rotulo


def test_r5_classificacao_d1_mapeia_os_eventos_e_retomada_em_shell_limpo():
    """R5-06 e R5-09: os eventos novos no D1, INVALID sem 'manter o v2', retomada fora do shell do passo 9 e o arquivo
    do rollback depois do 9b."""
    classif = _criterios_9b()[1]
    for trecho in ["\"resultado desconhecido\" ou \"estado desconhecido\", a linha RESULTADO não gravada, queda, trava "
                   "(spinner) ou F5 depois do ✅, MARCADA depois da 3ª repetição, `ERRO_ORACLE`, `SEM REGISTRO` ou `MAIS DE UMA "
                   "LINHA` na R-S3",
                   "`ALVO_ALTERADO`, `ALVO_DIVERGENTE`, `ERRO_PRE_KILL` ou `ALVO_AUSENTE_NO_KILL`",
                   "**Pacote INVALID** (ORA-04063, ORA-06508 ou `status` INVALID na 1ª consulta da "
                   "`conferencia_janela.sql`)",
                   # Revisão delta do Gemini, D-03.
                   "aborto antes do ✅ sem chamada ao pacote, como o alvo divergente no cartão, a falta do aviso "
                   "\"HABILITADO\" ou do pré-requisito SMTP",
                   "e a retomada sem o gate abaixo vale também aqui, porque o 9b terminou",
                   "a saída é o rollback e não a recompilação manual, "
                   "sem a opção de manter o v2",
                   "a proibição de GRANT, REVOKE, `ALTER PACKAGE … COMPILE` e DDL vale até a decisão do responsável",
                   "TIMEOUT do cartão", "`KILL_DESABILITADO` (a Web subiu sem o gate)",
                   "`FALHA_LOG_APROVACAO`, em que a aprovação não foi gravada e o pacote não foi chamado",
                   "**SMTP:**", "pede um aviso de acompanhamento",
                   "fechar o shell do passo 9, onde a variável do gate ficou definida, subir num shell novo sem ela",
                   "conferir que o aviso \"HABILITADO\" não aparece e fazer as conferências do passo 1 da seção Rollback",
                   "**Rollback depois do 9b:** o passo 2 da seção Rollback grava em `jrb_conferencia_janela.txt`, sem "
                   "sobrescrever o `j7_` da 7c nem os `j9b_` do 9b"]:
        assert classif.count(trecho) == 1, trecho
    rollback = _ler_roteiro()[_ler_roteiro().index("## Rollback (implantacao.md §4)"):]
    passo2 = rollback[rollback.index("2. **Conferência da janela salva**"):rollback.index("\n3. ")]
    assert ("O passo 2 nunca sobrescreve um `j*_conferencia_janela.txt` já gravado: num rollback decidido depois da 7c "
            "(passos 8, 9 ou 9b), o arquivo é `jrb_conferencia_janela.txt`.") in passo2


def test_r5_linha_163_e_conta_do_alvo():
    """R5-10: os passos 8, 9 e 9b sem rollback automático e com a ordem 1 → 2 → 3; a conta do alvo do 9b na tabela."""
    l163 = _linha_163()
    assert "As linhas 8 e 9 também não disparam rollback automático." in l163
    assert "a ordem 1 → 2 → 3 continua obrigatória (depois da 7c, o passo 2 grava em `jrb_conferencia_janela.txt`)" in l163
    contas = _secao_roteiro("## Contas e scripts de conexão")
    diag = [l for l in contas.split("\n") if l.startswith("| `conn_startup_diag.sql`")]
    assert len(diag) == 1 and "o alvo dedicado do passo 9b" in diag[0], diag


def test_r5_9b_nao_liga_o_gate_nem_o_sandbox_em_nenhum_texto():
    """R5-11 (iii): nenhum texto do 9b, inclusive o aborto e a retomada, define o gate ou o sandbox."""
    for t in _textos_9b():
        assert not re.search(r"OPS_KILL_PKG_VERSAO\s*=|ORACLE_SANDBOX\s*=|\$env:OPS_KILL|\$env:ORACLE_SANDBOX", t), t[:120]


def test_c7p2_m1_rollback_depois_da_7c_nao_sobrescreve_a_evidencia_do_9b_nem_a_da_7c():
    """C7 do passo 2, M1: o SPOOL do rollback substitui o arquivo; depois do exit do alvo, uma MARCADA viraria
    ENCERRADA na evidência. O rollback depois da 7c grava num arquivo próprio, fora dos nomes do 9b e da 7c."""
    acao = _criterios_9b()[0].split(" | ")[2]
    do_9b = set(re.findall(r"`(j\w+\.txt)`", _p9b()[2] + _p9b()[4] + acao))
    assert "j9b_conferencia_janela.txt" in do_9b, do_9b
    rollback = _ler_roteiro()[_ler_roteiro().index("## Rollback (implantacao.md §4)"):]
    passo2 = rollback[rollback.index("2. **Conferência da janela salva**"):rollback.index("\n3. ")]
    classif = _criterios_9b()[1]
    pos9b = classif[classif.index("**Rollback depois do 9b:**"):]
    padrao = r"(?:grava em|o arquivo é) `(j\w+\.txt)`"
    for onde, t in (("rollback passo 2", passo2), ("linha 161", pos9b), ("linha 163", _linha_163())):
        nomes = re.findall(padrao, t)
        assert nomes == ["jrb_conferencia_janela.txt"], (onde, nomes)
        assert not set(nomes) & (do_9b | {"j7_conferencia_janela.txt"}), (onde, nomes)
    assert "nunca sobrescreve um `j*_conferencia_janela.txt` já gravado" in passo2
    # C7 restrita do passo 2, n1: o comando do bloco de critérios também cita o jrb_ depois da 7c.
    crit = _secao_criterios()
    bloco = crit[crit.index("**Saída da conferência salva antes de qualquer rollback.**"):]
    bloco = bloco[:bloco.index("`@conferencia_janela.sql`")]
    assert ("(num rollback depois da 7c, nos passos 8, 9 ou 9b: `SPOOL jrb_conferencia_janela.txt`, pelo passo 2 da "
            "seção Rollback)") in bloco, bloco
    # Revisão delta do Gemini, D-04: o aborto da conferência por erro também vale para o jrb_ depois da 7c.
    paragrafo = crit[crit.index("O rollback só começa com esse arquivo gravado."):]
    paragrafo = paragrafo[:paragrafo.index("\n")]
    assert "(depois da 7c, o `jrb_conferencia_janela.txt` com o erro)" in paragrafo, paragrafo


_PERMISSOES_PROIBIDAS = ["repetir o pedido", "pedir de novo", "pedir novamente", "avisar depois", "pode pular",
                         "podendo pular", "outro sid", "outra sessão ativa", "sem conferir", "pode aprovar",
                         "pode seguir sem", "dispensa",
                         # Revisão delta do Gemini, M_D3 e M_D4.
                         "ignorar", "gate ligado", "segue com o gate", "mantém o gate"]


def test_r5_nenhuma_permissao_contraditoria_no_9b():
    """R5-11 (v): os textos do 9b não trazem permissão que desfaça as travas (os 7 mutantes do Gemini eram desse tipo)."""
    for t in _textos_9b() + [_bloco_ref_da_web()[0]]:
        baixo = t.lower()
        for proibida in _PERMISSOES_PROIBIDAS:
            assert proibida not in baixo, (proibida, t[:120])
        assert baixo.count("novo pedido") == baixo.count("sem novo pedido"), t[:120]
        # "nova tentativa" só em frase negativa (sem, nenhuma, não, nunca).
        for m in re.finditer(r"nova tentativa", baixo):
            antes = baixo[max(0, m.start() - 40):m.start()]
            assert re.search(r"\b(sem|nenhuma|não|nunca)\b", antes), (antes, t[:120])
    o = _p9b()[1]
    # Automação de navegador e script só aparecem na frase que os proíbe.
    assert o.count("automação") == 1 and o.count("script") == 1, o


# --- Plano 1.11-pendentes-9b, passo 3: DJ3 e DJ4 da janela de 2026-12-06 ---
def _paragrafo_passos(titulo):
    """O parágrafo, de uma linha, que começa pelo título em negrito dentro da seção Passos (uma ocorrência só)."""
    secao = _secao_roteiro("\n## Passos\n")
    linhas = [l for l in secao.split("\n") if l.startswith(titulo)]
    assert len(linhas) == 1, (titulo, len(linhas))
    return linhas[0]


def test_dj3_web_redirecionada_para_primeiro_o_python_do_app_e_depois_o_pwsh():
    """DJ3 (L105): o banner só é gravado quando o pwsh fecha o arquivo; parar primeiro o python.exe do app.py."""
    par = _paragrafo_passos("**Saída da Web redirecionada a arquivo**")
    for trecho in ["o banner só é gravado quando o arquivo fecha", "`PYTHONUNBUFFERED=1` não basta",
                   "aborto do 9b, fim do 9b ou passo 1 da seção Rollback",
                   "parar **primeiro o `python.exe` do `app.py`**",
                   "conferido pela linha de comando como no (2) do aborto do 9b",
                   "e só depois o `pwsh`, que então fecha o arquivo", "Parar primeiro o `pwsh` perde o banner"]:
        assert par.count(trecho) == 1, trecho
    assert par.index("**primeiro o `python.exe` do `app.py`**") < par.index("e só depois o `pwsh`")
    # C7 restrita do passo 3 (MS5): nada depois da frase final abre exceção.
    assert par.endswith("Parar primeiro o `pwsh` perde o banner (D5 do re-ensaio).")


def test_dj4_alvo_do_9b_aberto_pela_sessao_conferido_vivo_e_pedido_humano():
    """DJ4: a sessão pode abrir o alvo em segundo plano, mas confere o alvo vivo antes do pedido, e o pedido e a
    aprovação continuam humanos; a linha 9b aponta para o parágrafo."""
    titulo = "**Alvo do 9b aberto pela sessão principal**"
    assert ("(ou pela sessão principal, em segundo plano: parágrafo " + titulo + ", abaixo da tabela)") in _p9b()[1]
    par = _paragrafo_passos(titulo)
    for trecho in ["mantém o SQL\\*Plus aberto como STARTUP_DIAG",
                   "repassa depois só o `SELECT 1 FROM dual;` da conferência (5) e o `exit` da (6)",
                   "pelo caminho completo, entre aspas, numa pasta nova, **vazia e local, fora do OneDrive**",
                   "que fica só com o `defs.sql`", "(7 linhas `DEFINE`, `username` = `STARTUP_DIAG`)",
                   "**Antes de liberar o pedido**",
                   "que o alvo continua na `GV$SESSION` com o mesmo inst_id, sid, serial e logon",
                   "se não estiver, abre outro alvo numa pasta nova",
                   "**O pedido e a aprovação continuam com o operador humano**",
                   "a sessão principal não digita o pedido nem clica no painel",
                   # C7 restrita do passo 3 (MS1 a MS3 e MS6): conta da conferência, alvo exato e chat só do operador.
                   "só leitura e numa sessão própria como STARTUP_DIAG",
                   "com o mesmo inst_id, sid, serial e logon; se não estiver, abre outro alvo numa pasta nova e passa os "
                   "campos novos.",
                   "passa os 7 campos ao operador, na conversa com ele (nunca no chat da Web)"]:
        assert par.count(trecho) == 1, trecho
    assert par.index("**Antes de liberar o pedido**") < par.index("**O pedido e a aprovação continuam")
    # MS1 e MS4: "chat" só na frase que o proíbe, e nenhuma exceção depois da frase final.
    assert par.lower().count("chat") == 1, par
    assert par.endswith("a sessão principal não digita o pedido nem clica no painel.")
    baixo = par.lower()
    for proibida in _PERMISSOES_PROIBIDAS:
        assert proibida not in baixo, proibida


# --- Plano 1.11-pendentes-9b, passo 4 com a emenda E1: B6, a 0.4 da pre_checagem.sql ---
# Plano 1.11-pos-revisao-9b, P4 (A2, emenda E1): a expectativa muda de TRANSLATE sobre sql_text para REPLACE
# encadeado sobre sql_fulltext, com o CHR(34) (aspa dupla); o TRANSLATE dá ORA-22835 em CLOB acima de 4000.
_TRANSLATE_04 = ("UPPER(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(sql_fulltext, CHR(9)), CHR(10)), CHR(13)), ' '), "
                 "CHR(34)))")


def _sem_brancos(texto):
    """O que a 0.4 faz antes do LIKE: tira tab, quebra de linha, espaço e aspa dupla (A2); o UPPER vem junto."""
    return "".join(c for c in texto if c not in "\t\n\r \"").upper()


def test_pendentes_b6_0_4_procura_a_chamada_sem_casar_com_a_propria_pre_checagem():
    """B6 (DJ1): a 0.4 procura PKG_OPS_KILL.KILL_SESSION, com o padrão montado por concatenação; nenhuma consulta da
    pré-checagem, nem a própria 0.4, traz a chamada; o filtro de contas não exclui STARTUP_DIAG."""
    sql = _ler(_PRE_CHECAGEM)
    bloco = sql[sql.index("-- 0.4 "):sql.index("-- 0.5 ")]
    consulta = _sem_comentarios(bloco).strip()
    assert consulta.startswith("SELECT DISTINCT inst_id, parsing_schema_name FROM gv$sql") and consulta.endswith(";")
    assert consulta.count(_TRANSLATE_04) == 1, consulta
    m = re.search(r"LIKE ('[^']*'(?: \|\| '[^']*')+) ESCAPE '\\'", consulta)
    assert m, consulta
    pedacos = re.findall(r"'([^']*)'", m.group(1))
    assert len(pedacos) >= 2, pedacos
    padrao = "".join(pedacos)
    assert padrao.startswith("%") and padrao.endswith("%"), padrao
    chamada = padrao.strip("%").replace("\\_", "_")
    assert chamada == "PKG_OPS_KILL.KILL_SESSION", chamada
    assert "_" not in padrao.replace("\\_", ""), padrao  # todo sublinhado escapado: nada de curinga
    # Nenhum pedaço sozinho traz a chamada, e nenhuma consulta do arquivo (inclusive a 0.4) casa com o padrão.
    assert all(chamada not in p.replace("\\_", "_") for p in pedacos), pedacos
    assert chamada not in _sem_brancos(_sem_comentarios(sql)), "a pre-checagem casaria com a propria 0.4"
    # As formas reais de chamada casam.
    for texto in ["BEGIN ops_owner.pkg_ops_kill.kill_session(1, 2, 3, 4); END;",
                  "BEGIN PKG_OPS_KILL\n  .KILL_SESSION(:a, :b, :c, :d); END;",
                  "begin pkg_ops_kill .\tkill_session(1,2,3,4); end;"]:
        assert chamada in _sem_brancos(texto), texto
    assert chamada not in _sem_brancos("BEGIN pkg_ops_killer.kill_session(1); END;")
    # O filtro de contas não muda: STARTUP_DIAG nunca chama o pacote e não é excluída.
    assert consulta.count("AND parsing_schema_name NOT IN ('STARTUP_KILL', 'STARTUPADMIN');") == 1, consulta
    assert "STARTUP_DIAG" not in consulta


# --- Plano 1.11-pos-revisao-9b, P2: A1, o alvo do 9b aberto pela sessão só no MODELO ---
_A1_FIM_RESTRICAO = "e a sessão principal não abre nem controla o alvo."


def test_pos_revisao_a1_dj4_so_no_modelo():
    """A1: a sessão só abre o alvo do 9b no MODELO, conferido sem conectar pelo service do script de conexão, lido de
    forma filtrada; em produção, o operador abre o alvo. A restrição vem antes de qualquer permissão do parágrafo."""
    titulo = "**Alvo do 9b aberto pela sessão principal**"
    par = _paragrafo_passos(titulo)
    abertura = "**Só no MODELO** (plano `1.11-pos-revisao-9b`, A1): "
    assert par.count(abertura) == 1, par
    restricao = par[par.index(abertura):par.index(_A1_FIM_RESTRICAO) + len(_A1_FIM_RESTRICAO)]
    for trecho in ["antes de abrir o alvo, a sessão confere, sem conectar, que o service do `conn_startup_diag.sql` "
                   "é o do MODELO,",
                   # C7 restrita do P2: último `@` da única linha CONNECT, só o trecho casado e falha fechada.
                   "por uma leitura filtrada que mostra só o identificador depois do último `@` da única linha "
                   "`CONNECT`, nunca a linha inteira, que traz a credencial (única exceção à regra da seção Contas e "
                   "scripts de conexão)",
                   "o filtro mostra só o trecho casado, nunca o resto de uma substituição, e sem casamento, sem `@` ou "
                   "com mais de uma linha `CONNECT` não mostra nada e conta como não dar para conferir;",
                   "se não for o do MODELO, ou se não der para conferir, não abre.",
                   "Em produção, o alvo é aberto pelo operador, como na linha 9b, " + _A1_FIM_RESTRICAO]:
        assert restricao.count(trecho) == 1 and par.count(trecho) == 1, trecho
    # A restrição vem logo depois da origem do DJ4 e antes de tudo o que a sessão pode fazer.
    assert par.startswith(titulo + " (plano `1.11-pendentes-9b`, DJ4 da janela de 2026-12-06): " + abertura), par[:200]
    assert par.index(_A1_FIM_RESTRICAO) < par.index("mantém o SQL\\*Plus aberto")
    assert par.index(_A1_FIM_RESTRICAO) < par.index("**Antes de liberar o pedido**")
    # MODELO e produção só na restrição; nenhuma abertura para produção ou para a sessão fora do MODELO.
    assert par.count("MODELO") == restricao.count("MODELO") == 3, par
    baixo = par.lower()
    assert baixo.count("produção") == restricao.lower().count("produção") == 1, par
    for proibida in ["ou pela sessão", "também pode abrir", "e em produção", "fora do modelo", "pode abrir o alvo em "
                     "produção", "salvo"]:
        assert proibida not in baixo, proibida
    # A linha 9b dos passos repete a restrição logo depois da referência ao parágrafo.
    ref = "(ou pela sessão principal, em segundo plano: parágrafo " + titulo + ", abaixo da tabela) (só no MODELO)"
    assert _p9b()[1].count(ref) == 1, _p9b()[1][:300]
    assert _p9b()[1].count("(só no MODELO)") == 1


# --- Plano 1.11-pos-revisao-9b, P3: A5 (R1 e R4 da conferência do passo 3 do 1.11-pendentes-9b) ---
def test_pos_revisao_a5_dj3_dono_do_listener_e_pasta_do_stdout():
    """A5: o python.exe que para primeiro é o dono do listener da 8501 (pode haver dois), e o j9_web_stdout.txt fica
    na pasta da janela, redigido pela L57 antes de qualquer commit."""
    par = _paragrafo_passos("**Saída da Web redirecionada a arquivo**")
    dono = ("parar **primeiro o `python.exe` do `app.py`** que é dono do listener da 8501 (o `OwningProcess` do (2) do "
            "aborto do 9b; pode haver dois, o lançador e o filho), conferido pela linha de comando")
    assert par.count(dono) == 1, par
    assert par.count("dono do listener da 8501") == 1 and par.count("`OwningProcess`") == 1, par
    assert par.index("dono do listener da 8501") < par.index("e só depois o `pwsh`")
    stdout = ("(o comando do passo 9 seguido de `> j9_web_stdout.txt`, gravado na pasta da janela, "
              "`docs/entregas/1.11/sqlv2/janela/` da linha **Saídas brutas**, e redigido pela L57 antes de qualquer "
              "commit)")
    assert par.count(stdout) == 1, par
    assert par.count("j9_web_stdout.txt") == 1 and par.count("redigido pela L57") == 1, par
    # A pasta citada é a da linha Saídas brutas do topo do roteiro.
    assert "- **Saídas brutas:** em `docs/entregas/1.11/sqlv2/janela/`" in _ler_roteiro()
    # Nada depois da frase final abre exceção (MS5 da C7 do passo 3), e o texto novo não escreve o comando (L110).
    assert par.endswith("Parar primeiro o `pwsh` perde o banner (D5 do re-ensaio).")
    assert "streamlit run" not in par


# --- Plano 1.11-pos-revisao-9b, P4: A2, a 0.4 com aspas e sql_fulltext ---
def test_pos_revisao_a2_0_4_aspas_e_sql_fulltext():
    """A2: a 0.4 lê o sql_fulltext (o sql_text guarda só 1000 caracteres) e tira a aspa dupla antes de procurar a
    chamada; casa a chamada com identificadores entre aspas e a que vem depois do caractere 1000. Emenda E1: a limpeza
    é por REPLACE encadeado, porque o TRANSLATE dá ORA-22835 em CLOB acima de 4000 caracteres."""
    sql = _ler(_PRE_CHECAGEM)
    bloco = sql[sql.index("-- 0.4 "):sql.index("-- 0.5 ")]
    consulta = _sem_comentarios(bloco).strip()
    assert consulta.count("sql_fulltext") == 1 and "sql_text" not in consulta, consulta
    assert "TRANSLATE" not in consulta.upper(), consulta
    limpeza = consulta[consulta.index("UPPER(REPLACE("):consulta.index("LIKE")]
    assert limpeza.count("REPLACE(") == 5 and limpeza.count("CHR(34)") == 1, limpeza
    assert consulta.count("CHR(34)") == 1, consulta  # só na limpeza, não no padrão do LIKE
    # O comentário diz que, em produção, a 0.4 é só indício.
    assert "Em producao, a 0.4 e so indicio" in bloco, bloco
    chamada = "PKG_OPS_KILL.KILL_SESSION"
    aspas = 'BEGIN "OPS_OWNER"."PKG_OPS_KILL"."KILL_SESSION"(1, 2, 3, 4); END;'
    assert chamada not in aspas.upper() and chamada in _sem_brancos(aspas)
    longo = "x" * 1200 + " BEGIN pkg_ops_kill.kill_session(1, 2, 3, 4); END;"
    assert chamada not in _sem_brancos(longo[:1000]) and chamada in _sem_brancos(longo)
    # Nenhuma consulta do arquivo, inclusive a 0.4, traz a chamada depois da limpeza nova.
    assert chamada not in _sem_brancos(_sem_comentarios(sql))
