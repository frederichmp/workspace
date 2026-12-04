# Conferência C7 restrita 2: C4 e C5 da C7 restrita (passo 9 de `1.11-ensaio-geral-ajustes`)

- **Modelo:** claude-opus-5-5 (subagente de segurança, só leitura)
- **Base:** HEAD `c06f3df` mais o diff não commitado em `docs/entregas/1.11/sqlv2/roteiro_janela.md:160` e `tests/test_roteiros_janela.py:1287-1305`.
- **Veredito:** **CONFORME** para o C4 e o C5, sem regressão no 9b, e a expectativa mudada do teste não é enfraquecimento. Há uma observação nova, C6 (baixa, só texto, não bloqueia): as repetições do passo 3 da R-S3 e a `conferencia_janela.sql` continuam sem ordem em relação ao `exit`. Recomendo corrigi-la antes do R5, junto com o que vier da revisão do Gemini.

## 1. Fatos verificados agora

- `git diff`: a linha 160 ganhou três coisas. A primeira é o `-ErrorAction SilentlyContinue` "sem saída". A segunda é "se o listener continuar, `Stop-Process -Id <OwningProcess>` e conferir de novo". A terceira é o "(2b)", com os passos 1 e 2 da R-S3 "**com a janela do alvo ainda aberta**", entre o (2) e o (3). Além disso, "seguir a seção R-S3" virou "a ação segue o passo 3 da seção R-S3".
- `git show HEAD:...roteiro_janela.md | grep -c "(2b)|janela do alvo ainda aberta|OwningProcess|SilentlyContinue"` = **0**. Em `c06f3df`, então, nenhum dos quatro trechos novos existe, e cada `count == 1` do teste falha. O `controle_negativo.txt` mostra a primeira falha (o trecho do C5, `:1300`), porque o laço para no primeiro `assert`. A falha dos trechos do C4 em `c06f3df` vem da ausência do texto e dos mutantes, não do controle.
- `mut_c7_c4c5.md`: m0 deu 1 passed; os 5 mutantes saíram DETECTADA. O `M_C4_RS3_DEPOIS_DO_EXIT` cai na ordem (`:1302`, posições `[..., 617, 576]`). Os outros quatro caem na contagem (`:1300`).
- Rodei `env -u ORACLE_SANDBOX ... pytest tests/test_roteiros_janela.py` no working tree: **123 passed**. A suíte inteira não rodou aqui; o baseline 2053/32 é da sessão principal.
- **Sonda local, só leitura:** `Get-NetTCPConnection -State Listen -LocalPort 65531 -ErrorAction SilentlyContinue` devolve `$null` (count 0, nenhuma saída). O cabeçalho padrão da tabela traz `OwningProcess`, e é dele que o operador tira o `<OwningProcess>`.
- `db/ops_kill.sql:207-209`: o kill é `... IMMEDIATE`. As conclusões que dependem da presença da sessão são `conferencia_r_s3.sql:51-54` e `conferencia_janela.sql:53-55`.

## 2. Veredito por ponto

**C4: fechado.** Os passos 1 e 2 da R-S3 vêm antes do (3), com o alvo aberto (`roteiro_janela.md:160`). A primeira leitura fica correta: "SEM REGISTRO, SESSAO VIVA" não vira mais "AUSENTE", e um `MARCADA_PARA_KILL` que não derrubou a sessão aparece como "MARCADA, AINDA PRESENTE", não como `ENCERRADA`. O trecho não cita `` `exit` `` antes do (3), então a asserção `:1303` continua valendo.

Esperar a R-S3 com o alvo aberto não abre canal de kill. A Web já parou no (2), a CLI saiu no passo 9 (`:118`), e a R-S3 é só leitura, como STARTUPADMIN. Para o agente, o caminho certo é o do gerador mais `conferencia_r_s3.sql` (`:85`). A Web parada antes do gerador também ajuda: o `kill_approval.log` já não recebe linhas novas.

**C5: fechado.** O texto bate com o comportamento medido: sem listener, não há saída. O residual do listener que continua agora tem ação: `Stop-Process` do `OwningProcess` e conferir de novo.

O `Stop-Process` não interrompe um kill aprovado. Em todas as condições de aborto, ou não houve "Aprovar" (HITL ausente, alvo diferente, Web sem "HABILITADO"), ou o execute já voltou ("resultado desconhecido" na tela). Nos dois casos o fluxo falha fechado.

**Expectativa mudada: não é enfraquecimento.** O trecho antigo "`...8501` vazio" virou um mais específico: o mesmo comando com `-ErrorAction SilentlyContinue`, e "sem saída" no lugar de "vazio", com o mesmo sentido. Dois trechos novos entram na contagem e na ordem (a lista foi de 4 para 6), e há uma asserção extra (`:1305`). O mutante que tira o listener continua morto pelo `count == 1`, e o `M_C5_SEM_ERRORACTION`, que volta ao texto antigo, sai DETECTADA.

**9b sem regressão:** continuam na linha 160 "Nunca dispara o rollback do v2 automaticamente", "Segue a classificação da linha seguinte", "também quando o HITL não apareceu" e o (1) Abortar. Os 123 testes do arquivo passam, entre eles os `test_p6_aj12_*`.

## 3. Observação nova

### C6 (baixa, texto, recomendado antes do R5): repetições e `conferencia_janela.sql` depois do `exit`

- **Fato:** o (2b) cobre só os passos 1 e 2. O passo 3 da R-S3 vem depois do (3) ("a ação segue o passo 3"), e ele manda "repetir em 1 minuto" quando dá MARCADA (`roteiro_janela.md:93`). Repetido depois do `exit`, `conferencia_r_s3.sql:53` passa a dar `ENCERRADA`. É o mesmo efeito do C4, agora na repetição.
- **Outro ponto:** a linha 161 inclui a `conferencia_janela.sql` com o t0 na evidência do aborto, sem dizer quando rodá-la. Depois do `exit`, `conferencia_janela.sql:53` também transforma MARCADA em ENCERRADA.
- **Inferência:** a classificação pelo D1 não muda, porque os critérios de contrato (p_status, linha de auditoria, `status_codigo`, `campos_divergentes`) não dependem da `GV$SESSION`. O que fica sujo é só o registro de que a sessão caiu ou não. Com o `IMMEDIATE`, MARCADA persistente deve ser raro. A frase do (2b) também não manda salvar a saída antes do `exit`.
- **Mudança mínima (linha 160, dentro do (2b)):** acrescentar "e, com a mesma janela aberta, a `conferencia_janela.sql` com o t0 e, se der MARCADA, até 3 repetições (como na linha 7), cada saída salva em `j9b_*.txt`".
- **Teste:** "`conferencia_janela.sql`" e "até 3 repetições" aparecem na coluna de ação, com índice entre o do (2b) e o do "(3) só então".
  - **Controle negativo:** no working tree atual, `conferencia_janela.sql` não aparece na coluna de ação da linha 160, então o teste falha.
  - **Mutante:** mover a frase para depois do (3) tem de sair DETECTADO.

## 4. Residuais (decisão do responsável; PENDENTE APROVAÇÃO se aceitos)

- **R1 (baixa):** o `-ErrorAction SilentlyContinue` esconde qualquer erro não terminal do cmdlet, inclusive uma falha de CIM, e não só "nenhum objeto". Uma falha da conferência leria como "sem listener" (falha aberta, só na conferência). A Web já recebeu o Ctrl+C e o cartão foi abortado no (1), então o efeito depende de dois erros seguidos. Alternativa, se o responsável quiser: conferir também pelo navegador que `http://127.0.0.1:8501` não responde.
- **R2 (baixa):** o `OwningProcess` é o processo filho do Streamlit. Encerrá-lo derruba a Web, que é o efeito desejado. Não há passo que confira que o processo é o Streamlit antes do `Stop-Process`. Na máquina do operador, com a porta reservada pela pré-checagem (`config.toml` com a porta 8501), o risco de ser outro processo é baixo (inferência).
- **C6:** fica a critério do responsável corrigi-lo antes do R5 ou aceitá-lo como residual.
