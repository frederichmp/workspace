# Conferência C7 do P1 (plano 1.11-b20): perfil `verificador_leitura` e R6L

- Quem confere: `seguranca`, modelo claude-opus-5-5. Data: 2026-12-11. Base: `main`, HEAD `8da51b6`.
- Objeto: `git diff HEAD -- tools/guarda_agentes.py` (58+, 8-) e `tests/test_guarda_leitura.py` (novo, 188 linhas).
- Hash conferido agora: `tools/guarda_agentes.py` sha256 `6ce40608...f22fd`, igual ao `hash_fiacao_antes_c7.txt`; `tests/test_guarda_leitura.py` sha256 `9857e3ab...6362`.

## Veredito: CONFORME

O R6L cumpre a DEC1 OPC_A. Os 3 perfis antigos não mudam de veredito. Nenhuma asserção antiga mudou. Um ajuste de texto é recomendado (A1), sem efeito na segurança, e há residuais de evasão deliberada que o responsável precisa decidir (§4).

## 1. Fatos verificados

| Ponto | Evidência |
|---|---|
| Perfil novo no argparse; perfil inválido falha fechado | `tools/guarda_agentes.py:42`, `:1940`, `:1943-1945` |
| R4 do perfil igual ao do `verificador` (shell, ferramenta desconhecida que grava, Write/Edit) | `:44`, `:1887`, `:1908`, `:1926`. O ramo `NOME_DECISAO` continua só no `seguranca` (`:1929`) |
| R1, R2, R3, R6 e R5 rodam antes do R6L, sem mudança | `:1862-1886`. R6L em `:1892-1896`, depois do R4 |
| (a) lista de liberação = `SO_TEXTO` como está, depois de `_sem_prefixos` (atribuição, `env`, `EMBRULHOS`, `timeout <n>`) | `:1807-1818`; `SO_TEXTO` em `:1567-1570`, que não mudou; `EMBRULHOS` em `:419` |
| `env`/`time` sozinho barrado (o `env` imprimiria o ambiente) | `:1811-1815` |
| (b) texto: interpretador Python com versão e `.exe`, pytest (`RE_PALAVRA_PYTEST`), `verificacao_padrao`, no texto cru e no texto sem aspas e sem barra invertida | `:1786-1787`, `:1799-1804` |
| (c) falha fechada: `$(`, crase, `<(`/`>(` barrados; tokenização com erro barra; PowerShell barrado inteiro | `:1789`, `:1805-1809`, `:1797-1798` |
| Exceção no meio barra (exit 2) | `:1954-1956` |
| Única mudança de texto nos perfis antigos: a mensagem do R6 virou f-string, com o mesmo texto para `verificador` | `:1768-1769`; o teste `tests/test_guarda_leitura.py:178` prende o texto antigo |
| Nenhum teste antigo alterado | `git status --short -- tests/ tools/`: só ` M tools/guarda_agentes.py` e `?? tests/test_guarda_leitura.py` |
| Pytest de corroboração (sem `ORACLE_SANDBOX`, interpretador por caminho completo): `tests/test_guarda_leitura.py`, `tests/test_guarda_agentes.py`, `tests/test_guarda_papeis.py` | `1392 passed, 13 warnings` |
| Sem regressão diferencial: `decidir` do `8da51b6` (pelo `git show`, em memória) contra o working tree, nos 3 perfis antigos, Bash e PowerShell, com toda a tabela `BLOQUEADOS + LIVRES` do teste e mais 10 casos de ataque | `casos 360 diferencas 0` |
| Controle negativo contra `255c70b` | `controle_negativo_255c70b.txt`: 43 failed, 177 passed |
| Mutantes do §4 P1 (sem chamada, sem (a), sem (b), sem `py`, sem pytest, sem o nome do script, sem tirar aspas, sem substituição, sem PowerShell, prefixo sozinho, R4 como o do `mecanico`, perfil fora) | `mut_r6l.md`: 12 DETECTADAS, 0 PASSOU |

Divergência de redação, mais restritiva: o §4 P1 (`docs/plans/1.11-b20.md:43`) diz que o R6L vale "no Bash e no PowerShell", mas o código barra o PowerShell inteiro (`:1797`). Isso cumpre a parte (c) e o critério "sem PowerShell" do pedido, e a docstring registra a escolha (`:19-22`). O P2 tem de dar ao agente o Bash, não o PowerShell, e o §9 ou o commit devem citar a troca.

## 2. Ajuste recomendado (não bloqueante)

**A1: rótulo e texto do bloqueio de pytest no perfil novo.** O R6 roda antes do R6L (`:1877`), então `python -m pytest -q` e `pytest tests/x.py` param no R6 com o texto "o verificador_leitura não roda pytest direto (a suíte dele só roda dentro do tools/verificacao_padrao.py)" (`:1768-1769`). O texto é falso para este perfil e sugere rodar o script; o §4 (`:49`) pede que o bloqueio diga "R6L". O fluxo continua falhando fechado: o script também é barrado pelo R6L.
- Isto vem da leitura do código. A sonda que o mediria foi barrada pelo guarda (R6, `PYTEST_` no texto da sonda); parei e não refiz.
- Mudança mínima: em `:1768`, ramo próprio para `verificador_leitura`, com o texto "o verificador_leitura não roda pytest (papel de leitura; o resultado vem do arquivo do C8)", sem mudar o texto do `verificador`.
- Teste: `motivo = _barra("python -m pytest -q")`; `assert "verificacao_padrao" not in motivo`. Falha no código atual. O `tests/test_guarda_leitura.py:178` continua prendendo o texto do `verificador`.

## 3. Ataque

- **TOCTOU e concorrência:** não se aplicam. O guarda decide sobre o texto, sem estado.
- **Ambiente:** o R6L não lê ambiente nem `.env`. O R2 continua antes (`:1869-1874`).
- **Comentário:** `ls #$(python)` passa (False). Está certo: o bash também trata como comentário (`sem_comentarios`, `:153-158`).
- **Variável no nome do comando** (`X=pyth; Y=on; $X$Y -V`): barrada pela (a), porque `$X$Y` não está no `SO_TEXTO`.
- **Heredoc:** o corpo vira comando simples e é barrado, a menos que seja do `SO_TEXTO`. Falha fechado.

## 4. Residuais de evasão deliberada medidos agora (PENDENTE APROVAÇÃO: registrar no §9 ou endurecer)

Com o código atual, `decidir('verificador_leitura', 'Bash', ...)` devolve `(False, '')` para:

1. `docs/entregas/t/ls`: script de nome igual a um comando liberado, chamado por caminho. O `_nome_comando` (`:945-946`) fica só com o nome base. O script pode ser gravado com Write em `docs/entregas/`, e o conteúdo do Write não é conferido quanto a interpretador.
2. `PATH=docs/entregas/t:$PATH ls`: a mesma coisa, pela atribuição de prefixo.
3. `rg --pre bash x docs/entregas/t/a.sh`: opção do `rg` que executa programa.
4. `env -S'bash a.sh' ls`: `-S` colado ao valor. As formas separadas são barradas.
5. `LESSOPEN="|bash %s" less a`.
6. `echo $[a]`, com `a` montado sem `$(` literal (avaliação aritmética de subscrito).
7. `sudo ls`: `sudo` está em `EMBRULHOS` (`:419`). O sudo do Windows 11 eleva com UAC; risco de acidente baixo.

Todos exigem montagem deliberada. Ficam fora do alcance de um guarda contra acidente, como o critério da L126 citado no §9 (`docs/plans/1.11-b20.md:114`). Mas são de outra classe da que o §9 registra ("nome de interpretador montado"): é um comando liberado que executa outro programa.

Endurecimento mínimo opcional, só no R6L, se o responsável quiser:
- **H1:** comando com `/` ou `\` no nome é barrado. Teste: `_barra("docs/entregas/t/ls")` e `_barra("./ls")`.
- **H2:** atribuição a `PATH` (prefixo, solta ou no `env`) é barrada. Teste: `_barra("PATH=docs/entregas/t:$PATH ls")`, mantendo livre `LC_ALL=C grep ...`.

Os dois testes falham no código atual (a sonda acima deu `(False, '')`). Os itens 3 a 7 ficam como residual registrado, sem enumeração de opções, pelo mesmo critério da L126. Se o responsável escolher endurecer, a mudança volta ao Opus e ao C7, com mutante de cada parte.

## 5. Observação de execução

O pytest de corroboração rodou com `-p no:cacheprovider`, mas sem `PYTHONDONTWRITEBYTECODE=1`. Pode ter gerado `__pycache__` em `tests/` (ignorado pelo git, se o `.gitignore` o cobrir; não conferi). A sonda diferencial carregou os dois guardas em memória (`python -I -c`, `git show` por subprocesso) e não gravou arquivo.
