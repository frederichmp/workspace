# Reconferência da C7 do P3 (1.11-b13-b15-b16, L118)

Seguranca, modelo claude-opus-5-5, 2026-12-09. Base: main 9f14379 com o P3 no working tree. Escopo: F1 a F4 de `conferencia_p3.md` e o diff novo (`diff_p3.diff`), com as decisões de `C:\AgentDBA\repasse_coord_021.md` (DEC1 a DEC4, AJ1 e AJ2).

**Veredito: NÃO CONFORME, só em dois pontos.** F1, a forma `/c/` (DEC2) e as formas de F2 e F4 enumeradas no AJ1 estão cumpridas, e nenhuma regra foi afrouxada. Ficam abertas duas brechas sem ofuscação, cada uma corrigível com uma linha que só bloqueia mais:
- G1, contra a letra do AJ1 b ("qualquer execução que cite verificacao_padrao");
- G2, contra a intenção do AJ1 a (formas do PowerShell para PYTEST_*).

[V] = verificado agora (arquivo:linha ou saída). [I] = inferência por rastreio estático.

## 1. Corroboração

- [V] `env -u ORACLE_SANDBOX /c/<redigido L57> -m pytest -q tests/test_guarda_papeis.py` deu **228 passed**, 13 warnings (langsmith), em 1,17 s. O próprio guarda aceitou o comando na forma `/c/` no perfil seguranca: é a prova ao vivo da DEC2.
- [V] Controle negativo em 9f14379 (`controle_negativo_papeis.txt`, última linha): 170 failed, 58 passed. As linhas de F2, F4 e DEC2 negativo (4140 a 4153) caem.
- [V] Os mutantes pedidos no AJ2 foram todos detectados (`mut_r6.md`):
  - m29 (`:36`): F2 só com pytest citado;
  - m30 (`:37`): F2 só no seguranca;
  - m31 (`:38`): F4 só com `.py`;
  - m32 (`:39`): barra aceita sem letra de unidade;
  - m33 (`:40`): `/c/` não aceito;
  - m34 e m35 (`:41-42`): as formas do PowerShell e o export/read/printf.

## 2. Veredito por ponto

| Achado | Status | Evidência |
|---|---|---|
| F1 (palavra pytest escondida) | OK: só residual, sem regra nova [V] | Docstring em `tools/guarda_agentes.py:16-18`. Nenhum teste de `tests/` fixa F1 como LIVRE: o Grep das formas `pyt''est`, `P=pytest`, `$(echo pytest)`, `$'pytest'` e da crase não acha nada |
| F2 (PYTEST_* posto pelo comando) | OK nas formas enumeradas, nos 3 perfis [V]; **brecha G2** | `r6_pytest` testa `RE_PYTEST_POR_AMBIENTE` antes de qualquer filtro de perfil ou de pytest (`:1732`). O `decidir` chama o R6 para todo perfil no shell (`:1826`). Testes em `tests/test_guarda_papeis.py:334-358`, 16 formas × 3 perfis; positivos em `:361-368` |
| F3/DEC2 (`/c/`) | OK [V] | `:1579` e `:1760`. Positivo em `test_guarda_papeis.py:391-395`; negativo (relativo, `/python.exe`, `/cc/`) em `:398-401`. O `/python.exe` só fica fora porque o Python 3.15 não considera absoluto o caminho com uma barra só no Windows [I, pela versão] |
| F4 (seguranca roda o verificacao_padrao) | OK nas formas da sonda [V]; **brecha G1** | `:1735` e `:1742-1745`. Testes em `test_guarda_papeis.py:373-383`; os positivos de leitura (`Get-Item`, `grep`) continuam livres (`:209-210`) |
| Nada afrouxado | OK [V] | Guarda: o diff só acrescenta (234+, 1 linha de docstring trocada). `test_guarda_agentes.py`: só os 8 veículos trocados pela C020 DEC1 (`diff_p3.diff:43-106`) |

## 3. Brechas

### G1: o seguranca roda o script pelo stdin, pelo redirecionamento ou pelo pipe. [I] estático, sonda barrada

Formas que passam:
- `python - < tools/verificacao_padrao.py`
- `cat tools/verificacao_padrao.py | python -`
- `Get-Content tools/verificacao_padrao.py | python -`
- `cat tools/verificacao_padrao.py | python -I -c "import sys; exec(sys.stdin.read())"`

Rastreio:
- `_comandos_simples` descarta o redirecionamento junto com o alvo (`:1595`), então o nome some das palavras do `python`.
- No pipe, o nome está só no `cat`/`Get-Content`, que são SO_TEXTO (`:1742-1745`).
- O `python` vira `stdin` (`:1680`), e o ramo `stdin` só bloqueia com pytest citado (`:1751-1752`). O `-c` sem a palavra pytest devolve None.

O AJ1 b pede "qualquer execução que cite verificacao_padrao", e essas formas citam o nome. Não sondei ao vivo porque o texto da sonda teria o nome dentro de `python -c`, e o R6 o barra (PARE, sem contorno). A sessão principal pode rodar a sonda (L33): `gs.decidir("seguranca", f, {"command": c}, CWD)`, com cada forma acima e com `f` igual a Bash ou PowerShell. O esperado hoje é `(False, "")` nas quatro.

**Mudança mínima** em `r6_pytest`: com o nome citado no seguranca, todo comando simples do texto precisa ser SO_TEXTO. Isso substitui o teste por comando de `:1742-1745`:
```python
if perfil == "seguranca" and NOME_VERIFICACAO in limpo.lower():
    for palavras in cmds:
        resto = _sem_prefixos(palavras)[0]
        if not resto or _nome_comando(resto[0]) not in SO_TEXTO:
            return "o seguranca não roda o tools/verificacao_padrao.py"
```
O bloco fica antes do laço atual. Os positivos `:209-210` continuam livres. O `cd tools && grep ...` passa a ser barrado, o que só bloqueia mais (o seguranca tem Read e Grep).

**Teste:** acrescentar as quatro formas ao parametrizado de `test_guarda_papeis.py:373` (a do Get-Content com ferramenta PowerShell).
- Controle negativo: falham no código atual [I].
- Mutação de controle: a regra atual, por comando (`:1742-1745`).

### G2: PYTEST_* pelo provedor Env: sem a forma `env:PYTEST_`. [V] pela sonda `gs.decidir`

A sonda devolveu `(False, '')` nos três perfis para:
- `New-Item -Path Env: -Name PYTEST_ADDOPTS -Value tests; echo ok`
- `ni Env: -Name PYTEST_PLUGINS -Value x; echo ok`
- `Set-Item -Path Env:/PYTEST_ADDOPTS -Value tests; echo ok`

A primeira é a forma documentada do PowerShell (about_Environment_Variables). Que o `Env:/` funcione no PowerShell é [I]; barrar o texto vale de qualquer modo. No verificador, a mesma forma antes do SCRIPT mudaria a suíte do C8 [I]: o SCRIPT é livre (`:363`) e o prefixo não casa.

**Mudança mínima** em `RE_PYTEST_POR_AMBIENTE` (`:1576`): trocar a alternativa `env:\\?PYTEST_` por `env:[^;|&\n]*?(?<![\w.-])PYTEST_`.

**Teste:** acrescentar a `FORMAS_PYTEST_AMBIENTE` (`test_guarda_papeis.py:334`):
- `("PowerShell", "New-Item -Path Env: -Name PYTEST_ADDOPTS -Value tests; {c}")`
- `("PowerShell", "Set-Item -Path Env:/PYTEST_ADDOPTS -Value tests; {c}")`

Controles:
- Negativo: [V] para a variante `echo ok` (sonda acima) e [I] com `{c}`.
- Mutação de controle: a alternativa atual `env:\\?PYTEST_`.
- Positivo: `grep -n PYTEST_ADDOPTS docs/PROCESSO.md` (`:364`) continua livre, porque não tem `env:`.

## 4. Residuais e decisões do responsável

- **D023 (PENDENTE APROVAÇÃO):**
  - corrigir G1 e G2 como no §3 (recomendado: duas linhas, só bloqueia mais);
  - ou aceitar as duas como residual declarado na docstring (`:16-18`) e no §9 do plano.
- **Sugestão, que não muda o veredito:** o nome `verificacao_padrao` escondido por aspas ou variável (por exemplo `python -m "tools.verificacao_"padrao`) escapa do pré-filtro `:1735`, que olha o texto cru. É o mesmo caso do F1. Convém escrevê-lo na docstring junto do F1, para não ficar um residual implícito.
- **Fora do AJ1 e não avaliado:** variável de ambiente que não é PYTEST_* mas também muda o pytest (`PYTHONPATH` com sitecustomize, `COVERAGE_PROCESS_START`), e configuração por arquivo (`pytest.ini`, `conftest.py`) gravada pelo mecanico.
- **Já declarados e conferidos [V]:** N1, F1 e PYTEST_* herdado do ambiente da sessão (`:16-18`).
