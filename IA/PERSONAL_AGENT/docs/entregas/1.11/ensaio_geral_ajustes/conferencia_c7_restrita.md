# Conferência C7 restrita: correção do C1 (aborto do 9b)

- **Quem:** subagente de segurança, modelo `claude-opus-5-5`. Só leitura; grava só este arquivo.
- **Base:** `main` em `e809990` + diff não commitado em `docs/entregas/1.11/sqlv2/roteiro_janela.md` (linha 160) e `tests/test_roteiros_janela.py` (`test_c7_c1_ordem_do_aborto_do_9b_painel_web_e_so_depois_o_exit`).
- **Escopo:** fechamento do C1 de `conferencia_c7.md` e regressão no 9b. C2 e C3 ficam fora.
- **Veredito:** **CONFORME** para o C1, sem regressão no 9b. Há 1 achado novo no mesmo trecho (C4): já existia em `e809990`, e a minha recomendação do C1 também não o previu. Recomendo corrigi-lo antes do R5. O C5 é texto.

## 1. Fatos verificados agora

| Ponto | Evidência | Resultado |
|---|---|---|
| O botão existe e recusa | `app.py:948-956` (**🛑 Abortar**, chama `processar_decisao_hitl(aprovado=False)`); `app.py:519` (limpa a `hitl_pendente` antes do registro); `app.py:523-524` (`REJEITADO` no `registrar_decisao_kill`); `app.py:575-579` (aviso "Ação Abortada"); `app.py:513` (o id do aprovador só é obrigatório para aprovar) | O texto "registra a recusa e limpa a pendência" confere |
| Um cartão aberto mantém o Aprovar | `app.py:910-946` | O texto "mantém o **✅ Aprovar** ativo" confere |
| Ordem (1) painel, (2) Web e 8501, (3) `exit` | diff, `roteiro_janela.md:160`, coluna de ação | Confere com a mudança mínima do C1 (`conferencia_c7.md:32-35`) |
| HITL atrasado | "também quando o HITL não apareceu, porque o pedido pode seguir na fila do Ollama" | Coberto. Também responde "quando" para a `:161`: a Web para no (2) |
| Controle negativo | `c7_c1/controle_negativo.txt`: 1 failed em `e809990`, na asserção do passo (1) | Válido. Exige o botão e o painel, não a palavra solta "Abortar" (pedido do C1) |
| Mutação | `c7_c1/mut_c7_c1.md` e `.json`: m0 passed, 6 de 6 DETECTADAS (painel, parar a Web, listener, `exit` primeiro, troca de ordem, HITL atrasado) | Cobre o que o C1 pediu: tirar a frase ou trocar a ordem |
| Regressão | rodado agora, sem `ORACLE_SANDBOX`: `tests/test_roteiros_janela.py` 123 passed, 0 skipped; `-k "9b or aj12 or c7_c1"` 12 passed | Sem regressão nos testes do 9b. A suíte inteira (2052+1) não foi rodada por mim |
| Seletor do teste | `test_roteiros_janela.py:1232-1233` (`_criterios_9b`) e `split(" | ")[2]` | A coluna de ação é a certa. Um " \| " a mais na linha desloca o índice, e o teste falha fechado |

## 2. Ataque à correção

- **Abas e concorrência:** o Abortar limpa só a `session_state` da aba. Uma pendência em outra aba, ou um cartão novo que o LLM proponha depois da recusa, é coberto pelo (2): parar o processo derruba todas as abas e o websocket. Sem servidor, ninguém clica em Aprovar. O (2) é a barreira que falha fechado; o (1) serve ao registro. *Inferência:* não rastreei se o rerun de `app.py:956` chama o LLM de novo, mas o (2) cobre os dois casos.
- **Interrupção:** o Ctrl+C dado durante o spinner do Abortar pode perder a linha `REJEITADO`. O texto manda clicar primeiro, então isso é residual baixo.
- **CLI:** pelo passo 9 (`roteiro_janela.md:118`), a CLI sobe, mostra o aviso e sai antes da Web. Não sobra um segundo canal com o gate ligado.

## 3. Achados novos

### C4 (baixa-média, evidência do kill; pré-existente; recomendado antes do R5): o `exit` vem antes da R-S3 no "resultado desconhecido"

- **Fato:** a ação diz "(3) só então o `exit`..." e, **depois**, "'Resultado desconhecido': seguir a seção R-S3". A conclusão da R-S3 depende da presença da sessão: `conferencia_r_s3.sql:53` (`ENCERRADA`/`MARCADA_PARA_KILL` com a sessão ausente dá `ENCERRADA`) e `:51-52` (sem registro: VIVA ou AUSENTE).
- **Efeito:** fechada a janela do alvo antes, um `MARCADA_PARA_KILL` que não derrubou a sessão vira `ENCERRADA`, e "sem registro, sessão viva" vira "ausente, saiu por outro caminho?". O registro do D1 fica sujo. Não há risco de kill indevido, porque a Web já parou no (2).
- **Origem:** em `e809990`, a coluna de critério já dizia "com a janela do alvo fechada (`exit`)". A correção só tornou a ordem explícita.
- **Mudança mínima** (linha 160, entre o (2) e o (3)): "se apareceu 'resultado desconhecido', fazer os passos 1 e 2 da seção R-S3 **com a janela do alvo ainda aberta**, porque a conclusão depende da sessão na `GV$SESSION`". O trecho não pode citar "`exit`" antes do (3), senão quebra a asserção do `exit` no teste atual.
- **Teste:** na coluna de ação, "com a janela do alvo ainda aberta" aparece 1 vez, e o índice da R-S3 fica antes do de "(3) só então".
  - **Controle negativo:** no working tree atual, a R-S3 vem depois do (3), então o teste falha.
  - **Mutante:** mover a frase para depois do (3) tem de sair DETECTADO.

### C5 (baixa, texto): "`Get-NetTCPConnection ...` vazio"

- **Fato (sonda local, porta 65531 livre):** o cmdlet não devolve saída vazia. Ele devolve um `RemotingErrorRecord`: "Nenhum objeto MSFT_NetTCPConnection correspondente encontrado...". O operador vê um erro em vermelho onde o texto promete "vazio".
- **Proposta:** "com `-ErrorAction SilentlyContinue`, sem saída" ou "a mensagem 'Nenhum objeto MSFT_NetTCPConnection'". O trecho exato do teste e o mutante `M_C1_SEM_LISTENER` acompanham a mudança. Não é enfraquecimento.

## 4. Residuais (decisão do responsável, PENDENTE APROVAÇÃO se aceitos)

- O Ctrl+C do Streamlit pode travar no Windows com o listener vivo. O texto manda conferir, mas não diz o que fazer se o listener continuar (por exemplo, encerrar o `OwningProcess` e conferir de novo).
- **Guarda:** o `Grep` recursivo em `docs/` (procurando outros usos do `Get-NetTCPConnection`) foi bloqueado pelo R2 (".env"). Não repeti a busca. A consistência do C5 com o resto do roteiro fica para a sessão principal conferir.
