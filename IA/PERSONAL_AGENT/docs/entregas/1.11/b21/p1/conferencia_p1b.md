# Conferência C7 estreita (L40) do P1 do plano 1.11-b21: delta da DEC4 (C051), GIT_REDIRECT_*

- Modelo: claude-opus-5-5 (agente seguranca). Base: main, HEAD 5c77231, working tree com `tools/guarda_agentes.py` modificado e `tests/test_guarda_git_ambiente.py` novo.
- Escopo: só o delta do A1 de `p1/conferencia_p1.md`. O resto do P1 já foi julgado CONFORME na 1ª C7 e não foi reaberto. O modelo de ameaça é o mesmo: fecha-se o acidente e a forma natural; nome montado, glob e .NET continuam residuais da classe L126.
- Não sondei com texto que cite os nomes barrados (L33). Usei leitura do diff e das evidências já gravadas.

**Veredito: CONFORME.** O delta fecha GIT_REDIRECT_STDOUT/STDERR/STDIN, nas duas grafias (maiúsculas e minúsculas), nas formas Bash e PowerShell, nos 4 perfis. Não há BLOQ->LIB.

## Fatos verificados agora

| Ponto | Onde | Resultado |
|---|---|---|
| Regex | `tools/guarda_agentes.py:75-76` | `\|REDIRECT_\w+` dentro de `GIT_(?:...)`, seguido de `\b`, com `re.IGNORECASE` (linha 78 do diff) |
| Comentário | `tools/guarda_agentes.py:70` | cita `GIT_REDIRECT_*` como "gravar arquivo", só no Windows, DEC4 do C051 |
| Chamada | `tools/guarda_agentes.py:1893-1898` | `search(limpo)` roda antes de `git_nao_liberado` (1899). Retorna bloqueio R1 e nunca libera |
| Teste | `tests/test_guarda_git_ambiente.py:25` | os 3 nomes em `NOMES_GIT`: 4 formas Bash, minúscula e `echo $NOME` (33-35), 4 formas PS (36) e `test_listas_da_regra` (120-121) |
| Docstring | `tests/test_guarda_git_ambiente.py:5` | DEC4 (C051) citada |
| Mutante | `p1/mutantes_p1c.json:68-70`, `p1/mut_p1c.md:23` | `M_SEM_GIT_REDIRECT` remove só `\|REDIRECT_\w+` e gera 121 falhas. A conta fecha: 3 nomes x 10 formas x 4 perfis = 120, mais 1 de `test_listas_da_regra` |
| Mutação total | `p1/mut_p1c.md:40-41` | 29/29 DETECTADAS, m0 com 1110 passed, coleta igual no projeto e na cópia (1110, 0) |
| Controle negativo | `p1/controle_negativo_5c77231_c.txt` | com o guarda de 5c77231: 1041 failed e 69 passed. Bash 588 e PS 400 incluem as formas REDIRECT, porque o nome não aparece em nenhuma regra velha |
| L43 | `p1/l43_velho_novo_c.txt:2,4` | transcrições: 1430 decisões, BLOQ->LIB 0, LIB->BLOQ 0. Testes: 8504 decisões, BLOQ->LIB 0, LIB->BLOQ 223. Na amostra listada aparecem os 3 GIT_REDIRECT_* e os demais nomes do P1 |

## Ataque

- **Forma do nome.** Com `\bGIT_` antes, o `:` de `$env:`, o `{` de `${env:...}`, a aspa de `SetEnvironmentVariable("...")` e o início de linha contam como fronteira, então todos casam (inferência por leitura da regex). `MY_GIT_REDIRECT_X` não casa: é outra variável, e o git não a lê.
- **Abrangência.** `REDIRECT_\w+` vai além dos 3 nomes que o git do Windows lê (`compat/mingw.c`; inferência pela documentação, não medi). O excesso só pode virar LIB->BLOQ, nunca BLOQ->LIB.
- **Ordem.** A regra fica depois de `RE_CONFIG_POR_AMBIENTE` e antes de `git_nao_liberado`, e as três bloqueiam com R1. Nenhum comando que antes era barrado passa a ser liberado, o que a L43 confirma (BLOQ->LIB 0).
- **Residuais, iguais aos da 1ª C7:**
  - nome montado (`'GIT_RE'+'DIRECT_STDOUT'`), .NET indireto e glob;
  - variável já presente no ambiente herdado (perfil do Windows, `python.envFile`), que o guarda não vê no texto do comando.

  Os dois ficam na classe L126 e não são defeito deste delta.

## Observações (não bloqueiam)

- **O1.** O comentário em `tools/guarda_agentes.py:70-71` remete a medição a `medicao_efeito.md`, mas a medição de GIT_REDIRECT_* está no D050 OBS7, que esse arquivo não contém. Sugestão: citar o D050 OBS7 no comentário e na docstring do teste (linha 5), que hoje diz só "(medido)".
- **O2.** As linhas `tools/guarda_agentes.py:70` e `tests/test_guarda_git_ambiente.py:5` passaram de cerca de 120 colunas depois da inserção. Não conferi se o projeto tem limite de linha: o comando que checaria a configuração de lint foi barrado pelo guarda (R2, `grep -rn` sobre arquivos de configuração). Tratei o bloqueio como PARE e não o contornei. Se houver teste de estilo, a suíte da sessão principal acusa.

## Mudança mínima

Nenhuma é obrigatória. A O1 é opcional e só de texto.

## Decisões do responsável

Nenhuma nova. A DEC4 já foi aprovada (OPC_A).
