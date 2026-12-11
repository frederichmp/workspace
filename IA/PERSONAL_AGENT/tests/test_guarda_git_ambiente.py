"""R1 do tools/guarda_agentes.py (plano 1.11-b21, P1): variável de ambiente que faz o git executar programa, gravar
arquivo ou ler fora do repositório, e as opções --remote/--exec do git archive e --git-dir/--work-tree.

Decisões do responsável, aprovadas em 2026-12-11 (todas OPC_A): DEC1 lista fechada por nome nos 4 perfis; DEC2
--remote e --exec em OPCOES_PERIGOSAS; DEC4 (C051) GIT_REDIRECT_*, que grava (medido); DEC3 GIT_DIR e GIT_WORK_TREE barrados porque a medição mostrou leitura de
arquivo escondido pelo .gitignore de cima (docs/entregas/1.11/b21/p1/medicao_efeito.md).
Só a decisão do guarda; nada é executado.
"""
import importlib.util
from pathlib import Path

import pytest

_RAIZ = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("guarda_agentes_git_ambiente", _RAIZ / "tools" / "guarda_agentes.py")
gs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gs)

CWD = str(gs.RAIZ)

# Nomes da DEC1 (OPC_A) e da DEC3: em qualquer posição.
NOMES_GIT = ("GIT_EXTERNAL_DIFF", "GIT_PAGER", "GIT_SSH", "GIT_SSH_COMMAND", "GIT_PROXY_COMMAND", "GIT_ASKPASS",
             "SSH_ASKPASS", "GIT_EDITOR", "GIT_SEQUENCE_EDITOR", "GIT_EXEC_PATH", "GIT_TEMPLATE_DIR", "GIT_TRACE",
             "GIT_TRACE2", "GIT_TRACE2_EVENT", "GIT_TRACE2_PERF", "GIT_TRACE_SETUP", "GIT_TRACE_PERFORMANCE",
             "GIT_DIR", "GIT_WORK_TREE", "GIT_REDIRECT_STDOUT", "GIT_REDIRECT_STDERR", "GIT_REDIRECT_STDIN")
# Palavras comuns: só na forma de quem define a variável.
NOMES_COMUNS = ("PAGER", "EDITOR", "VISUAL")

BASH_FORMAS = ("{n}=prog git log", "env {n}=prog git diff", "export {n}=prog; git log", "{n}=prog; export {n}; git log")
PS_FORMAS = ("$env:{n}='prog'; git log", "$env:{n} = 'prog'; git diff", "Set-Item Env:{n} prog; git log",
             "Set-Item -Path Env:\\{n} -Value prog; git log")

BLOQUEADOS_BASH = sorted({f.format(n=n) for n in NOMES_GIT + NOMES_COMUNS for f in BASH_FORMAS}
                         | {f"{n.lower()}=prog git diff" for n in NOMES_GIT + NOMES_COMUNS}
                         | {f"echo ${n}; git log" for n in NOMES_GIT})
BLOQUEADOS_PS = sorted({f.format(n=n) for n in NOMES_GIT + NOMES_COMUNS for f in PS_FORMAS})

OPCOES_BLOQUEADAS = [
    "git archive --remote=ssh://127.0.0.1:1/x HEAD",
    "git archive --remote ssh://127.0.0.1:1/x HEAD",
    "git archive --remote=git://127.0.0.1:1/x HEAD",
    "git archive --remot=ssh://127.0.0.1:1/x HEAD",
    "git archive --remote=. --exec=prog HEAD",
    "git archive --exec prog --remote . HEAD",
    "git archive --exec=prog HEAD",  # sem --remote o git recusa (medido), mas a opção sozinha prova o item da lista
    "git --git-dir=/x/.git log",
    "git --git-dir /x/.git log",
    "git --work-tree=/x status",
    "git --work-tree /x status",
    "git -C docs --git-dir=/x/.git grep --untracked padrao",
    "git --no-pager --work-tree=docs diff",
]

LIVRES = [
    "git diff HEAD~1",
    "git log -1 --format=%H",
    "git -p log -1",
    "git --paginate log -1",
    "git diff --ext-diff",
    "git log --textconv -1",
    "GIT_DIFF_OPTS=-u5 git diff",
    "git archive HEAD",
    "git archive --format=tar HEAD",
    "git rev-parse --git-dir",
    "git log --remotes -1",
    "git show-branch --remotes",
    "git -C docs status --short",
    "MY_GIT_DIR_X=1 git status",
    "grep -n pager docs/PROCESSO.md",
    "grep -n -i editor docs/PROCESSO.md",
    "ls docs/plans",
]


def _decide(perfil, comando, ferramenta="Bash"):
    return gs.decidir(perfil, ferramenta, {"command": comando}, CWD)


def _barra_r1(perfil, comando, ferramenta="Bash", texto=None):
    bloqueia, motivo = _decide(perfil, comando, ferramenta)
    assert bloqueia, f"deveria barrar ({perfil}, {ferramenta}): {comando}"
    assert f"(R1, perfil {perfil})" in motivo, motivo
    if texto:
        assert texto in motivo, motivo
    assert "PARE" in motivo


@pytest.mark.parametrize("perfil", gs.PERFIS)
@pytest.mark.parametrize("comando", BLOQUEADOS_BASH)
def test_variavel_barrada_no_bash(perfil, comando):
    _barra_r1(perfil, comando, texto="variável de ambiente")


@pytest.mark.parametrize("perfil", gs.PERFIS)
@pytest.mark.parametrize("comando", BLOQUEADOS_PS)
def test_variavel_barrada_no_powershell(perfil, comando):
    _barra_r1(perfil, comando, "PowerShell", texto="variável de ambiente")


@pytest.mark.parametrize("perfil", gs.PERFIS)
@pytest.mark.parametrize("comando", OPCOES_BLOQUEADAS)
def test_opcao_que_abre_programa_ou_redireciona_barrada(perfil, comando):
    _barra_r1(perfil, comando)


@pytest.mark.parametrize("perfil", gs.PERFIS)
@pytest.mark.parametrize("comando", LIVRES)
def test_leitura_comum_segue_livre(perfil, comando):
    assert _decide(perfil, comando) == (False, ""), comando


def test_nome_em_comentario_nao_barra():
    # A regra olha o texto sem comentário, como a irmã RE_CONFIG_POR_AMBIENTE.
    assert _decide("mecanico", "git status  # GIT_PAGER=prog") == (False, "")


def test_listas_da_regra():
    assert "--remote" in gs.OPCOES_PERIGOSAS and "--exec" in gs.OPCOES_PERIGOSAS
    assert set(gs.OPCOES_GLOBAIS_REDIRECIONAM) == {"--git-dir", "--work-tree"}
    for n in NOMES_GIT:
        assert gs.RE_AMBIENTE_PROGRAMA_GIT.search(n), n
    for n in NOMES_COMUNS:
        assert not gs.RE_AMBIENTE_PROGRAMA_GIT.search(f"grep {n} x"), n
        assert gs.RE_AMBIENTE_PROGRAMA_GIT.search(f"{n}=prog"), n
