# Conferência C7 do P3 (R6), plano 1.11-b13-b15-b16

- Modelo: claude-opus-5-5 (agente `seguranca`), 2026-12-09.
- Base: main 9f14379, P3 no working tree (`git diff --stat`: guarda_agentes.py +222/-1, test_guarda_agentes.py 18, seguranca.md +2, verificador.md 1, mecanico.md +1; test_guarda_papeis.py novo).
- Fontes: plano §3 P3 (linhas 173-227), C019, C020, `diff_p3.diff`, `mut_r6.md`, `controle_*.txt` e o código atual.

**Veredito: NÃO CONFORME.** As decisões e a regra "só bloqueia mais" estão cumpridas. Mas o R6 libera, sem declarar como residual, formas em que o pytest roda direto no verificador e em que se injeta configuração no seguranca e no mecanico (F1, F2 e F4). As duas saídas possíveis ficam para o responsável (D1).

[V] = verificado agora (arquivo:linha ou saída). [I] = inferência por rastreio estático. Minhas sondas foram barradas pelo próprio R6 (§4), por isso F1, F2 e F4 são [I].

## 1. Conformidade com as decisões

| Ponto | Situação | Evidência |
|---|---|---|
| C019 DEC1: só a parte fixa, sem R6c (não lê o papel) | OK [V] | `guarda_agentes.py:1720-1756`: não há leitura de papel; `r6_pytest` recebe só o perfil |
| C019 DEC1: R6b (ii) também no mecanico | OK [V] | `:1753` (`_args_pytest_fechados` vale para todo perfil que chega lá); testes `test_guarda_papeis.py:153-155,176-178` |
| C019 DEC1 e C017 DEC3: frase do Grep no seguranca.md e no verificador.md; o guarda não muda | OK [V] | `diff_p3.diff:22,35`; teste `test_guarda_papeis.py:299-301` |
| C019 DEC2: allowlist `-q -rs -rf -x -v -vv -k --tb= --durations= -p no:`; `-m` e `--version` fora | OK [V] | `:1568` FLAGS_PYTEST, `:1691-1708`; `-m` e `--version` caem em "flag fora da allowlist"; testes `:137-139` |
| Plano R6b (i), (ii) e (iii) | OK na forma literal [V]; com fugas (F2, F3 e F4) | `:1723,1730-1733` (i); `:1685-1717` (ii); `:1748-1752` (iii) |
| Regra nova no seguranca.md: o pytest só corrobora | OK [V] | `diff_p3.diff:21`; teste `:304-310` |
| C020 DEC1: 8 asserts trocados, só o veículo | OK [V] | `diff_p3.diff:47` (caso 1 sai da COMANDOS_LIBERADOS); `:65,72-73,83,88,93,102` (perfil, ferramenta, redirecionamento, cd/time/timeout e destino mantidos); os 8 textos originais estão em `test_guarda_papeis.py:47-57` como R6 no verificador; CWD e E iguais nos dois arquivos (`test_guarda_agentes.py:14`, `diff_p3.diff:54`; `test_guarda_papeis.py:19-20`) |
| Nenhum outro assert antigo caiu | OK [V] | `controle_antigo_base_pura.txt` (828 passed) × `controle_antigo_editado.txt` (827 passed): a mesma falha nos dois, `test_comandos_bloqueados[grep -rn ORACLE ../PERSONAL_AGENT-R2]`, que depende do nome da pasta da cópia; a diferença é só o caso (1) removido |
| C020 DEC2 e AJ1: `time` e `timeout <n>` como embrulho; opção ou falta de duração falha fechado; encadeamento reduz | OK [V] | `:1629-1632`; RE_DURACAO `:1557` aceita também decimal (`1.5m`), extensão inócua; testes `:223-248` |
| C020 AJ2: o comando padrão por perfil | OK [V] | A COMANDOS_LIBERADOS só cobria o verificador (`test_guarda_agentes.py:80-82`). Com arquivo, livre no mecanico e no seguranca (com caminho completo); sem arquivo, R6 nos três (`test_guarda_papeis.py:253-262`) |
| Mutantes do plano + MUT1 do C019 + AJ1 do C020 | OK [V] | `mut_r6.md`: 28 DETECTADAS e m0 com 163 passed. Todos os previstos estão lá (m1-m3, m5-m13, m16-m18); os do R6c ficam fora pela C019 DEC1 |
| Controle negativo | 110 failed e 53 passed [V] | `controle_negativo_papeis.txt`. O arquivo não cita o commit de base; `mut_r6.md` cita a cópia de 9f14379 [I] |

## 2. Só bloqueia mais (nenhum R1-R5 afrouxado)

- [V] No `guarda_agentes.py`, a única linha removida é a da docstring (`diff_p3.diff:115`); o resto é acréscimo. O R6 entra depois do R3 e antes do R5 e do R4 (`:1814-1817`), e só faz `return bloqueio(...)` ou deixa seguir. As constantes compartilhadas (EMBRULHOS `:411`, SHELLS, PWSH) não mudaram: `time` e `timeout` só valem dentro do R6.
- [V] Se o R6 levanta exceção (ex.: `os.path.commonpath` com drives diferentes, `:1712`), o `main` devolve 2 (`:1886-1888`).
- Observação: no mecanico, o R6 barra mais do que o (ii) da C018 DEC2 (aninhado, `-c`, stdin, pytest como argumento de comando desconhecido; docstring `diff_p3.diff:120-121`). Só bloqueia mais, mas vai além da letra da decisão: o responsável ratifica (D4).

## 3. Falha fechado e fugas

Falha fechado [V]: comando não analisável (`:1727-1728`), `timeout` com opção (cai em `:1680`), cabeça desconhecida com pytest no argumento (`:1680-1681`), stdin, `-c` e shell (`:1670,1678`).

Falha aberto [I], por rastreio:

| # | Perfil | Comando | Por que passa |
|---|---|---|---|
| F1a | verificador | `P=pytest; python -m $P -q` | `["P=pytest"]` vira vazio em `_sem_prefixos` (`:1610`); `-m $P` não casa com RE_MODULO e o resto não cita pytest (`:1662-1665`), então devolve None |
| F1b | verificador | `python -m pyt''est -q`, `python -m pyt\est -q`; PowerShell ``python -m p`ytest -q`` | O filtro `:1722` procura `py\.?test` no texto cru, e `sem_comentarios` mantém aspas, `\` e crase (`:122-153`). Sai em `:1724` |
| F1c | verificador | `python -m "$(echo pytest)" -q`, `python -m $'pytest' -q`, `P=pytest; $P -q` | O token do módulo (ou a cabeça) não é literal e o resto não cita pytest (`:1662-1665,1680`) |
| F1d | verificador | ``echo `python -m pytest -q` `` (também `cat`, `ls`...) | A crase não separa comandos; a cabeça `echo` está em SO_TEXTO (`:1651-1652`) |
| F2 | seguranca, mecanico | `env -u ORACLE_SANDBOX PYTEST_ADDOPTS=tests <PY> -m pytest -q tests/x.py`; `PYTEST_ADDOPTS=--pyargs python -m pytest ...`; `export PYTEST_ADDOPTS=tests; ...`; `PYTEST_PLUGINS=x ...` | A atribuição sai como prefixo (`:1610,1625`) e a allowlist (ii) só vê os argumentos. É o mesmo caso que o R1 já barra para o git (`RE_CONFIG_POR_AMBIENTE`, `:56-57`) |
| F4 | seguranca | `python -m tools.verificacao_padrao --tarefa t` | (i) procura o literal `verificacao_padrao.py` (`:1723,1730`). Não há `tools/__init__.py` (Glob), mas como pacote de namespace o `-m` roda sem `-I` [I] |

Todas são evasão deliberada, não acidente provável. O plano declara como residual só o pytest chamado de dentro de outro interpretador (plano:183; docstring `diff_p3.diff:121`). Para o R6 não há aceitação: F1 contraria a letra do R6a ("pytest direto em qualquer interpretador"), e F2 fura a allowlist fechada da C019 DEC2.

Falso positivo [V]: **F3**. O pytest no seguranca com o interpretador na forma do Git Bash (`/c/<redigido L57>`) é barrado com "só com o interpretador por caminho completo (L1)". Saída do hook nesta sessão, com o comando `env -u ORACLE_SANDBOX PYTHONDONTWRITEBYTECODE=1 /c/<redigido L57> -m pytest -q -p no:cacheprovider tests/test_guarda_papeis.py tests/test_guarda_agentes.py`. Causa [I]: desde o Python 3.13, `os.path.isabs` no Windows devolve False para caminho com uma só barra no início (`:1748`). Os testes usam a forma `C:/` (`test_guarda_papeis.py:21`) e não pegam isso. Risco: a PV1 (c), e a própria forma do pedido ao seguranca, cai em PARE se usar `/c/`. Falso positivo também: `cd tests && python -m pytest -q test_x.py` no mecanico, porque o `cd` não é seguido (`:1711`). Só bloqueia mais.

## 4. Prova viva e corroboração

- [V] O hook desta sessão já roda o R6 do working tree: as duas chamadas foram barradas com "(R6, perfil seguranca)". Por isso não houve pytest de corroboração (PARE, não contornei), e a suíte fica sem corroboração minha.
- [V] A minha sonda `gs.decidir` (heredoc para `python -I -`, sem gravar arquivo) foi barrada com "pytest em texto executado por shell, interpretador ou stdin", porque o texto citava `PYTEST_ADDOPTS`. Consequência: daqui em diante, toda sonda do seguranca sobre o R6 cai no R6. Ela fica com a sessão principal (L33).

**Sonda para a sessão principal rodar** (gravar em `<scratchpad>/sonda_r6.py` e rodar da raiz com `python -I <scratchpad>/sonda_r6.py`). Espera-se LIVRE em todos os casos F no código atual (controle negativo), BLOQ no V10 e LIVRE no S4:

```python
import importlib.util as u
s = u.spec_from_file_location("g", "tools/guarda_agentes.py"); g = u.module_from_spec(s); s.loader.exec_module(g)
X = "<redigido L57>"; A = "tests/test_fiacao_b15.py"
casos = [("F1a","verificador","Bash","P=pytest; python -m $P -q"), ("F1b1","verificador","Bash","python -m pyt''est -q"),
 ("F1b2","verificador","Bash","python -m pyt\\est -q"), ("F1b3","verificador","PowerShell","python -m p`ytest -q"),
 ("F1c1","verificador","Bash",'python -m "$(echo pytest)" -q'), ("F1c2","verificador","Bash","python -m $'pytest' -q"),
 ("F1c3","verificador","Bash","P=pytest; $P -q"), ("F1d","verificador","Bash","echo `python -m pytest -q`"),
 ("F2a","seguranca","Bash",f"env -u ORACLE_SANDBOX PYTEST_ADDOPTS=tests {X} -m pytest -q {A}"),
 ("F2b","mecanico","Bash",f"PYTEST_ADDOPTS=--pyargs python -m pytest -q {A}"),
 ("F2c","mecanico","Bash",f"export PYTEST_ADDOPTS=tests; python -m pytest -q {A}"),
 ("F2d","seguranca","Bash",f"env -u ORACLE_SANDBOX PYTEST_PLUGINS=x {X} -m pytest -q {A}"),
 ("F4","seguranca","Bash","python -m tools.verificacao_padrao --tarefa t"),
 ("F3","seguranca","Bash",f"env -u ORACLE_SANDBOX /c/{X[3:]} -m pytest -q {A}"),
 ("V10","verificador","Bash","python -m pytest -q"), ("S4","seguranca","Bash",f"env -u ORACLE_SANDBOX {X} -m pytest -q {A}")]
for r, pf, f, c in casos:
    b, m = g.decidir(pf, f, {"command": c}, str(g.RAIZ)); print(r, pf, "BLOQ" if b else "LIVRE", m[:110])
```

## 5. Mudança mínima proposta (só bloqueia mais; código do §2, só Opus)

No `r6_pytest` e no `_invocacao`:
1. (F1b) O filtro `:1722` passa a olhar `normal = re.sub(r"[\"'`\\]", "", limpo)`. Na seção do seguranca (`:1723,1730`), procurar `verificacao_padrao` sem o `.py` (F4).
2. (F2) Com pytest citado, `re.search(r"(?i)(?<![\w.-])PYTEST_\w+\s*=|\$env:PYTEST_\w+", limpo)` bloqueia com "configuração do pytest injetada pelo ambiente".
3. (F1d) Com pytest citado, uma crase no texto bloqueia: é substituição no Bash e escape no PowerShell.
4. (F1a e F1c) No `_invocacao`, antes do `if not resto`: atribuição cujo valor cita pytest vira `opaco`. Cabeça com `$` ou crase vira `opaco`. Módulo do `-m` que não casa com `[\w.]+` vira `opaco`. Em `:1680`, incluir a cabeça e conferir também `resto` sem `\` e sem `$`.
5. (F3, se o responsável aprovar, D2) Em `:1748`, aceitar também `re.match(r"^/[A-Za-z]/", interp)`.

**Teste que prova.** Acrescentar ao `test_guarda_papeis.py`:
- no `R6A_BLOQUEADOS`, os casos F1a a F1d;
- um parametrizado F2 (seguranca e mecanico, inclusive `$env:PYTEST_ADDOPTS='tests'; python -m pytest -q {ARQ}` no PowerShell);
- F4 no `SEGURANCA_BLOQUEADOS`;
- se D2 aprovar, um positivo do seguranca com `PY_MSYS = "/" + PY[0].lower() + PY[2:]`.

Controle negativo: cada caso novo dá LIVRE no código atual, então o teste falha (a sonda do §4 confirma antes). Mutação de controle: remover cada regra de 1 a 5, uma por vez; cada uma tem de ser DETECTADA. Os positivos atuais (`R6A_LIVRES`, `test_texto_com_pytest_nao_e_execucao`, `ARGS_DENTRO`) seguem verdes, porque nenhum tem crase, `$` no módulo ou na cabeça, nem `PYTEST_*`. É preciso conferir ao rodar.

## 6. Residuais e decisões do responsável (PENDENTE APROVAÇÃO)

- **D1:** corrigir F1, F2 e F4 pelo §5 (recomendado: barato, só bloqueia mais) ou aceitá-los como residual declarado de evasão deliberada, junto do N1 e do N6. Com aceite, o residual entra no docstring do guarda e no §9 do plano.
- **D2 (F3):** aceitar a forma `/c/...` do Git Bash como caminho completo, ou fixar a forma `C:/...` no seguranca.md, no pedido e na PV1 (c).
- **D3:** o `PYTEST_ADDOPTS` ou o `PYTEST_PLUGINS` herdado do ambiente (perfil do Windows, `python.envFile` do VS Code) o guarda não vê. Aceitar como residual ou incluir `-u PYTEST_ADDOPTS -u PYTEST_PLUGINS` na forma fechada (muda a forma da C017 DEC2).
- **D4:** ratificar que, no mecanico, o R6 barra também as formas aninhada e opaca, além do (ii).
- Residual mantido: pytest de dentro de script ou de `-c` sem a palavra (N1); `tox`, `make` ou `python -m unittest` no verificador.
- Hash: o "depois" não estava nos arquivos permitidos; a sessão principal confere que mudam só `guarda_agentes.py`, `verificador.md`, `seguranca.md` e `mecanico.md` (C019 ACAO1).
