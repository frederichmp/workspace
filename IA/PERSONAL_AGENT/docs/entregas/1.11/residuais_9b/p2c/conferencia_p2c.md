# Conferência C7 restrita, passo 2c (emenda E2): D-01 a D-05 da revisão delta do Gemini

- Tarefa: `1.11-residuais-9b`, passo 2c. Base: `main`, HEAD `1200ec7`, diff no working tree de `docs/entregas/1.11/sqlv2/roteiro_janela.md` e `tests/test_roteiros_janela.py`.
- Modelo: claude-opus-5-5 (subagente de segurança, só leitura).
- Veredito: **NÃO CONFORME**, por um ponto só, o D-01. A guarda do (2b) trata as conferências como um bloco único e não diz o que fazer quando só parte delas rodou. D-02 a D-05 estão CONFORMES, com ressalvas menores.

## Fatos verificados agora

- Linhas do roteiro (L9): bloco "Achar a `ref`" em 103-110; linha 9b dos passos em 131; parágrafo do `jrb_` em 153; aborto do 9b em 172; D1 do 9b em 173.
- `pytest` de `tests/test_roteiros_janela.py` no working tree, sem `ORACLE_SANDBOX` e com `--basetemp` no scratchpad: **138 passed**, 138 coletados.
- `p2c/controle_negativo.txt`: 7 failed, 9 passed e 130 deselected (146 no total). O comando não está no arquivo e não bate com os 138 coletados aqui. Os 7 FAILED são os testes tocados pelo diff. **Não verificado:** a seleção que deu 146.
- `p2c/mut_p2d_roteiro.md` ainda não existe. O `mut_p2d_roteiro.json` tem 64 mutantes, 18 deles `M_D*`.
- O gerador imprime `fase=...` (`conferencia_r_s3/gera_defs_r_s3.ps1:62`) e avisa quando falta o RESULTADO (`:63-65`). Ele já define `Stop` (`:14`) e aceita `-Log` (`:11`, `:15-18`). Com isso, o D-02 se apoia em comportamento que existe.
- A 1ª consulta da `conferencia_janela.sql` mostra o `status` do pacote (`conferencia_janela.sql:35-36`). O D-03 (iii) se apoia em fato verificado.
- O banner de sucesso, o de resultado desconhecido e o de NÃO executada trazem a "Notificação SMTP" (`app.py:599`, `:606`, `:612`).

### Sonda do comando "Achar a ref"

A sonda extraiu o bloco do roteiro e o rodou com `-NoProfile -File` no pwsh 7 e no Windows PowerShell 5.1, com o log no scratchpad. Os scripts estão em `scratchpad/probe/sonda.py` e `sonda_semstop.py`.

| Caso | Bloco atual (com `Stop`), 7 e 5.1 | Mesmo bloco sem a 1ª linha (como no HEAD), 7 e 5.1 |
|---|---|---|
| log ausente | rc=1, nada no stdout | rc=0, nada no stdout |
| INTENCAO antiga com hora ilegível, depois a do 9b | rc=1, nada no stdout | rc=0, mostra a do 9b com erro vermelho |
| **INTENCAO do 9b sem timestamp, depois de uma antiga** | rc=1, nada no stdout | **rc=0, mostra a INTENCAO ANTIGA** (falha aberta) |
| última linha truncada | rc=0, aviso "Linha 2 ... ignorada" e a INTENCAO anterior | igual |
| linhas em branco ou só com espaços | sem aviso, a INTENCAO válida | igual |
| truncada, com `$WarningPreference = 'SilentlyContinue'` | **sem aviso**, mostra a INTENCAO anterior | igual |

Conclusão: com o `Stop` no próprio bloco, o comando falha fechado nos dois motores (fato, saída acima). Sem ele, a 3ª linha da tabela escolhe uma intervenção antiga.

## Veredito por ponto

### D-01, guarda do (2b) (linha 172): NÃO CONFORME

O texto atual diz: "**se essas conferências já rodaram e foram salvas pela linha 9b dos passos, não refazer**: nenhum `SPOOL` novo sobre os `j9b_` nem repetições a mais, e segue-se direto ao (3)".

- O caso de borda do D-01 fica fechado. Quando (2), (3) e (4) rodaram e foram salvos, o MARCADA não é sobrescrito por um ENCERRADA posterior. O mutante `M_D1_REPETE_2B_SOBRESCREVENDO_J9B` cobre esse caso.
- **Execução parcial, cenário 1 (inferência sobre o texto, realista).** No 9b, o (3) da linha 131 dá `SEM REGISTRO`, `ERRO_ORACLE` ou aborta o SQL\*Plus pelo `WHENEVER`. O operador cai no gatilho "as conferências ... não fecham como ENCERRADA" (172) antes de rodar o (4). No (2b), "essas conferências já rodaram" admite duas leituras:
  - leitura frouxa: rodaram, então segue ao (3) sem nunca rodar a `conferencia_janela.sql` com o alvo aberto. Isso pula uma conferência que não rodou, justamente o que o critério de aceite proíbe;
  - leitura estrita: nem todas rodaram, então refaz tudo, e o novo `SPOOL j9b_conferencia_r_s3.txt` sobrescreve a evidência do (3) já salva. É o defeito que o D-01 queria fechar.
- **Execução parcial, cenário 2.** O MARCADA saiu na 1ª conferência, a Web cai durante a 1ª repetição e o gatilho "cai ... depois do ✅" dispara. "Nem repetições a mais" não diz se o teto é o já feito ou 3 no total. Na leitura "já feito", a sessão fica MARCADA sem chegar à 3ª repetição, e a classificação do D1 (173) não tem esse caso ("MARCADA depois da 3ª repetição").
- O teste (`tests/test_roteiros_janela.py`, bloco do D-01, por volta de :1341) confere só a frase e a ordem antes do (3). Os dois cenários passam no teste atual.

**Mudança mínima (texto do roteiro, linha 172, no lugar da frase):**
> "**cada conferência (2), (3) ou (4) que já rodou e foi salva pela linha 9b dos passos não se refaz** (nenhum `SPOOL` novo sobre um `j9b_` já gravado); **a que ainda não rodou roda agora**, com o alvo aberto, e as repetições com `MARCADA, AINDA PRESENTE` continuam até **3 no total**, contando as já feitas; só então o (3)"

**Teste que prova:** em `test_c7_c1_ordem_do_aborto_do_9b_painel_web_e_so_depois_o_exit`, trocar a âncora do D-01 por estes três trechos, na ordem e antes do "(3) só então o `exit`":
- "cada conferência (2), (3) ou (4) que já rodou e foi salva";
- "a que ainda não rodou roda agora";
- "até **3 no total**, contando as já feitas".

Acrescentar também `assert "essas conferências já rodaram" not in acao`.
- Controle negativo: o roteiro atual falha nas três âncoras.
- Mutantes: `M_D1_TUDO_OU_NADA`, que volta ao texto atual, e `M_D1_PULA_A_QUE_NAO_RODOU`, que remove "a que ainda não rodou roda agora". Os dois têm de morrer.

### D-02, "Achar a ref", RESULTADO e `-Log` (103-110 e 131): CONFORME, com uma ressalva menor

- O `Stop` está no próprio bloco (`roteiro_janela.md:104`), e o teste roda o bloco sem injeção (diff em `:1559`). A sonda acima mostra a falha fechada no 7 e no 5.1.
- O aviso com o número da linha aparece nos dois motores, e o teste exige "Linha 5" (diff em `:1570`).
- O texto de 110 manda acionar o responsável quando há linha ignorada.
- O (2) de 131 confere o RESULTADO pelo `fase=` do gerador, que existe (`gera_defs_r_s3.ps1:62`).
- O `-Log` de 110 bate com o parâmetro do gerador.
- **Lacuna de teste (menor):** nenhum teste exercita a parada por erro. O `M_D2_SEM_STOP_NO_BLOCO` morre só pelo `startswith`. Um mutante que deixa o `Stop` e envolve o `Parse` em `try {} catch {}` sobrevive.
  - Teste proposto, parametrizado nos dois motores e com log no `tmp_path`: (a) log com INTENCAO antiga válida, depois a INTENCAO nova sem `"timestamp"`; assert `returncode != 0` e o `ref` antigo fora do stdout. (b) log ausente; assert `returncode != 0` e stdout vazio.
  - Controle negativo: o bloco sem a 1ª linha dá rc=0 e mostra a antiga (sonda acima).
  - Mutante: `M_D2_PARSE_ENGOLIDO`.
- **Residual (menor):** com `$WarningPreference = 'SilentlyContinue'` no perfil do operador, o aviso some (sonda, linha 6). A segunda barreira continua: trio e hora contra o `defs.sql` e o clique. Correção barata: `Write-Warning -WarningAction Continue "Linha $n ..."`. Teste: rodar com `$WarningPreference = 'SilentlyContinue'` prefixado e exigir o aviso; o bloco atual falha.
- **Observação:** colado no console interativo, o bloco deixa `$ErrorActionPreference = 'Stop'` na sessão. Isso não afeta os comandos seguintes do roteiro: o gerador já define `Stop`, e o `Get-NetTCPConnection` tem `-ErrorAction` explícito. Sem ação.

### D-03, D1 da linha 173: CONFORME (não rebaixa caso com chamada ao pacote)

- "aborto antes do ✅ **sem chamada ao pacote**": os exemplos (alvo divergente no cartão, falta do "HABILITADO", pré-requisito SMTP) ficam presos aos dois qualificadores. Depois do ✅, nenhum deles vale.
  - A Web sem gate dá `KILL_DESABILITADO`, que já era Infra, sem chamada.
  - "Trava (spinner) ... depois do ✅" entrou no contrato.
  - "Na dúvida: conta como contrato" continua.
- `status` INVALID da 1ª consulta foi para "Pacote INVALID", e a regra de não recompilar continua.
- SMTP: a retomada sem o gate vale também aqui.
- **Recomendação menor (não bloqueia):** o texto não diz que prova "sem chamada ao pacote" quando há dúvida sobre o clique. Acrescentar: "com dúvida sobre o ✅, só com o (2b) sem INTENCAO do 9b no log e sem tentativa nova na `conferencia_janela.sql`".
- **Observação, sem reabrir:** a frase do SMTP ("falha no envio com o kill ENCERRADA conta como Infra") é anterior a este passo. "ENCERRADA" pode ser lida como o banner (`app.py:606`) e não como as conferências (3) e (4). A linha 172 já exige ENCERRADA nas conferências como gatilho, e a regra da dúvida cobre o conflito. Se o responsável quiser fechar: "com a conclusão ENCERRADA nas conferências (3) e (4)".

### D-04: CONFORME, com uma observação

- A explicação dos 12 min está na linha 131.
- `SPOOL j9b_conferencia_r_s3.txt` aparece no (3), com `_r2` a `_r4`, e na coluna Saída.
- O `jrb_` está na linha 153.
- O rollback "sem sobrescrever ... os `j9b_`" (173) cobre o arquivo novo.
- **Menor:** a lista depois dos dois-pontos do (2b) (172) cita "os passos 1 e 2 dessa seção" (R-S3, `:90-91`, sem `SPOOL`) e só a `j9b_conferencia_janela.txt`. Pelo (2b), a R-S3 do aborto pode não ser salva. Acrescentar "a R-S3 salva em `j9b_conferencia_r_s3.txt`" a essa lista. Isso cabe na mesma edição do D-01.
- **Observação:** "Orçamento: cerca de 12 min" convive com até 12+5+3+4 min. A frase nova explica a diferença. Sem ação.

### D-05: CONFORME no texto, prova em PowerShell pendente

- `$erros.CategoryInfo.Category` é enumeração de membro sobre o `ArrayList` do `-ErrorVariable`, que existe no 5.1 e no 7. A lista vazia dá `$null` (inferência pela linguagem).
- **A sonda real foi barrada pelo guarda** (R4: "comando que grava de forma não analisável"). Não contornei. Pedido à sessão principal (L33), no pwsh 7 e no `powershell` 5.1, com uma porta livre (por exemplo 59999):

```powershell
$r = Get-NetTCPConnection -State Listen -LocalPort 59999 -ErrorAction SilentlyContinue -ErrorVariable erros
"saida=" + @($r).Count + " cat=" + ($erros.CategoryInfo.Category -join ",") + " n=" + $erros.Count
```

  - Esperado nos dois: `saida=0 cat=ObjectNotFound n=1`.
  - Se a categoria vier diferente (por exemplo `NotSpecified` com `CimJobException`), o texto de 172 manda parar numa situação normal. Nesse caso, o achado volta para mim.

## Residuais e decisões do responsável

- Nenhuma mudança em `db/`, `registry/`, privilégios ou lista de protegidos. Nada a aprovar além do aceite do roteiro.
- Residual aceitável, a registrar: o aviso de linha ignorada some com `$WarningPreference` silencioso no perfil, se o `-WarningAction Continue` não for adotado.
- Pendente: `mut_p2d_roteiro.md`, a execução dos 64 mutantes, e os mutantes novos propostos aqui (`M_D1_TUDO_OU_NADA`, `M_D1_PULA_A_QUE_NAO_RODOU`, `M_D2_PARSE_ENGOLIDO`).
