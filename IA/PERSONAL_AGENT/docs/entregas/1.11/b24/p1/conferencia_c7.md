# C7 do P1 (plano 1.11-b24): `git archive --add-file` no R1

Conferente: `seguranca`, claude-opus-5-5, 2026-12-12. Base `main` = `0243e34`, diff do working tree em `tools/guarda_agentes.py`. Modelo de ameaça do pedido: acidente de subagente, não sandbox (PROCESSO §3). DEC1 e DEC2 em OPC_A, aprovadas.

**Veredito: PENDENTE.** O diff do `--add-file` está conforme ao medido e às DEC1/DEC2. A varredura L141/L142 achou uma via nova da mesma classe no `git blame` (subcomando da `GIT_LEITURA`), que imprime o conteúdo de arquivo arbitrário direto no stdout. Pelo plano (§4 P1, linha 48), "achado novo da mesma classe vira DEC nova antes do commit": a DEC3 abaixo é do responsável.

## 1. O diff do `--add-file` (fato verificado)

- `tools/guarda_agentes.py:67-68`: `"--add-file"` entra na `OPCOES_PERIGOSAS`; o comentário em `:64-66` registra a medição.
- `_opcao_perigosa` (`:224-235`) varre **todos** os `args`, inclusive os que vêm depois de `--` (falha fechada), com prefixo de 6+ caracteres (`:231`). O filtro do `archive` (`:227`) tira só o `--output`; o `--add-file` vale no `archive`.
- Chamada: `git_nao_liberado` (`:274-277`) para todo subcomando da `GIT_LEITURA` (`:51-56`); `decidir` chama o R1 em `:1976` antes do R2 (`:1980`), no Bash e no PowerShell (`:1965-1966`), sem ramo por perfil antes dele. A continuação de linha é juntada antes (`sem_comentarios`, `:159`).
- Cobertura do medido (`medicao.md`):

| Forma medida | Teste (`tests/test_guarda_git_archive_add_file.py`) | Decisão |
|---|---|---|
| `=` e separada | `:33-34` | R1 |
| glob separado (`.en?`, `.en*`), que leva o `.env` sem o nome | `:35-36` | R1 (independe do glob: barra pelo nome da opção) |
| glob colado | `:37` | R1 |
| fora do repositório, `-C`, `--prefix`, opção depois do `HEAD`, repetida | `:38-41`, `:44` | R1 |
| `--add-f`, `--add-fil` (aceitas pelo git) | `:42-43` | R1 |
| `--add-` (ambígua) | `:46` | R1 por falha fechada |
| `--add` (ambígua, 5 caracteres) | `:65` | livre; o git recusa (medido) |
| `-o` com destino permitido não libera | `:48` | R1 |
| PowerShell | `:98-101` (só `verificador`) | R1 |

- O `git-archive.html` instalado (`:525`) só traz a forma longa; não há opção curta do `--add-file`.
- DEC2 OPC_A: `--add-virtual-file` e `--worktree-attributes` livres (`:61-63`, `:119`). O medido sustenta isso: o conteúdo virtual vem da linha de comando (2 bytes, não os 31 do disco), e os atributos só tiram ou substituem o que vem do índice (`export-subst` expande `$Format:` com dados de commit, não de arquivo).
- Efeito fora do `archive`: o prefixo vale para toda a `GIT_LEITURA`. Nenhuma opção de leitura começa com `--add-` (L43: 0 mudanças nas 1458 chamadas reais).
- Corroboração (não substitui o [C] da sessão principal): `pytest -q -p no:cacheprovider tests/test_guarda_git_archive_add_file.py tests/test_guarda_git_archive_help.py tests/test_guarda_git_ambiente.py` resultou em **1525 passed**.
- Controle negativo (`controle_negativo.txt`): 67 falhas em `0243e34`. Os 5 mutantes foram DETECTADOS (`mut_p1.md`).

**Ponto 1: CONFORME.**

Observações, sem bloqueio:
- (o1) A `l43_velho_novo.txt:1` conta 1458 chamadas de shell; o plano (§1, `:18`) dizia 1472. Para o fechamento, dizer por que a base diminuiu (deduplicação ou transcrição removida).
- (o2) A `l43_velho_novo.txt:4` traz 112 LIB->BLOQ, mas lista só as 32 do `mecanico` (16 textos × 2 ferramentas). Pela conta, 4 perfis dariam até 128. Pôr no arquivo a quebra por perfil, para mostrar que as 80 não listadas são as mesmas pretendidas.
- (o3) O PowerShell só é testado no `verificador`. O R1 não depende do perfil (`:1965-1979`), e o corpus da L43 cobre o PowerShell no `mecanico`. Não é exigência.

## 2. Varredura L141/L142: achado novo no `git blame`

A `medicao.md:27` varreu só as opções do `git-archive`. O pedido também cobre o `git(1)` e a mesma classe, ou seja, opção de subcomando liberado que lê arquivo do disco fora do índice e o põe na saída. Fonte: os `git-*.html` instalados (git 2.55.0.windows.5) dos subcomandos da `GIT_LEITURA`, procurando `<file>`.

### Medido agora

Medi com um arquivo-sentinela no scratchpad (`SENTINELA_C7_A=`, `SENTINELA_C7_B=`, sem valor). Não citei o `.env` nem usei um repositório de rascunho: só li o `CLAUDE.md` rastreado, com `git blame` no projeto.

| Forma | Saída |
|---|---|
| `git blame --contents <arq> -- CLAUDE.md` | **conteúdo inteiro do arquivo**, linha a linha (`External file (--contents) … SENTINELA_C7_A=`) |
| `--cont <arq>` e **`--con <arq>` (5 caracteres)** | iguais: o git aceita a abreviação |
| `--co`, `--c` | `ambiguous option (could be --color-by-age or --contents)` |
| `git blame -S <arq> -- CLAUDE.md` e `-wS <arq>` | `error: bad graft data: <linha>`, uma por linha: **todas as linhas** |
| `git blame --ignore-revs-file <arq>` e `--ignore-revs <arq>` | `fatal: invalid object name: <1ª linha>` |
| `git grep -f <arq> HEAD -- CLAUDE.md` | nada (rc 0); só ecoaria uma linha que fosse regex inválida |

### Decisão do guarda atual (inferência pela leitura do código)

`git blame --contents .en? -- README.md` passa **LIVRE** nos 4 perfis:
- `blame` está na `GIT_LEITURA` (`:52`);
- `--contents` não é prefixo de nenhuma entrada da `OPCOES_PERIGOSAS` (`:67-68`);
- `-S` não casa `^-[A-Za-z]*O` (`:233`);
- o R2 (`:98`) exige `.env` literal e não vê `.en?`. É a mesma premissa que o plano mediu para o `--add-file .en?` (§1, `:15`).

Com o glob separado, o Bash expande `.en?` e o `.env` sai **no stdout**, sem tar no meio. A exposição é mais direta que a do B24.

A sonda que confirmaria isso ficou com a sessão principal (§4).

### Demais candidatos (fora da classe ou já cobertos)

- `-O<orderfile>` (`diff`, `log`): já barrado pelo grupo curto `-…O` (`:233`).
- `--skip-to` e `--rotate-to`: recebem nome de caminho, não leem arquivo.
- `log -L`: lê de commit.
- `ls-files -X`/`--exclude-from`: padrões, que não são impressos.
- `grep -f`: só ecoa linha que seja regex inválida (residual baixo, r2).
- `cat-file --batch`, `rev-list --stdin`, `check-attr --stdin` com `< .en?`: quem lê é o shell, como no `cat .en?` (fora de escopo, plano §8; r1).

**Ponto 2: NÃO CONFORME no escopo do pedido.** É via da mesma classe, e o plano manda abrir DEC nova antes do commit.

## 3. DEC3 (PENDENTE APROVAÇÃO): o `git blame` que lê arquivo

O `-S` é pickaxe no `log` e no `diff`, e o `--ignore-rev <rev>` é legítimo. Por isso a regra não deve entrar na `OPCOES_PERIGOSAS` global, e o prefixo de 6+ não alcança o `--con`.

- **OPC_A (minha recomendação):** regra só para o `blame`, dentro do ramo da `GIT_LEITURA` (`:274-277`). Barrar:
  - opção longa cujo nome (antes do `=`), com 4+ caracteres, seja prefixo de `--contents` (o `--con` foi aceito e o `--co` é ambíguo, por falha fechada);
  - prefixo de `--ignore-revs-file` com 13+ caracteres (`--ignore-revs` em diante; o nome exato `--ignore-rev` fica livre);
  - grupo curto com `S` (`^-[A-Za-z]*S`, que pega `-S`, `-Sx`, `-wS`).
- **OPC_B:** tirar o `blame` da `GIT_LEITURA`, o que barra todo `blame`. É mais simples. Antes de escolher, contar o uso real de `git blame` nas 1458 chamadas.
- **OPC_C:** registrar como backlog (B26) com plano próprio e commitar o P1 só com o `--add-file`. O risco fica aberto até lá.

### Teste que prova (OPC_A), com controle negativo

- **Barrados (R1, 4 perfis, Bash; e um no PowerShell):**
  - `git blame --contents .en? -- README.md`
  - `git blame --contents=x README.md`
  - `git blame --con x README.md`
  - `git blame --cont=x README.md`
  - `git blame -S x README.md`
  - `git blame -Sx README.md`
  - `git blame -wS x README.md`
  - `git blame --ignore-revs-file x README.md`
  - `git blame --ignore-revs x README.md`
- **Livres:**
  - `git blame README.md`
  - `git blame -L 1,5 README.md`
  - `git blame -w -M README.md`
  - `git blame --ignore-rev HEAD~1 README.md`
  - `git blame --color-lines README.md`
  - `git log -S foo`
  - `git log -Sfoo`
  - `git diff -S foo`
  - `git describe --contains HEAD`
- **Controle negativo:** os barrados passam LIVRES no guarda atual (inferido acima; a sonda do §4 confirma).
- **Mutantes:**
  - aplicar o `-S` a todo subcomando: cai pelo `log -S`;
  - prefixo `--cont` em vez de `--con`: cai pelo `--con`;
  - incluir o `--ignore-rev` exato: cai pelo livre;
  - regra fora do `blame`: cai pelos barrados.

## 4. Sondas para a sessão principal (L33)

Duas sondas minhas foram barradas pelo guarda. As duas falham fechado e são esperadas; não contornei:
- (a) `python -I -c` com `gs.decidir` sobre uma lista de textos: a palavra `git blame` do primeiro texto e o `--add-file` de outro caíram no mesmo trecho, R1;
- (b) laço `for s in …; do git $s -h; done`: "subcomando indeterminado ($s)", R1.

Pedido à sessão principal:
1. Rodar, um texto por chamada, `gs.decidir(p, "Bash", {"command": c}, str(gs.RAIZ))` nos 4 perfis para:
   - `git blame --contents .en? -- README.md`
   - `git blame -S .en? README.md`
   - `git blame --ignore-revs-file .en? README.md`
   - `git blame --con .en? README.md`

   Esperado: `(False, "")` nos 4 perfis (confirma a §2).
2. Se escolher a OPC_B, contar `git blame` nas transcrições, como na L43.

## 5. Residuais e decisões do responsável

- **PENDENTE APROVAÇÃO:** DEC3 (§3).
- r1 (já fora de escopo, plano §8): o R2 não vê o glob (`cat .en?`, `< .en?`). Toda leitura com o nome escondido por glob fora do git segue livre. O B24 e a DEC3 fecham só a via do git.
- r2: `git grep -f .en?` ecoaria uma linha do arquivo só se ela for regex inválida. Proponho aceitar como residual.
- r3: o `--worktree-attributes` pode ativar filtro (`filter=`) do `.gitattributes` não rastreado. O driver vem só da configuração, que o R1 não deixa injetar.

Arquivo temporário da medição: `<scratchpad>/sonda_c7.txt` (só nomes-sentinela).
