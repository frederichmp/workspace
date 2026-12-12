"""R1 do tools/guarda_agentes.py (plano 1.11-b24, P1): o --add-file do git archive (B24) e o git blame (DEC3).

DEC3 OPC_B, aceita pelo COORD por delegação no C062 (achado da C7 do P1): o blame sai da GIT_LEITURA. DEC4 OPC_B
(C063): o --no-index implícito do git diff fica para o B26, fora deste passo.

Decisões do responsável, aprovadas em 2026-12-12 ("aprovado"; parecer do COORD no C061): DEC1 OPC_A (--add-file na
OPCOES_PERIGOSAS, barra em bloco no R1 nos 4 perfis, com o prefixo de 6+ caracteres); DEC2 OPC_A (--add-virtual-file
e --worktree-attributes livres). Medido (docs/entregas/1.11/b24/p1/medicao.md): o --add-file põe no tar arquivo
ignorado, não rastreado e de fora do repositório; com o glob separado (--add-file .en?) o Bash expande o nome e o .env
entra sem ser citado; o git aceita --add-f e --add-fil e recusa --add e --add- (ambíguos); o --add-virtual-file não lê
arquivo. Só a decisão do guarda; nada é executado.
"""
import importlib.util
import os
import re
import tempfile
from pathlib import Path

import pytest

_RAIZ = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("guarda_agentes_add_file", _RAIZ / "tools" / "guarda_agentes.py")
gs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gs)

CWD = str(gs.RAIZ)
# Na cópia do controle de mutação a raiz fica dentro da pasta temporária, que então não vale (B58, L143): usa uma
# pasta fora da raiz, passada ao guarda. No projeto é o tempfile.gettempdir().
TEMP = tempfile.gettempdir()
if os.path.realpath(str(_RAIZ)).lower().startswith(os.path.realpath(TEMP).lower().rstrip("\\/") + os.sep):
    TEMP = str(Path(_RAIZ.anchor) / "guarda_temp_teste")
TMP = TEMP.replace("\\", "/")

# Barrados pelo R1 nos 4 perfis: lê arquivo fora do índice e o põe na saída.
BARRADOS = [
    "git archive --add-file=README.md HEAD",
    "git archive --add-file README.md HEAD",
    "git archive --add-file .en? HEAD",
    "git archive --add-file .en* HEAD",
    "git archive --add-file=.en? HEAD",
    "git archive --add-file ../fora.txt HEAD",
    "git -C docs archive --add-file=x.md HEAD",
    "git archive --prefix=p/ --add-file=x HEAD",
    "git archive --format=tar HEAD --add-file x",
    "git archive --add-f=x HEAD",
    "git archive --add-fil=x HEAD",
    "git archive --add-file=x --add-file=y HEAD",
    # --add- é ambíguo e o git o recusa (medido); a regra de 6+ caracteres o barra por falha fechada (nota (a) do C061).
    "git archive --add-=x HEAD",
    # Destino permitido não libera: a leitura fora do índice é do R1.
    f"git archive --add-file=x -o {TMP}/iso_b24_101500/x.tar HEAD",
    "git status; git archive --add-file x HEAD",
]

# Livres nos 4 perfis.
LIVRES = [
    "git archive HEAD",
    "git archive --format=tar HEAD",
    "git archive -l",
    "git archive --list",
    "git archive --prefix=p/ HEAD",
    "git archive --mtime=2026-01-01 HEAD",
    # DEC2 OPC_A: conteúdo vindo da linha de comando (medido: não lê o arquivo de mesmo nome) e atributos do índice.
    "git archive --add-virtual-file=v.txt:oi HEAD",
    "git archive --add-virtual-file=README.md:oi HEAD",
    "git archive --worktree-attributes HEAD",
    # --add é ambíguo e o git o recusa (medido): 5 caracteres, abaixo do prefixo da regra.
    "git archive --add=x HEAD",
    f"git archive -o {TMP}/iso_b24_101500/x.tar HEAD",
    "grep -n add-file docs/PROCESSO.md",
]


# DEC3 OPC_B (C062): o blame saiu da GIT_LEITURA. Medido na C7 (conferencia_c7.md §2): --contents <arq> (e --con),
# -S <arq> e --ignore-revs-file <arq> imprimem arquivo do disco; com glob o R2 não vê o .env.
BLAME_BARRADOS = [
    "git blame README.md",
    "git blame -L 1,5 README.md",
    "git blame --contents .en? -- README.md",
    "git blame --con .en? README.md",
    "git blame -S .en? README.md",
    "git blame --ignore-revs-file .en? README.md",
    "git -C docs blame PROCESSO.md",
    "git status; git blame README.md",
]

# Alternativas ao blame e opções homônimas em outros subcomandos: livres.
BLAME_ALTERNATIVAS_LIVRES = [
    "git log -L 1,5:README.md",
    "git show HEAD:README.md",
    "git log -S foo",
    "git log -Sfoo",
    "git diff -S foo",
    "git describe --contains HEAD",
]


def _decide(perfil, comando, ferramenta="Bash"):
    return gs.decidir(perfil, ferramenta, {"command": comando}, CWD, temp=TEMP)


def _regra(perfil, comando, ferramenta="Bash"):
    bloqueia, motivo = _decide(perfil, comando, ferramenta)
    if not bloqueia:
        return "LIVRE", motivo
    m = re.search(rf"\((R\w+), perfil {perfil}\)", motivo)
    return (m.group(1) if m else "?"), motivo


@pytest.mark.parametrize("perfil", gs.PERFIS)
@pytest.mark.parametrize("comando", BARRADOS)
def test_add_file_barrado(perfil, comando):
    regra, motivo = _regra(perfil, comando)
    assert regra == "R1", motivo
    assert "lê fora do índice" in motivo, motivo
    assert "PARE" in motivo


@pytest.mark.parametrize("perfil", gs.PERFIS)
@pytest.mark.parametrize("comando", LIVRES)
def test_archive_sem_add_file_livre(perfil, comando):
    assert _decide(perfil, comando) == (False, ""), comando


@pytest.mark.parametrize("perfil", gs.PERFIS)
@pytest.mark.parametrize("comando", BLAME_BARRADOS)
def test_blame_barrado(perfil, comando):
    regra, motivo = _regra(perfil, comando)
    assert regra == "R1", motivo
    assert "git blame" in motivo, motivo


@pytest.mark.parametrize("perfil", gs.PERFIS)
@pytest.mark.parametrize("comando", BLAME_ALTERNATIVAS_LIVRES)
def test_alternativas_ao_blame_livres(perfil, comando):
    assert _decide(perfil, comando) == (False, ""), comando


@pytest.mark.parametrize("comando", ["git archive --add-file .en? HEAD", "git archive --add-file=x HEAD",
                                     "git blame --contents .en? -- README.md"])
def test_add_file_no_powershell(comando):
    regra, motivo = _regra("verificador", comando, "PowerShell")
    assert regra == "R1", motivo


@pytest.mark.parametrize("args, esperado", [
    (["--add-file=x"], "--add-file=x"),
    (["--add-file", "x"], "--add-file"),
    (["--add-f=x"], "--add-f=x"),
    (["--add-=x"], "--add-=x"),
    (["--add=x"], None),
    (["--add-virtual-file=v:oi"], None),
    (["--worktree-attributes"], None),
])
def test_opcao_perigosa_no_archive(args, esperado):
    assert gs._opcao_perigosa(args, "archive") == esperado


def test_listas_da_regra():
    assert "--add-file" in gs.OPCOES_PERIGOSAS
    assert "blame" not in gs.GIT_LEITURA
    assert not any(p.startswith("--add-v") or p == "--worktree-attributes" for p in gs.OPCOES_PERIGOSAS)
