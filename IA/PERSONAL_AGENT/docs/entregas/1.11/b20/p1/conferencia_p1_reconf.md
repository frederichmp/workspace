# Reconferência C7 do P1 (plano 1.11-b20): endurecimento A1, H1 e H2 (C041 DEC1)

- Quem confere: `seguranca`, modelo claude-opus-5-5. Data: 2026-12-11. Base: `main`, HEAD `8da51b6`.
- Objeto: `git diff HEAD -- tools/guarda_agentes.py` (70+, 6-) e `tests/test_guarda_leitura.py` (novo, 237 casos).
- Hash conferido agora: `tools/guarda_agentes.py` sha256 `5d62b0a3...f9ab`, igual ao `hash_fiacao_antes_c7b.txt`; `tests/test_guarda_leitura.py` sha256 `cbdcacea...7150`.
- Conferência anterior: `conferencia_p1.md` (A1 proposto no §2; H1 e H2 no §4).

## Veredito: CONFORME nos três critérios, com um ajuste (AJ1) antes do commit

A1, H1 e H2 cumprem a C041 DEC1 como está no §9.1 (`docs/plans/1.11-b20.md:121-124`). Os 3 perfis antigos não mudam de veredito, e nenhuma asserção antiga mudou. Mas o diff introduz um `SyntaxWarning` novo no guarda, impresso a cada chamada do hook, em todos os perfis (AJ1, §2).

## 1. Fatos verificados

| Ponto | Evidência |
|---|---|
| A1: o `PYTEST_*` continua no R6 antes do pulo; depois o R6 devolve None para o `verificador_leitura` | `tools/guarda_agentes.py:1741-1744` |
| A1: o R6L barra o pytest com texto próprio, sem citar o script | `:1808-1810`; teste `tests/test_guarda_leitura.py:139-143`; `PYTEST_` segue no R6: `:163-165` |
| A1 não perde bloqueio: o R6 genérico só barra se algum comando simples tiver `_invocacao` não nula, o que exige nome fora do `SO_TEXTO` (`:1670`) ou `cmds is None` (`:1749-1750`). O R6L barra os dois casos com a mesma `_sem_prefixos` e a mesma `_nome_comando` (`:1815-1832`). R5 e R4 entre os dois só acrescentam bloqueio (`:1898-1905`) | leitura do código |
| H1: comando chamado por caminho (`/` ou `\` em `resto[0]`), depois dos prefixos | `:1824-1825`; teste `:146-149` (6 casos, inclusive `env docs/entregas/t/ls`) |
| H2: `^PATH\+?=` sem distinção de maiúsculas, nos prefixos e em `resto[:1]` (o `PATH+=` não casa a atribuição da `_sem_prefixos`, `:1629`, e fica no resto) | `:1795`, `:1822-1823`; teste `:152-160`, com `LC_ALL=C` e `MYPATH=x` livres |
| Perfis antigos: `PERFIS_R4` é a tupla antiga mais o perfil novo (`:46`); o pulo do R6 e o R6L dependem de `perfil == "verificador_leitura"` (`:1743`, `:1906`); o texto do R6 do `verificador` (`:1773`) não está no diff | `git diff HEAD` |
| Nenhum teste antigo mudou | `git status --short -- tools/ tests/`: só ` M tools/guarda_agentes.py` e `?? tests/test_guarda_leitura.py` |
| Corroboração (sem `ORACLE_SANDBOX`, `PYTHONDONTWRITEBYTECODE=1`, interpretador por caminho completo, `-p no:cacheprovider`): `tests/test_guarda_leitura.py`, `tests/test_guarda_agentes.py`, `tests/test_guarda_papeis.py` | `1409 passed, 17 warnings` |
| Controle negativo v2 contra `255c70b` | `controle_negativo_255c70b_v2.txt:1458`: 60 failed, 177 passed; os 15 casos de A1, H1 e H2 estão entre os FAILED |
| Mutantes v2 | `mut_r6l_v2.md:30`: 19 DETECTADAS, 0 PASSOU (A1, H1 sem barra invertida, H2 só prefixos, sem `+=`, sem IGNORECASE) |
| PATH da sessão sem entrada relativa (`.` ou vazia) | `echo "$PATH" \| tr ':' '\n' \| grep -nE '^(\.\|)$'`: nada |

## 2. AJ1 (antes do commit): aviso de compilação novo em todos os perfis

- **Fato:** a docstring de `r6l_leitura` tem `\`` fora de string crua (`tools/guarda_agentes.py:1801`, "sem `/` nem `\`"). O Python 3.15 emite `SyntaxWarning: "\`" is an invalid escape sequence` ao compilar o guarda. Como o hook roda o arquivo como script, sem cache, o aviso sai no stderr **a cada chamada, em todos os perfis**: medido com o hook de `verificador_leitura` (rc=0) e de `mecanico` (rc=0); e apareceu na frente da mensagem BLOQUEADO que recebi nesta conferência (o stderr do exit 2 vai para o modelo).
- **Fato:** o `HEAD` compila sem aviso com `warnings.simplefilter('error')`; o working tree dá `SyntaxError` na linha 1801, e o `tests/test_guarda_leitura.py` na linha 146 (`"tools\ls"`, sem `r`).
- **Efeito:** o veredito não muda hoje. A mensagem de todo bloqueio fica poluída, e o próprio aviso diz que a sequência deixará de funcionar. Nesse dia o guarda não compila e o `|| exit 2` bloqueia toda ferramenta de todo agente (falha fechada, mas para tudo).
- **Mudança mínima:** em `:1801`, `\`` vira `\\` (ou a docstring vira `r"""`); em `tests/test_guarda_leitura.py:146`, `r"tools\ls"`. Hash da fiação muda de novo: registrar.
- **Teste que prova (falha agora, medido):**

```python
def test_fontes_do_guarda_compilam_sem_aviso():
    for arq in (Path(gs.__file__), Path(__file__)):
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            compile(arq.read_text(encoding="utf-8"), str(arq), "exec")
```

  Mutação de controle: recolocar o `\`` na docstring deve dar DETECTADA.

## 3. Ataque

- **H1 contornado por nome sem barra:** `hash -p`, `alias`, função, `source`, `cd` e `export PATH` caem na parte (a), porque nenhum está no `SO_TEXTO`. `\ls` é barrado pelo H1 (falso positivo inofensivo).
- **`env -C<dir>` colado** (`env -Cdocs/entregas/t ls`): a `_sem_prefixos` consome a opção (`:1644`) e sobra `ls`. Só executaria o arquivo do diretório se o PATH tivesse entrada relativa, e o PATH desta sessão não tem (§1). A forma separada `env -C docs/entregas/t ls` cai no H1. Isso vem da leitura do código e não foi medido. É da mesma classe do `env -S` colado.
- **Variável própria do git** (`GIT_EXTERNAL_DIFF=docs/entregas/t/a.sh git diff`): o `RE_CONFIG_POR_AMBIENTE` (`:66-67`) não cobre a variável, o `git` está no `SO_TEXTO` e a atribuição não é a `PATH`. Inferência: deve passar no R6L e nos perfis antigos, e não é coisa nova do diff. É da classe "variável própria" da docstring (`:24-25`), como o `LESSOPEN`.
- **TOCTOU e concorrência:** não se aplicam. O guarda decide sobre o texto, sem estado.

## 4. Sonda barrada (L33: a sessão principal roda)

A sonda diferencial (`decidir` do `HEAD`, pelo `git show` em memória, contra o working tree; 3 perfis antigos × Bash e PowerShell; todas as strings de `tests/test_guarda_{agentes,leitura,papeis}.py` mais os casos do §3) foi barrada pelo R1 do meu perfil: "git com subcomando indeterminado". O `git diff` citado na lista de casos dentro do `python -c` foi lido como comando git. Parei e não refiz. A conferência anterior fez a mesma sonda no código sem o endurecimento e achou 0 diferenças em 360 casos. Neste diff, a ausência de diferença nos perfis antigos vem da leitura (§1) e dos testes `:193-208`. Pedido: a sessão principal roda a sonda com os casos lidos de arquivo, imprime `casos/decisoes/diferencas` e o veredito do `verificador_leitura` para `env -Cdocs/entregas/t ls` e `GIT_EXTERNAL_DIFF=docs/entregas/t/a.sh git diff`.

## 5. Decisões do responsável (PENDENTE APROVAÇÃO)

- Citar no §9 (`docs/plans/1.11-b20.md:117`) o `env -C` colado e as variáveis do git que executam programa (`GIT_EXTERNAL_DIFF`) como membros da classe já liberada, ou fechá-los. Fechar ficaria fora do P1 e voltaria ao Opus e à C7.
- Hash da fiação depois do AJ1.
