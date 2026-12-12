"""R4/R5 e R1 do tools/guarda_agentes.py (plano 1.11-b22-b23, P1): o -o/--output do git archive como destino de
gravação (B22) e a ajuda do git, que no Git for Windows abre o navegador (B23).

Decisões do responsável, aprovadas em 2026-12-11: DEC1 OPC_A (o destino do archive passa pelo R4 nos perfis do R4 e
pelo R5 em todos; o --output deixa a barra em bloco do R1 no archive); DEC7 OPC_A (C056): a forma antiga do PROCESSO §5
item 4, com "$T/copia.tar", saiu dos liberados de tests/test_guarda_agentes.py e está aqui, nos bloqueados R4; lá entrou
a forma nova, com o caminho temporário por extenso. Medido (docs/entregas/1.11/b22_b23/p1/medicao.md): o archive grava
com -o X, -oX, --output=X e --output X; grupo curto (-vo) e abreviação (--outp) dão "Unexpected option".
Só a decisão do guarda; nada é executado.
"""
import importlib.util
import os
import re
import tempfile
from pathlib import Path

import pytest

_RAIZ = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("guarda_agentes_archive_help", _RAIZ / "tools" / "guarda_agentes.py")
gs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gs)

CWD = str(gs.RAIZ)
# Na cópia do controle de mutação a raiz fica dentro da pasta temporária, que então não vale (B58, como em
# tests/test_guarda_agentes.py): usa uma pasta fora da raiz, passada ao guarda. No projeto é o tempfile.gettempdir().
TEMP = tempfile.gettempdir()
if os.path.realpath(str(_RAIZ)).lower().startswith(os.path.realpath(TEMP).lower().rstrip("\\/") + os.sep):
    TEMP = str(Path(_RAIZ.anchor) / "guarda_temp_teste")
TMP = TEMP.replace("\\", "/")

# Destino relativo à raiz do projeto, por variável ou com -C não literal: R4 nos perfis do R4, livre no mecanico.
DESTINO_FORA = [
    "git archive -o x.tar HEAD",
    "git archive -ox.tar HEAD",
    "git archive --output=x.tar HEAD",
    "git archive --output x.tar HEAD",
    "git archive HEAD -o x.tar",
    "git archive --format=zip HEAD -o x.zip",
    'git archive -o "$T/x.tar" HEAD',
    'git archive -o"$T/x.tar" HEAD',
    'git archive --output="$T/x.tar" HEAD',
    'T="$(mktemp -d)"; git archive -o "$T/x.tar" HEAD',
    # Forma antiga do PROCESSO §5 item 4 (DEC7 OPC_A): estava em COMANDOS_LIBERADOS de tests/test_guarda_agentes.py.
    'git -C "$R" archive --format=tar -o "$T/copia.tar" HEAD IA/PERSONAL_AGENT',
    'git -C "$R" archive -o c.tar HEAD',
    # -C não literal deixa a pasta desconhecida, mesmo que o destino relativo pareça permitido.
    'git -C "$R" archive -o docs/entregas/t/x.tar HEAD',
    # ~ é a pasta do usuário, não uma pasta "~" dentro da atual. Sem aspas o shell o expande e o guarda já não o
    # resolve; com aspas o git iria a uma pasta "~" literal, e o guarda a trata como desconhecida (falha fechada).
    f"cd {TMP} && git -C ~ archive -o x.tar HEAD",
    f'cd {TMP} && git -C "~" archive -o x.tar HEAD',
    f'cd {TMP} && git -C "~/x" archive -o y.tar HEAD',
    # Opção global com valor (-c) e sem valor (--no-pager) antes do subcomando.
    "git -c core.quotepath=off archive -o x.tar HEAD",
    "git --no-pager archive -o x.tar HEAD",
]

# Destino literal na pasta temporária (direto ou pelo -C literal): livre nos 4 perfis.
DESTINO_TEMP = [
    f"git archive -o {TMP}/iso_b22_101500/x.tar HEAD",
    f'git archive --format=tar -o "{TMP}/iso_b22_101500/copia.tar" HEAD IA/PERSONAL_AGENT',
    f"git archive --output={TMP}/iso_b22_101500/x.tar HEAD",
    f"git archive -o{TMP}/iso_b22_101500/x.tar HEAD",
    f"git -C {TMP} archive -o iso_b22_101500/x.tar HEAD",
]

# Arquivo da fiação: R5 nos 4 perfis.
DESTINO_FIACAO = [
    "git archive -o tools/guarda_agentes.py HEAD",
    "git archive --output=.claude/x HEAD",
    "git archive HEAD -o .claude/settings.json",
    "git -C tools archive -o guarda_agentes.py HEAD",
    "git -C ~ archive -o .claude/settings.json HEAD",
]

# Não grava (o git recusa, medido) ou não é o archive: livres nos 4 perfis.
ARCHIVE_LIVRE = [
    "git archive HEAD",
    "git archive --format=tar HEAD",
    "git archive -vo x HEAD",
    "git archive --outp=x HEAD",
    "git archive HEAD -- -o x.tar",
    "git grep -o padrao",
    "git grep -on padrao",
    "git log -o -1",
]

# Ajuda que abre página (B23): R1 nos 4 perfis.
AJUDA_BARRADA = [
    "git help log",
    "git help",
    "git help -a log",
    "git help --web log",
    "git help -i log",
    "git log --help",
    "git log --hel",
    "git log --he",
    "git log --h",
    "git diff --stat --help",
    "git --help",
    "git --help log",
    "git --hel log",
    "git -C docs --help",
    "git status; git help status",
    # O -h no lugar do subcomando vira "git help <resto>" (medido na C7 do P1 com git -h -a, que só lista).
    "git -h log",
    "git -C docs -h log",
    "git --no-pager -h log",
    "git -h -a log",
]

# Ajuda que só lista ou resume no terminal, e opções longas que começam com --h sem ser prefixo de --help (C056 OBS2).
AJUDA_LIVRE = [
    "git -h",
    "git --no-pager -h",
    "git -h -a",
    "git -h --guides",
    "git log -h",
    "git help -a",
    "git help --all",
    "git help -g",
    "git help --guides",
    "git help -a -g",
    "git log -- --help",
    "git diff --histogram",
    "git rev-list --header -1 HEAD",
    "git log --oneline -1",
]


def _decide(perfil, comando, ferramenta="Bash"):
    return gs.decidir(perfil, ferramenta, {"command": comando}, CWD, temp=TEMP)


def _regra(perfil, comando, ferramenta="Bash"):
    bloqueia, motivo = _decide(perfil, comando, ferramenta)
    if not bloqueia:
        return "LIVRE", motivo
    m = re.search(rf"\((R\w+), perfil {perfil}\)", motivo)
    return (m.group(1) if m else "?"), motivo


@pytest.mark.parametrize("perfil", gs.PERFIS_R4)
@pytest.mark.parametrize("comando", DESTINO_FORA)
def test_destino_fora_barrado_nos_perfis_do_r4(perfil, comando):
    regra, motivo = _regra(perfil, comando)
    assert regra == "R4", motivo
    assert "PARE" in motivo


@pytest.mark.parametrize("comando", DESTINO_FORA)
def test_destino_fora_livre_no_mecanico(comando):
    assert _decide("mecanico", comando) == (False, ""), comando


@pytest.mark.parametrize("perfil", gs.PERFIS)
@pytest.mark.parametrize("comando", DESTINO_TEMP)
def test_destino_temporario_literal_livre(perfil, comando):
    assert _decide(perfil, comando) == (False, ""), comando


@pytest.mark.skipif(TEMP != tempfile.gettempdir(), reason="cópia do controle de mutação: raiz dentro da pasta temporária")
def test_destino_temporario_literal_sem_temp_explicito():
    # O padrão do decidir (temp=None) é o tempfile.gettempdir(): a forma do PROCESSO §5 item 4 passa sem o parâmetro
    # (C7 do P1, 2.2).
    comando = f'git -C "$R" archive --format=tar -o "{TMP}/iso_c4_101500/copia.tar" HEAD IA/PERSONAL_AGENT'
    assert gs.decidir("verificador", "Bash", {"command": comando}, CWD) == (False, "")


@pytest.mark.parametrize("perfil", ("verificador", "verificador_leitura"))
def test_c_literal_encadeado_muda_a_pasta(perfil):
    # docs + entregas + t/x.tar = docs/entregas/t/x.tar, permitido aos dois verificadores; sem o -C seria R4.
    assert _decide(perfil, "git -C docs -C entregas archive -o t/x.tar HEAD") == (False, "")
    assert _regra(perfil, "git archive -o t/x.tar HEAD")[0] == "R4"


@pytest.mark.parametrize("perfil", gs.PERFIS)
@pytest.mark.parametrize("comando", DESTINO_FIACAO)
def test_destino_na_fiacao_barrado(perfil, comando):
    regra, motivo = _regra(perfil, comando)
    assert regra == "R5", motivo


@pytest.mark.parametrize("perfil", gs.PERFIS)
@pytest.mark.parametrize("comando", ARCHIVE_LIVRE)
def test_archive_sem_gravacao_livre(perfil, comando):
    assert _decide(perfil, comando) == (False, ""), comando


@pytest.mark.parametrize("perfil", gs.PERFIS)
@pytest.mark.parametrize("comando", AJUDA_BARRADA)
def test_ajuda_barrada(perfil, comando):
    regra, motivo = _regra(perfil, comando)
    assert regra == "R1", motivo
    assert "PARE" in motivo


@pytest.mark.parametrize("perfil", gs.PERFIS)
@pytest.mark.parametrize("comando", AJUDA_LIVRE)
def test_ajuda_que_nao_abre_pagina_livre(perfil, comando):
    assert _decide(perfil, comando) == (False, ""), comando


def test_motivo_da_ajuda():
    for comando in ("git log --help", "git --help"):
        assert "abre a ajuda" in _decide("verificador", comando)[1], comando


def test_ajuda_no_powershell():
    regra, motivo = _regra("verificador", "git log --help", "PowerShell")
    assert regra == "R1", motivo


@pytest.mark.parametrize("comando", ["git archive -o x.tar HEAD", f"cd {TMP}; git -C '~' archive -o x.tar HEAD"])
def test_destino_no_powershell(comando):
    regra, motivo = _regra("verificador", comando, "PowerShell")
    assert regra == "R4", motivo


@pytest.mark.parametrize("token, esperado", [
    ("--help", True), ("--hel", True), ("--he", True), ("--h", True), ("--help=x", True),
    ("--hard", False), ("--heads", False), ("--histogram", False), ("--header", False),
    ("-h", False), ("--", False), ("help", False), ("--helpx", False),
])
def test_e_help(token, esperado):
    assert gs._e_help(token) is esperado


def test_listas_da_regra():
    assert "help" not in gs.GIT_LEITURA
    assert gs.HELP_LISTAS == frozenset(("-a", "--all", "-g", "--guides"))
    assert "--output" in gs.OPCOES_PERIGOSAS  # fora do archive, segue na barra em bloco
    assert gs._opcao_perigosa(["--output=x"], "diff") == "--output=x"
    assert gs._opcao_perigosa(["--output=x"], "archive") is None
