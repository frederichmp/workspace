# Conferência do passo 7 (R4): `ensaio_releitura.ps1` e `tests/test_ensaio_releitura.py`

- Quem confere: agente `seguranca`, modelo claude-opus-5-5. Só leitura; nada rodado contra o banco; controle não rodado (pedido).
- Base: HEAD 25d04bb + dois arquivos novos, não commitados, da sessão principal (origem dada no pedido, não confirmada por mim, L2).
- Plano: `docs/plans/1.11-ensaio-geral-ajustes.md:231-249` (passo 7) e `:29-33` (§3 item 1).

## Veredito: NÃO CONFORME (menor), sem caminho novo de chamada ao pacote

O bloco reproduz o trecho do B e prova o -20004 para o texto atual. O script só monta o arquivo. Há duas falhas abertas no script e quatro cegueiras no teste. Todas se corrigem sem mudar o B.

## 1. O bloco prova o -20004 do B atual? Sim (verificado no texto)

Trechos que o script copia (`ensaio_releitura.ps1:47-68`), conferidos agora contra o `B_chama.sql`:

| Trecho | Linhas do B | Observação |
|---|---|---|
| cabeçalho | 10-17 | da `WHENEVER OSERROR` até a 1ª `SET VERIFY OFF`; a 2ª é a 122 |
| sentinela | 27 | `DEFINE ref = NAO_DEFINIDO` |
| geração | 76-80 | `VARIABLE` até a `/` |
| releitura | 94-100 | `@ref.sql` até a `/` do -20004 |

- Os marcadores têm 1 ocorrência cada e a `SET VERIFY OFF` tem 2. O B é ASCII e o `A_gera_defs.sql` não define `ref` (Grep sem resultado). Então a sentinela do bloco equivale ao estado do B antes do `@ref.sql`.
- Linhas do B que ficam de fora: 28-73 (`@defs.sql`, a conta-alvo, a prova da versão, o ACCEPT) e 81-91 (os `SET` de formatação e o `SPOOL`). Nenhuma delas entra na comparação `'&ref'` × `:v_ref`. A comparação depende só de `SET DEFINE ON`, `SET ESCAPE OFF`, da sentinela e do `WHENEVER SQLERROR EXIT` (linhas 11-13 e 27), e essas estão no bloco. Isso é inferência de semântica do SQL*Plus, sem rodar.
- O bloco não contém `KILL_SESSION`, `SPOOL` nem `ACCEPT` (asserção em `test_ensaio_releitura.py:94`). Com um `ref.sql` antigo, a linha 97 do B levanta o -20004 e o `WHENEVER SQLERROR` encerra o SQL*Plus. Sem `ref.sql`, o encerramento vem do `OSERROR`.
- O bloco acompanha o B: um mutante da comparação no B aparece no bloco (`test:98-108`).

### Ponto para o responsável: PENDENTE APROVAÇÃO (privilégio)

O bloco conecta como STARTUP_KILL (`ps1:63`, `@C:\app\oracle\conn_startup_kill.sql`). Depois executa o `ref.sql` da pasta, que o operador coloca ali, porque no bloco não há `SPOOL` antes do `@ref.sql`.

O texto do bloco não chama o pacote. Um `ref.sql` com conteúdo que não seja um único `DEFINE ref = <hex>` rodaria com a conta KILL. O operador já tem a credencial KILL, então isso não amplia o privilégio dele. É o mesmo arranjo do r5b. Opções, todas do responsável:

- (a) aceitar como residual, como no r5b;
- (b) conectar com a conta DIAG. A prova do -20004 não depende da conta. Antes, é preciso a leitura no banco de que a DIAG não tem EXECUTE no `PKG_OPS_KILL` (L7; não verificado). Essa opção muda `ps1:63` e `test:22/146`;
- (c) o roteiro manda mostrar o `ref.sql` (`type ref.sql`) e conferir que ele tem só uma linha `DEFINE ref = ...` antes do `@bloco_releitura.sql`.

## 2. O script só monta o arquivo? Sim, com duas falhas abertas

- Fato: o código não tem `sqlplus`, `Start-Process` nem `Get-Content`. A única linha com `conn_` é a `:63`, que é texto do bloco. Há uma leitura (`ps1:26`, `ReadAllLines($BChama)`) e uma gravação (`ps1:71`).
- **F1, falha aberta.** O script não define `$ErrorActionPreference = 'Stop'`.
  - Se o `WriteAllLines` (`ps1:71`) lançar exceção, ela encerra só o comando. O script segue para `ps1:72-73` e imprime "OK bloco_releitura.sql montado", com rc 0 e sem arquivo (inferência do comportamento do PowerShell; não rodado).
  - Exemplos: pasta só leitura, bloqueio do OneDrive, caminho qualificado pelo provedor.
  - Não há chamada ao pacote (sem arquivo, o `@` dá SP2-0310). Só o relato fica falso.
- **F2, residual baixo.** `ReadAllLines` e `WriteAllLines` (.NET) resolvem caminho relativo pelo `[Environment]::CurrentDirectory`. O `Test-Path` (`ps1:21-24`) resolve pela localização do PowerShell. No uso documentado (`-File`, processo novo) as duas coincidem. Chamado de dentro de uma sessão depois de um `cd`, o script pode ler outro B ou gravar fora da pasta conferida, e a recusa de sobrescrever (`ps1:23`) não vale para esse outro destino.
  - Correção opcional: `$Pasta = (Resolve-Path -LiteralPath $Pasta).ProviderPath` e o mesmo para `$BChama`, antes do `ps1:22`.
- **Residual aceito.** Há uma corrida entre o `Test-Path $destino` (`ps1:23`) e o `WriteAllLines` (`ps1:71`): a pasta é nova e de um operador só.

## 3. Cegueiras do teste (mutantes que sobrevivem hoje; inferência, não rodado)

Nenhum caso de `test:111-127` passa pelas checagens de ordem `ps1:54`, `ps1:59` e `ps1:61`. Todos param antes, em `Unico` ou `UnicoContendo`. Também não há caso de marcador "contendo" repetido.

A mais grave: sem a `ps1:61`, um B sem a 1ª `SET VERIFY OFF` faria `$cab1` cair na linha 122. O cabeçalho copiado iria de 10 a 122, **com a chamada `KILL_SESSION`**, e o script sairia com rc 0. Só a `ps1:61` impede isso.

## 4. Mutantes (alvo `docs/entregas/1.11/sqlv2/kill_fechamento/ensaio_releitura.ps1`)

Cada `de` tem 1 ocorrência no script, conferida com Grep agora, e está em linha de código, não em comentário (L81). A coluna "hoje" é inferência.

```json
[
 {"nome":"M_P7_SEM_ORDEM_GERAL","de":"if (-not ($cab1 -lt $sent -and $sent -lt $ger0 -and $ger1 -lt $rel0)) { Parar 'trechos fora da ordem do B' }","para":""},
 {"nome":"M_P7_SEM_ORDEM_RELEITURA","de":"if ($relX -le $rel0) { Parar 'releitura fora de ordem' }","para":""},
 {"nome":"M_P7_SEM_ORDEM_GERACAO","de":"if ($gerX -le $ger0) { Parar 'geracao da ref fora de ordem' }","para":""},
 {"nome":"M_P7_CONTENDO_SEM_UNICIDADE","de":"if ($linhas[$i].Contains($texto)) { $i } })","para":"if ($linhas[$i].Contains($texto)) { $i } }) | Select-Object -First 1"},
 {"nome":"M_P7_UNICO_SEM_UNICIDADE","de":"if ($linhas[$i].Trim() -eq $texto) { $i } })","para":"if ($linhas[$i].Trim() -eq $texto) { $i } }) | Select-Object -First 1"},
 {"nome":"M_P7_SEGUNDA_SET_VERIFY","de":"$cab1 = Proxima 'SET VERIFY OFF' $cab0","para":"$cab1 = Proxima 'SET VERIFY OFF' ($cab0 + 8)"},
 {"nome":"M_P7_SEM_SENTINELA","de":"$bloco += $linhas[$sent]","para":""},
 {"nome":"M_P7_TRECHO_A_MAIS","de":"$bloco += $linhas[$rel0..$rel1]","para":"$bloco += $linhas[$rel0..($rel1 + 22)]"},
 {"nome":"M_P7_SOBRESCREVE","de":"if (Test-Path -LiteralPath $destino) { Parar 'bloco_releitura.sql ja existe na pasta' }","para":""},
 {"nome":"M_P7_SEM_SELECT_USER","de":"$bloco += 'SELECT USER AS conta FROM dual;'","para":""},
 {"nome":"M_P7_LEITURA_NET_A_MAIS","de":"[System.IO.File]::WriteAllLines($destino, [string[]]$bloco)","para":"$null = [System.IO.File]::ReadAllText($BChama); [System.IO.File]::WriteAllLines($destino, [string[]]$bloco)"}
]
```

| Mutante | Hoje | Quem mata |
|---|---|---|
| SEM_ORDEM_GERAL | sobrevive | T1 |
| SEM_ORDEM_RELEITURA | sobrevive | T2 |
| SEM_ORDEM_GERACAO | sobrevive | T3 |
| CONTENDO_SEM_UNICIDADE | sobrevive | T4 |
| UNICO_SEM_UNICIDADE | morre | `sentinela_repetida`, `releitura_repetida` |
| SEGUNDA_SET_VERIFY | morre | identidade: a `:61` para e o rc vira 1 |
| SEM_SENTINELA | morre | identidade e `test:95` |
| TRECHO_A_MAIS | morre | identidade e `test:94`; o trecho vai até a 122 e inclui o `KILL_SESSION` |
| SOBRESCREVE | morre | `test:130-136` |
| SEM_SELECT_USER | morre | identidade |
| LEITURA_NET_A_MAIS | sobrevive | T5 |

- O LEITURA_NET_A_MAIS lê o próprio B para não tocar no script de conexão durante o controle. Ele representa qualquer leitor .NET fora da lista de `test:147`.
- Depois da correção F1, há um mutante a mais: `{"nome":"M_P7_SEM_STOP","de":"$ErrorActionPreference = 'Stop'","para":""}`. Quem o mata é o T6.

## 5. Mudança mínima proposta

Script (só Opus, §2):

1. Acrescentar `$ErrorActionPreference = 'Stop'` logo depois do `param(...)` (F1).
2. Opcional: resolver `$Pasta` e `$BChama` (F2).

Teste (`tests/test_ensaio_releitura.py`), casos novos no `parametrize` de `test:111-117`. O `de` vale sobre o B normalizado para `\n`, com 1 ocorrência cada, conferido com Grep:

- **T1** `sem_primeira_set_verify`: `("SET SERVEROUTPUT ON\nSET VERIFY OFF\n", "SET SERVEROUTPUT ON\n")`.
- **T2** `releitura_fora_de_ordem`: de `"@ref.sql\nBEGIN\n  IF NVL('&ref', '-') <> :v_ref THEN\n    RAISE_APPLICATION_ERROR(-20004,"` para `"BEGIN RAISE_APPLICATION_ERROR(-20004, 'x'); END;\n/\n@ref.sql\nBEGIN\n  IF NVL('&ref', '-') <> :v_ref THEN\n    RAISE_APPLICATION_ERROR(-20099,"`.
- **T3** `geracao_fora_de_ordem`: de `"VARIABLE v_ref VARCHAR2(32)\nBEGIN\n  :v_ref := LOWER(RAWTOHEX(SYS_GUID()));"` para `"BEGIN :v_ref := LOWER(RAWTOHEX(SYS_GUID())); END;\n/\nVARIABLE v_ref VARCHAR2(32)\nBEGIN\n  :v_ref := LOWER(RAWTOHEX(SYS_GUID(1)));"`.
- **T4** `20004_em_duas_linhas`: `("RAISE_APPLICATION_ERROR(-20004", "RAISE_APPLICATION_ERROR(-20004, 'x');\n    RAISE_APPLICATION_ERROR(-20004")`.
- **T5**, em `test_script_so_monta_o_arquivo`: com `import re`,
  ```python
  io = re.findall(r"\[(?:System\.)?IO\.\w+\]::\w+\([^)]*", "\n".join(codigo))
  assert io == ["[System.IO.File]::ReadAllLines($BChama", "[System.IO.File]::WriteAllLines($destino, [string[]]$bloco"], io
  ```
- **T6**: falha na gravação não relata OK.
  ```python
  def test_falha_na_gravacao_nao_relata_ok(motor, tmp_path):
      res = _rodar(motor, "Microsoft.PowerShell.Core\\FileSystem::" + str(tmp_path))
      gravado = (tmp_path / "bloco_releitura.sql").exists()
      assert (res.returncode == 0) == gravado and ("OK bloco" in (res.stdout or "")) == gravado, res
  ```
  - O `Test-Path` e o `Join-Path` aceitam o caminho qualificado pelo provedor, e o .NET o recusa. No código atual, o esperado é rc 0, "OK" e nenhum arquivo, ou seja, falha (inferência).
  - A asserção também passa se a correção F2 fizer a gravação dar certo.
  - Se o T6 passar no código atual, o caminho não provocou a falha na gravação. Nesse caso o teste não vale e é preciso outro gatilho.

Controle negativo esperado: T1 a T4 passam no código atual e falham com os mutantes 1 a 4. O T5 falha com o LEITURA_NET_A_MAIS. O T6 falha no código atual e passa com a F1.

## 6. Observação sobre o `controle_negativo.txt` existente

- O controle rodou sem o script. As falhas vieram de `TypeError` (`res.stdout` é `None`) e de um `FileNotFoundError`, não das asserções. Isso prova que o teste depende do script, mas não que cada asserção funciona; essa prova fica com os mutantes acima.
- Inferência: `stdout=None` com `capture_output` indica erro de decodificação na thread leitora. O PowerShell escreve a mensagem em português na página OEM, e o Python 3.15 lê em UTF-8.
- Sugestão: `encoding="utf-8", errors="replace"` em `test:40`, para o diagnóstico não se perder.

## 7. Registro de guarda

Uma sonda `python -I -c` que só lia o script e o B para contar ocorrências foi bloqueada pelo guarda (R4, "não analisável"). Não contornei a sonda. As contagens acima foram feitas com a ferramenta Grep, que é só leitura.
