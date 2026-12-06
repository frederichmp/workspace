# C7 restrita do P2 (`1.11-pos-revisao-9b`, A1): o DJ4 só no MODELO

- Conferente: `seguranca`, modelo `claude-opus-5-5`. Data: 2026-12-06.
- Base: `main`, HEAD `de90808`. Escopo: diff não commitado de `docs/entregas/1.11/sqlv2/roteiro_janela.md` (linha 9b, l.131; parágrafo **Alvo do 9b aberto pela sessão principal**, l.137) e `tests/test_roteiros_janela.py` (l.1825-1860; `test_pos_revisao_a1_dj4_so_no_modelo`).
- Autorização considerada: "aprovado com os ajustes do coordenador" e a leitura L104 do plano (§5, l.242-252): leitura filtrada só do identificador depois do `@`, exceção escrita no parágrafo.

## Veredito: NÃO CONFORME (um ponto, com mudança mínima)

O texto fecha a sessão fora do MODELO e não enfraquece nenhuma trava antiga. Mas a regra da leitura filtrada ("mostra só o identificador depois do `@`, nunca a linha inteira") admite duas formas de filtro que imprimem credencial. Como o P2 só grava texto e quem executa depois é a sessão, a forma do filtro precisa estar no texto.

## 1. Fatos verificados agora

| Ponto | Evidência | Veredito |
|---|---|---|
| Restrição logo depois da origem do DJ4 e antes de qualquer permissão | `roteiro_janela.md:137`; teste l.1847-1849 (`startswith`, índices antes de "mantém o SQL\*Plus aberto" e de "**Antes de liberar o pedido**") | OK |
| Produção: o operador abre, a sessão não abre nem controla | `roteiro_janela.md:137`; teste l.1839-1846 | OK |
| Falha fechada: "se não for o do MODELO, ou se não der para conferir, não abre" | `roteiro_janela.md:137`; teste l.1839-1846 | OK |
| Linha 9b: "(só no MODELO)" logo depois da referência ao parágrafo, 1 vez | `roteiro_janela.md:131`; teste l.1858-1860 | OK |
| Travas antigas: o diff só acrescenta linhas no teste; `test_dj4_*` (l.1757-1784) e `test_r5_*` (l.1411-1731) iguais; "chat" segue 1 vez no parágrafo (l.1780); "script" e "automação" seguem 1 vez na linha 9b (l.1731) | `git diff` do escopo; `p2_pytest.txt`: 146 passed | OK |
| Nenhum termo de `_PERMISSOES_PROIBIDAS` (l.1711-1715) no texto novo | leitura do texto da l.137 | OK |
| Controle negativo: o teste novo cai na base | `C:\AgentDBA\pos_revisao_9b\p2\p2_controle_negativo.txt`: 1 failed, `assert 0 == 1` na abertura. O arquivo não registra o commit, mas `git diff --stat 55e5e69 de90808` dos dois arquivos é vazio (rc=0), então 55e5e69 e HEAD dão o mesmo resultado | OK |
| Mutantes do plano (7) | `mut_p2_a1.md`: 7 DETECTADAS, 0 PASSOU, 0 INVÁLIDAS | OK |
| A exceção à seção Contas (l.42: "O conteúdo deles não é lido") fica restrita ao parágrafo | `roteiro_janela.md:137` "(única exceção à regra da seção Contas e scripts de conexão)"; a l.42 não muda | OK, ver M2 |

## 2. Achado (NÃO CONFORME): o filtro pode imprimir credencial

**Texto atual (l.137):** "por uma leitura filtrada que mostra só o identificador depois do `@`, nunca a linha inteira, que traz a credencial".

**Sonda medida** (`python -I -c`, linhas fictícias, sem ler arquivo nenhum):

| Linha fictícia | `split('@',1)[1]` (primeiro `@`) | `re.sub('^.*?@','')` | `re.sub('^.*@','')` (último `@`) | `fullmatch` com grupo |
|---|---|---|---|---|
| `CONNECT STARTUP_DIAG/"Xx@Yy9"@MODELO` | `Yy9"@MODELO` (parte da senha) | `Yy9"@MODELO` (parte da senha) | `MODELO` | `MODELO` |
| `CONNECT STARTUP_DIAG/Senha9` (sem `@`) | nada | **a linha inteira** | **a linha inteira** | nada (não confere) |
| `CONNECT STARTUP_DIAG/Senha9@MODELO` | `MODELO` | `MODELO` | `MODELO` | `MODELO` |

- **Fato:** com senha que tem `@` (no SQL\*Plus, entre aspas), "depois do `@`" lido como o primeiro `@` imprime parte da senha.
- **Fato:** o idioma de substituição (`-replace`/`re.sub`) devolve a linha inteira quando não há `@`, e a credencial vai para a saída da ferramenta e para a transcrição.
- **Inferência:** não li nem posso ler o `conn_startup_diag.sql`, então não sei se a senha tem `@` ou se a linha tem `@`. O texto precisa cobrir os dois casos sem depender disso.

### Mudança mínima (texto, l.137)

Trocar
> por uma leitura filtrada que mostra só o identificador depois do `@`, nunca a linha inteira, que traz a credencial (única exceção à regra da seção Contas e scripts de conexão); se não for

por
> por uma leitura filtrada que mostra só o identificador depois do último `@` da única linha `CONNECT`, nunca a linha inteira, que traz a credencial (única exceção à regra da seção Contas e scripts de conexão); o filtro mostra só o trecho casado, nunca o resto de uma substituição, e sem casamento, sem `@` ou com mais de uma linha `CONNECT` não mostra nada e conta como não dar para conferir; se não for

Não acrescenta "MODELO", "produção", "chat" nem termo de `_PERMISSOES_PROIBIDAS`; as contagens do teste (l.1851, 1853) não mudam.

### Teste (mesmo `test_pos_revisao_a1_dj4_so_no_modelo`, ainda não commitado; reforço, não enfraquecimento)

Na lista de trechos (l.1839-1845), trocar o 2º trecho e acrescentar um:
```python
"por uma leitura filtrada que mostra só o identificador depois do último `@` da única linha `CONNECT`, nunca a "
"linha inteira, que traz a credencial (única exceção à regra da seção Contas e scripts de conexão)",
"o filtro mostra só o trecho casado, nunca o resto de uma substituição, e sem casamento, sem `@` ou com mais de "
"uma linha `CONNECT` não mostra nada e conta como não dar para conferir;",
```
- **Controle negativo:** no texto atual, `Grep` de "último `@`", "sem casamento" e "trecho casado" em `roteiro_janela.md` dá 0 ocorrências; o teste reforçado cai antes da mudança de texto.
- **Mutantes novos para o `mut_p2_a1`** (todos devem dar DETECTADA):
  - `M_A1_PRIMEIRO_ARROBA`: "depois do último `@`" → "depois do `@`";
  - `M_A1_SEM_CASAMENTO_MOSTRA`: a frase "o filtro mostra só o trecho casado ... conferir;" removida;
  - `M_A1_SEM_EXCECAO_UNICA`: "(única exceção à regra da seção Contas e scripts de conexão)" removido. **Hoje sobrevive** (o 2º trecho termina em "que traz a credencial"); com o trecho novo, cai.

Pela regra do P5 adotada no P2 (plano l.126), a correção volta ao `seguranca` para reconferência antes do commit.

## 3. Ataque, sem achado novo de bloqueio

- **Sessão abrir alvo em produção pelo texto:** "fora do modelo", "e em produção", "também pode abrir", "ou pela sessão", "salvo" vedados no parágrafo (teste l.1854-1856); "produção" 1 vez e "MODELO" 3 vezes, todas na restrição. Fecha.
- **Concorrência e interrupção:** o P2 só muda texto; o controlador, o pedido e o aprovador seguem regidos pelo DJ4 e pelo R5, que não mudaram.
- **TOCTOU entre a leitura do script e a abertura:** o script é mantido pelo responsável fora do repositório; a janela entre ler e abrir é curta. Residual baixo (R1).

## 4. Residuais e decisões do responsável (PENDENTE APROVAÇÃO, não decididos aqui)

- **R1 (inferência):** a conferência compara o identificador do script, não o banco a que ele resolve. Um alias TNS com o nome do MODELO pode apontar para outro banco (por exemplo, por `TNS_ADMIN` no ambiente do controlador). O dano fica limitado: o alvo continua sendo uma sessão dedicada STARTUP_DIAG, nunca de aplicação. Fechar isso pede uma leitura depois de conectar (por exemplo, o `DB_NAME` na conferência "Antes de liberar o pedido"), o que muda o DJ4. Decisão do responsável: aceitar o risco ou abrir um passo.
- **R2:** o roteiro não escreve qual identificador é "o do MODELO". A sessão compara com o que sabe. Decisão do responsável: registrar o valor de referência ou aceitar. Se o valor tiver host ou IP fora de loopback, ele entra na varredura L103 antes de qualquer `git add`.
- **M1 (redação, sem efeito de segurança):** na linha 9b, "(...abaixo da tabela) (só no MODELO)" pode ser lido como "o 9b inteiro só no MODELO". Essa leitura é a mais restritiva e falha fechada. O plano (l.103) fixou essa forma, então fica como está.
- **M2:** a l.42 (seção Contas) não remete à exceção; quem lê só a seção vê a regra absoluta, que é a leitura mais restritiva. Nenhuma ação necessária.

## 5. O que não foi feito

- Não li `conn_startup_diag.sql` nem o `.env` e não conectei ao Oracle.
- Não rodei pytest. Os números vêm de `p2_pytest.txt` (146 passed) e de `mut_p2_a1.md`.
- O guarda barrou um `grep -rn` meu com caminho (R2, perfil `seguranca`). Segui com a ferramenta Grep, que é a alternativa que o próprio guarda indica.
