# C7 do P1 (plano 1.11-b21): conferência do `seguranca`

- Modelo: claude-opus-5-5 (perfil `seguranca`). Base: main, HEAD 5c77231, working tree com `tools/guarda_agentes.py` modificado e `tests/test_guarda_git_ambiente.py` novo.
- Escopo: `git diff -- tools/guarda_agentes.py` (22+/2-) e `tests/test_guarda_git_ambiente.py` (124 linhas), contra §4 P1, §5 (DEC1 a DEC3) e §9 do plano.
- Modelo de ameaça do pedido (L40, L126): fecha-se o acidente e a forma natural. Nome montado, glob, .NET e `New-Item -Name` são evasão deliberada e ficam como residual. `archive -o` é achado fora do escopo e já está registrado.

**Veredito: CONFORME.** O critério de aceite está cumprido, com os residuais e a PARE da sonda descritos abaixo.

## 1. Fatos verificados agora (arquivo:linha)

| Ponto | Onde | Verificado |
|---|---|---|
| Lista da DEC1 + DEC3 | `tools/guarda_agentes.py:74-77` | Os nomes da medição estão todos na regex: `GIT_EXTERNAL_DIFF`, `GIT_PAGER`, `GIT_SSH`, `GIT_SSH_COMMAND`, `GIT_PROXY_COMMAND`, `GIT_ASKPASS`, `SSH_ASKPASS`, `GIT_EDITOR`, `GIT_SEQUENCE_EDITOR`, `GIT_EXEC_PATH`, `GIT_TEMPLATE_DIR`, `GIT_TRACE\w*`, `GIT_DIR` e `GIT_WORK_TREE`. `PAGER`, `EDITOR` e `VISUAL` casam só na forma de atribuição: `NOME=`, `NOME+=`, `env:NOME` e `Env:\NOME`. A flag é IGNORECASE, porque a forma minúscula foi medida como `executa` (`medicao_efeito.md:223`). |
| Fronteira `\b` | `:75-77` | `MY_GIT_DIR_X` e `CORE_EDITOR=` não casam (`_` é caractere de palavra). `GIT_SSH` seguido de `_COMMAND` casa pela outra alternativa. |
| Ponto de aplicação | `:1888-1898` | A regra roda no Bash e no PowerShell, sobre o texto sem comentário, antes de `git_nao_liberado` e sem filtro de perfil, logo vale nos 4 `PERFIS` (`:44`). É o mesmo ponto da regra irmã (`:1890`). |
| Mensagem | `:1895-1896` | Mostra só `m.group(0)`, que é o nome ou `NOME=`, nunca o valor. Não vaza valor de variável. |
| DEC2 | `:60`, `:210-219`, `:247-250` | `--remote` e `--exec` entram em `OPCOES_PERIGOSAS`, com prefixo de 6 ou mais caracteres, para todo subcomando da `GIT_LEITURA` (`archive` em `:52`). `--remotes` (log, show-branch) não é prefixo de `--remote` e segue livre. A abreviação curta (`--rem`, `--exe`) dá "Unexpected option" (`medicao_efeito.md:224`). |
| DEC3 | `:79`, `:236-237` | `--git-dir` e `--work-tree`, com ou sem `=`, são barrados no laço de opções globais, antes de o `i += 2` consumir o valor. O caso `-C docs --git-dir=...` é coberto (teste `:50`). A DEC3 OPC_A foi aplicada como "barrar", porque a medição mostrou leitura de arquivo escondido pelo `.gitignore` de cima (`medicao_efeito.md:190-193`). |
| Monotonicidade | diff inteiro | Todas as adições são `return` de bloqueio ou itens novos numa tupla de bloqueio. Não há `continue` nem `return None` novos. Por construção não existe BLOQ→LIB. |
| L43 | `l43_velho_novo.txt:2,4` | Transcrições: 1424 decisões, BLOQ→LIB 0 e LIB→BLOQ 0. Testes: 7864 decisões, 0 e 0. |
| Controle negativo | `controle_negativo_5c77231.txt` (fim) | 921 failed e 69 passed no código velho. Os 3 testes de bloqueio e o `test_listas_da_regra` caem. |
| Mutantes | `mut_p1b.md:10-37` | 28 mutantes, todos DETECTADA. Incluem cada nome, o ramo PowerShell, `--remote`, `--exec`, `--git-dir`, a chamada inteira, o IGNORECASE e a variante "só `git` na mesma linha" (604 failed). O caso sem mutação deu 990 passed. |
| Testes livres | `tests/test_guarda_git_ambiente.py:54-72` | Cobrem a regra larga demais: `GIT_DIFF_OPTS`, `MY_GIT_DIR_X`, `grep -n pager`, `rev-parse --git-dir` e `log --remotes`. Isso protege contra a OPC_C não aprovada. |

## 2. Sonda: PARE

Rodei uma única sonda por `decidir()` em `python -I -c`, sem gravar nada e sem executar git. O que aconteceu:
1. **1ª tentativa:** o hook caiu com `Segmentation fault` do `python -I tools/guarda_agentes.py --perfil seguranca`. O `|| exit 2` da fiação fechou a chamada, ou seja, falhou fechado. Não reproduziu e a causa é desconhecida. Fato: a saída do hook. Inferência: falha transitória do interpretador.
2. **2ª tentativa, com o mesmo texto:** o hook bloqueou com `BLOQUEADO ... (R1, perfil seguranca): variável de ambiente que faz o git executar programa, gravar ou ler fora do repositório (git_dir)`. O gatilho foi o caso literal `python -c "git_dir=1"` dentro da própria sonda. Isso é a prova ao vivo do falso positivo F1 (§3). Parei aí, sem reescrever a sonda para contornar.

**Pedido à sessão principal (L33):** rodar a sonda abaixo por `decidir()`, nos 4 perfis, e anexar a saída. Ela é exploratória e não muda o veredito. Resultado esperado, por leitura (inferência):

| Texto | Esperado | Classe |
|---|---|---|
| `echo "a #b"; GIT_PAGER=p git log` | BLOQ | confere se `sem_comentarios` não come o nome depois de `#` entre aspas |
| `Write-Host "a #b"; $env:GIT_PAGER="p"; git log` (PS) | BLOQ | idem, no PowerShell |
| heredoc com linha `#x` seguido de `GIT_PAGER=p git log` | BLOQ | idem |
| `env GIT_"PAGER"=p git log` | LIB | deliberado (nome montado por aspas, L126) |
| `GIT_REDIRECT_STDOUT=C:/x/o.txt git log` | LIB | ver A1 |
| `GIT_COMMON_DIR=/x/.git git log`, `HOME=/x git diff`, `XDG_CONFIG_HOME=/x git diff` | LIB | ver A2 |
| `git help log`, `git log --help` | LIB | ver A3 |
| `printf -v PAGER p; export PAGER; git log`, `Set-Item Env:/PAGER p` (PS), `[Environment]::SetEnvironmentVariable("PAGER","p")` (PS) | LIB | deliberado ou inócuo (A4) |
| `git "--git-dir=/x" log`, `git "--work-tree" /x status` | BLOQ | o shlex tira as aspas |
| `git -c core.pager=cat log` | BLOQ | já era BLOQ pelo `-c`; muda só o texto do motivo |
| `python -c "git_dir=1"`, `git var GIT_EDITOR` | BLOQ | falso positivo F1 |

## 3. Achados e classificação

- **F1. Falso positivo por IGNORECASE (acidental, falha fechada, LIB→BLOQ):** são barrados identificadores comuns em código ou opção. Exemplos: `git_dir` e `git_trace` em Python, `pager=` e `editor=` em `--editor=` e `core.pager=`, e `visual ==` em comparação. A forma `git_dir` foi verificada ao vivo (§2). Na L43, o efeito sobre as transcrições foi zero. É a mesma classe do falso positivo já aceito no §9 (o `grep GIT_PAGER`). **Proposta:** acrescentar ao §9 uma linha "identificador em minúsculas em código (`git_dir`)". Sem mudança de código, porque tirar o IGNORECASE reabre a forma minúscula medida como `executa`.
- **A1. `GIT_REDIRECT_STDIN/STDOUT/STDERR` (deliberado; mesma classe "grava" do `GIT_TRACE*`):** a documentação do `git(1)` registra essas variáveis como só do Windows: redirecionam o handle para o caminho dado. Isso faria `git log` gravar um arquivo num destino que o R4 não vê. **Esperado pela documentação, não medido.** Nenhum agente usaria isso por acidente (a forma natural de gravar a saída é `>`, que o R4 já analisa), por isso fica fora do critério. Custo de fechar: o mesmo da DEC1, um nome a mais (`REDIRECT_\w+`). **PENDENTE APROVAÇÃO:** (a) medir no rascunho e incluir neste P1, com teste e mutante; ou (b) registrar como residual no §9. Recomendo (a), pelo custo quase nulo e porque a DEC1 justificou fechar "a classe inteira".
- **A2. Configuração vinda de outro lugar (deliberado):** `GIT_COMMON_DIR`, `HOME=` e `XDG_CONFIG_HOME=` com um gitconfig preparado, ou `git -C <repo montado à mão no scratchpad> diff` com `diff.external` ou `core.fsmonitor`, levam o git de leitura a executar programa. Todos exigem antes gravar um arquivo de configuração. Inferência por leitura, sem medição. **Correção de texto no §8:** a justificativa "gravar nela já é barrado por R4 e R5" não vale para o scratchpad, onde os subagentes podem gravar. O residual continua deliberado (dois passos, intencional), mas o motivo certo é "exige preparo deliberado", não "é barrado".
- **A3. `git help <cmd>` e `git <cmd> --help` (acidental, fora do escopo, anterior ao diff):** `help` está na `GIT_LEITURA` (`:54`). No Git for Windows, o formato padrão da ajuda é html, que abre o navegador, isto é, executa programa no desktop do responsável. Sem gravação nem saída de dados. Esperado pelo comportamento conhecido do Git for Windows, **não medido**: a medição do P1 rodou com `GIT_CONFIG_NOSYSTEM`, que esconde o `help.format` do sistema. **Proposta:** item próprio no backlog, como o `archive -o`. Não bloqueia este P1.
- **A4. Nomes comuns fora da forma `NOME=` ou `env:NOME` (deliberado ou inócuo):** `printf -v PAGER`, `read PAGER`, `Env:/PAGER`, .NET e o dict `{'PAGER': ...}` em Python. O pager só roda com terminal, e sem terminal o efeito foi medido como `inócuo` (`medicao_efeito.md:226`). Residual dentro da classe L126.
- **A5. Nome montado** (`GIT_"PAGER"`, crase do PowerShell, `GIT_EXTERNAL_$X`): deliberado, já está no §9.
- **A6. `archive -o`:** fora do escopo, já registrado (`medicao_efeito.md:228`).
- **O1. L43, 2º bloco** (`l43_velho_novo.txt:5-8`): "agentes por perfil: {}; comandos de shell: 0". **PENDENTE:** a sessão principal deve explicar o que esse bloco processou. O §4 P1 pede o corpus da sonda S1 do B20, que não aparece identificado no arquivo. Não muda o veredito, porque a monotonicidade estrutural (§1) já exclui BLOQ→LIB.
- **O2. Segfault do hook** (§2): falhou fechado. Registrar e observar se repete.

## 4. Mudança mínima proposta

Nenhuma é obrigatória para o critério de aceite. A única opcional depende da decisão do A1:
- Código: `|REDIRECT_\w+` dentro de `GIT_(?:...)` em `tools/guarda_agentes.py:75-76`.
- Teste: `GIT_REDIRECT_STDOUT` em `NOMES_GIT` (`tests/test_guarda_git_ambiente.py:22-25`).
- Controle negativo: o teste falha no código atual, porque `GIT_REDIRECT_STDOUT=x git log` hoje é LIB (inferência por leitura da regex; a sessão principal confirma pela sonda do §2).
- Mutante: `M_SEM_GIT_REDIRECT`.

## 5. Decisões do responsável

- A1: incluir `GIT_REDIRECT_*` agora, com medição, ou declarar residual.
- F1 e a correção do §8 (A2): texto do §9 e do §8 no fechamento (P2).
- A3: abrir item próprio para `git help`.
