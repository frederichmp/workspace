# P4 do plano 1.11-b7: roteiro e OPERACAO da entrada da Web

Feito pela sessão principal (claude-opus-5-5) em 2026-12-08, sobre `526743f`. Liberado pelo C012 (ACAO1, itens P4.1 a P4.4). Nenhum código mudou: o lançador, o `app.py` e o harness ficaram como estão (P4.4).

## O que mudou

- **`docs/entregas/1.11/sqlv2/roteiro_janela.md`:**
  - **Parágrafo novo, abaixo da tabela de passos:** **Entrada da Web pelo arquivo do lançador**. Vale para toda subida da Web do roteiro: os passos 3, 9 e 9b, a retomada sem o gate da linha 9b dos critérios e o passo 1 do Rollback. A ordem é a do C012 (P4.1):
    1. o lançador, por dot-source no mesmo `pwsh`; nunca `pwsh -File`, `Start-Process` nem outra janela;
    2. a subida, com o comando de sempre. A da sessão principal vai com `> j9_web_stdout.txt`, pelo parágrafo da saída redirecionada;
    3. a abertura pelo `%LOCALAPPDATA%\AgentDBA\run\web_entrada.url`. A recarga (F5) para a sessão, e o operador reabre pelo arquivo (D2);
    4. a linha do AJ13 na barra lateral, lida logo depois de abrir e antes de qualquer kill, inclusive o kill de prova do 9b, e antes de qualquer parada (REC3 do D001);
    5. a parada: parar a Web e conferir a 8501 sem listener. Só então apagar o arquivo e rodar `Remove-Item Env:AGENTDBA_WEB_TOKEN` no `pwsh` da subida, com `Test-Path` de cada um (R2). Depois da parada, a URL antiga não abre mais.
  - **Passos 3, 9, 9b, retomada sem o gate e Rollback 1:** apontam para o parágrafo. O passo 9 ganhou o lançador antes do comando, a abertura pelo arquivo e a linha do AJ13 anotada no `j9_gate_ligado.txt` antes do 9b. O 9b ganhou a retomada pelo lançador e a aba aberta pelo arquivo.
  - Nenhuma frase fixada por teste antigo foi tirada. O comando de subida segue o mesmo em todo lugar.
- **`docs/OPERACAO.md` §4:** a ordem lançador → comando → arquivo e a recarga (D2). Também:
  - a parada na ordem do roteiro;
  - o token proibido no `.env`, com o efeito da E2'' e os dois residuais (o R1 da C7 do P2''' e a CLI);
  - o histórico do navegador (A7);
  - o traceback no stdout pelo `logger.enableRich`, ativo nesta instalação: se a opção mudar, ele vai para o stderr (OBS2 do C010).
  - Saiu a frase "Abrir `http://127.0.0.1:8501` no navegador"; nenhum teste a fixava.
- **`tests/test_roteiro_entrada_web.py` (novo):** 13 testes, só com asserções novas. Os testes antigos do roteiro, do loopback e do OPERACAO passam sem mudança: 170 passed antes da suíte.

## Desvio declarado do X3 (C006)

O plano previa o `Remove-Item Env:AGENTDBA_WEB_TOKEN` logo depois de o servidor subir e de novo na parada. Só a parada é possível [C]: o `pwsh` da subida fica ocupado pelo servidor em primeiro plano até ele parar. O C012 (P4.1, item 5) já põe a remoção só na parada.

Enquanto o servidor vive, a variável fica em dois lugares:
- no `pwsh` da subida;
- no próprio app, que a tira do seu ambiente.

O ensaio mostra `True` no `pwsh` antes do `Remove-Item` e `False` depois. Isso prova que o `pop` do `app.py` não limpa o `pwsh` pai e que a remoção na parada é necessária.

## Provas

| Item | Resultado | Arquivo |
|---|---|---|
| Testes antigos (roteiro, loopback, RAG/OPERACAO) com o texto novo | 170 passed | (rodada antes da suíte) |
| Testes novos | 13 passed | `pytest_p4.txt` (na suíte) |
| Controle negativo (texto de `526743f`) | 13 failed | `controle_negativo.txt` |
| Mutantes do roteiro | m0 OK; 8 de 8 DETECTADA | `mut_roteiro.md` |
| Mutantes do OPERACAO | m0 OK; 4 de 4 DETECTADA | `mut_operacao.md` |
| Ensaio dos comandos (P4.3) | [C], tabela abaixo | `ensaio/` |
| Greps do PROCESSO §5 | iguais aos do P2'''; o teste novo, fora do `git grep`, sem achado | `greps.txt` |
| Suíte inteira, 2 rodadas | 2148 passed (2135 + 13), 32 skipped, 0 failed; 926,13 s e 918,59 s | `pytest_p4.txt`, `duracoes_p4.txt` |

**Duração acima do teto [C], causa [H]:** as duas rodadas passaram do `TIMEOUT_PYTEST` de 900 s do `verificacao_padrao.py`, contra 464,41 s no P2'''.
- A lentidão é uniforme: os 20 testes mais lentos levam cerca de 2 vezes o que levavam no ACH1. Os da RAG, por exemplo, passaram de 16,22 s para 35,06 s, e o B7 não os toca.
- O P4 só acrescenta 13 testes de texto, de cerca de 2 s.
- Nenhum processo do ensaio ficou vivo, e a carga da CPU depois da 1ª rodada estava em 1%.
- Hipótese: lentidão da máquina na criação de processos.
- Efeito no P6: com essa duração, o C8 estoura o teto e dá NÃO VERIFICADO.

## Ensaio [C] (C012, P4.3)

**Montagem:**
- cópia `git archive 526743f` no scratchpad;
- porta 8599;
- `.env` fictício: DSN em loopback sem listener, sem credencial e sem `ORACLE_SANDBOX`;
- sem VPN e sem MODELO.

**O `pwsh` do operador:** um `pwsh -NoProfile -Command -`, que recebe cada comando como uma linha digitada. Ele começa com o ambiente real (L1); só lá dentro o `LOCALAPPDATA` vai para o scratchpad. O `streamlit` do roteiro é uma função que chama o Python pelo caminho completo (`sys.executable`).

**A parada** é pelo (2) do aborto do 9b: o dono do listener, conferido pela linha de comando, recebe `Stop-Process`.

**O valor do token** fica só na memória do script, que lê o `k` do arquivo como o navegador leria. Nenhuma saída o grava. Script: `ensaio/b7_p4_ensaio.py`.

| Etapa | Resultado |
|---|---|
| (1)+(2) lançador e subida no mesmo `pwsh` | o lançador imprime só o caminho; o servidor fica de pé |
| (3)+(4) sessão com o `k` do arquivo | a página abre, sem recusa, e a linha do AJ13 aparece |
| recarga sem `k` | recusada |
| (5) parada | o processo parado é o do `app.py`; a conferência do listener dá `ObjectNotFound` |
| variável no `pwsh` antes do `Remove-Item` | `True` |
| arquivo e variável depois da remoção | `False`, `False` |
| nova conexão com o servidor parado | recusada (`ConnectionRefusedError`) |
| nova subida sem o lançador, no mesmo `pwsh`, com o `k` antigo | toda sessão recusada (sem variável e sem arquivo) |
| nova subida com o lançador | token novo, diferente do anterior; o `k` antigo é recusado e o novo entra, com o AJ13 |
| parada e limpeza final | `False,False` |
| token em alguma saída | nenhuma: stdout e stderr do `pwsh`, `j9_web_stdout*.txt`, `auditoria_oracle.log` e Get-History |
| Get-History do `pwsh` do ensaio | 25 linhas, nenhuma com o token |

**`ConsoleHost_history.txt` da sessão de ensaio [F]:**
- O `HistorySavePath` foi apontado para o scratchpad (`psreadline=ok`). Com o stdin redirecionado, porém, o PSReadLine não lê as linhas, e o arquivo não foi criado.
- A cópia das linhas por `AddToHistory` falhou sem console (`MethodInvocationException`).
- O PSReadLine grava só as linhas digitadas. São as mesmas do Get-History, e os comandos do roteiro são literais, sem o valor.
- O arquivo real do operador não foi lido.

**[I]:** na 3ª subida, o servidor escreveu no stderr um `ConnectionResetError` do `_ProactorBasePipeTransport` do asyncio quando o cliente de teste fechou o WebSocket. É ruído do Windows no fechamento da conexão e não traz o token.

## Para o coordenador

- **"Antes do kill" (REC3):** o roteiro lê o AJ13 logo depois de abrir, o que cobre os dois sentidos: o kill de prova do 9b e a parada da Web.
- **Testes de roteiro no commit do P4:** o P4.4 diz "só documentação/roteiro". O plano aprovado inclui testes de roteiro e mutantes no P4. Nenhum deles é lançador, `app.py` ou harness, então vão no mesmo commit.
