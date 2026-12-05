# Conferência C7: passo 2 com a emenda E1 (`1.11-residuais-9b`)

- **Quem confere:** subagente `seguranca`, modelo `claude-opus-5-5`. Só leitura; não conectei ao Oracle e não rodei pytest.
- **Base:** `main`, HEAD `e9afcb9`, diff no working tree de `roteiro_janela.md`, `test_roteiros_janela.py` e `test_web_loopback.py`.
- **Veredito:** **NÃO CONFORME, sem bloqueante.** Os 11 achados do Gemini estão tratados no texto. Ficam **2 maiores**: o rollback depois do 9b sobrescreve a evidência do 9b, e a hora mostrada pelo comando da `ref` sai errada no pwsh 7. Há também 6 menores.
- **Incidente de ferramenta:** o guarda (R2) barrou um `grep -rn ... .` meu sobre a raiz. Não contornei: a busca foi refeita com a ferramenta Grep, sobre caminhos limitados, sem tocar o `.env`.

## 1. Achados R5-01 a R5-11 contra o texto novo

| Achado | Onde está no texto novo | Situação |
|---|---|---|
| R5-01 | O 9b (2) acha a `ref` pela última INTENCAO; o (3) usa o gerador **sempre com `-IdIntervencao`**; o (4) roda na pasta da rodada, com `ref_aprovacao` e o trio iguais | Fechado. Fica o defeito M2, que está no comando da `ref` |
| R5-02 | Pasta vazia e local; `defs.sql` com STARTUP_DIAG; o trio informado no chat; os 7 campos e a instância conferidos antes do ✅ | O texto está fechado. A trava no código é residual, **PENDENTE APROVAÇÃO** (plano:158) |
| R5-03 | O (2b) roda com o alvo aberto; MARCADA tem teto de 3 repetições; "Nenhuma conclusão autoriza nova tentativa"; o passo 3 da R-S3 não vale | Fechado |
| R5-04 | Os gatilhos novos cobrem os desfechos reais. O (2b) vale "sempre que o ✅ foi clicado ou há dúvida"; o texto avisa o TTL de 300 s | Fechado. Os textos citados existem: `app.py:537,571-573,590,604,610,617`; TTL em `oracle_dba.py:77` |
| R5-05 | Item 6 dos pré-requisitos; faixa de hora; 📧 conferido; gatilho de aborto | Fechado. Sobre o sucesso do SMTP, ver o m5 |
| R5-06 | A linha 161 manda fechar o shell do passo 9, subir com o comando de loopback, conferir que "HABILITADO" não aparece e fazer o Rollback passo 1 | Fechado |
| R5-07 | Aba única e limpa, Ollama Online, sem automação, aprovador identificado, "não esperar o spinner" | Fechado. A recusa é gravada antes do LLM (`app.py:519-523` antes de `:657`) |
| R5-08 | R1 (`-ErrorVariable`) e R2 (`Get-CimInstance` antes do `Stop-Process`) | Fechado |
| R5-09 | INVALID leva ao rollback; a proibição de recompilar vai até a decisão; o D1 ficou mapeado | **Parcial:** a colisão saiu do `j7_` e passou para o próprio `j9b_` (M1) |
| R5-10 | O `exit` é o (6); L57; tabela de contas; linha 163 | Fechado. A nova frase sobre os passos 8 e 9 abre o M1-b |
| R5-11 | 11 testes novos, mais o de loopback; 37/37 mutantes DETECTADA | Fechado no que foi pedido. Os testes **travam o M1** e não pegam o M2 |

## 2. As quatro perguntas

- **Kill fora do alvo:** o texto novo não cria esse caminho. Nenhuma instrução nova chama o PKG; as conferências são só leitura (`conferencia_r_s3.sql`, `conferencia_janela.sql`). No código, as defesas continuam como estão:
  - INTENCAO gravada antes da reconsulta (`oracle_dba.py:2092-2106`);
  - pendência limpa antes da chamada (`app.py:519`);
  - o fechamento do LLM vai sem `tools` (`app.py:657-660`), então um TIMEOUT ou um Abortar não abre cartão novo sozinho.

  O residual R5-02 continua: a Web aceita qualquer USER fora dos protegidos, e no 9b a mitigação é só humana.
- **Aprovação não humana:** o texto a proíbe expressamente. O código não consegue impedir (residual inerente). O C3 está em `2f5cce7`.
- **Nova tentativa:** fechada. A frase "Nenhuma conclusão autoriza nova tentativa no 9b" substitui o passo 3 da R-S3. O TIMEOUT manda ignorar o "reconsultar" da tela, e o D1 diz "não se repete no mesmo dia". Os testes travam isso pela lista de permissões proibidas e por "nova tentativa" só em frase negativa.
- **Falso ENCERRADA:**
  - No caminho de sucesso, não há falso ENCERRADA. A conclusão exige a `ref` do 9b e o trio iguais, e as duas consultas só dão ENCERRADA com a sessão ausente na `GV$SESSION` (`conferencia_r_s3.sql:53`, `conferencia_janela.sql:53`). O alvo continua aberto até o (6).
  - **Na evidência, há falso ENCERRADA, pelo M1.**

## 3. Achados novos

### M1 (maior): o rollback depois do 9b sobrescreve a evidência do 9b

- **Fato verificado no diff:**
  - o 9b (4) e o (2b) gravam com `SPOOL j9b_conferencia_janela.txt`;
  - a linha 161 ("o passo 2 da seção Rollback **grava** em `j9b_conferencia_janela.txt`"), a linha 163 e o Rollback passo 2 (linha 183) apontam para o **mesmo arquivo**;
  - o plano E1:144 pede exatamente isso.
- **Efeito:** um `SPOOL` sem `APPEND` substitui o arquivo.
  - No caso MARCADA depois da 3ª repetição (Contrato), o alvo já levou `exit` no (3). A nova conferência mostra a mesma linha de auditoria como **ENCERRADA**, porque o `s.sid` fica nulo (`conferencia_janela.sql:53`).
  - A evidência da classificação vira falso ENCERRADA.
- **Leitura alternativa:** pela convenção da linha 162 ("já salvo vale para o passo 2"), o operador pode reaproveitar o arquivo. Isso não acontece com "grava em".
- **M1-b:** a linha 163 nova estende a regra 1 → 2 → 3 aos passos 8 e 9 sem dizer o arquivo. Depois do 7c, o `j7_` existe: ou é sobrescrito, ou é reaproveitado sem as tentativas do 8.
- **Mudança mínima** (emenda ao E1:144, decisão da sessão principal):
  - no Rollback passo 2: "nunca sobrescreve um `j*_conferencia_janela.txt` existente; depois do 7c, grava em `jrb_conferencia_janela.txt`";
  - nas linhas 161 e 163: citar `jrb_` no lugar de `j9b_`.
- **Teste que prova a mudança:** extrair os nomes `j\w+\.txt` que os passos da linha 9b gravam por `SPOOL` (`_p9b()[2]`) e os que o Rollback passo 2 e as linhas 161 e 163 mandam gravar. As duas listas têm de ser disjuntas, e `jrb_conferencia_janela.txt` tem de aparecer nas três.
- **Controle negativo:** o teste falha no texto atual, porque `j9b_conferencia_janela.txt` está nas duas listas.
- **O que muda nos testes atuais:** as expectativas de `test_r5_classificacao_d1_...`, de `test_r5_linha_163_...` e o mutante `M_ROLLBACK_PASSO2_SEM_J9B`. Isso entra na lista de alterações.

### M2 (maior): a hora do comando "Achar a `ref`" sai convertida no pwsh 7

- **Fato verificado** por sonda no PowerShell 7.7.0, só com um texto literal, sem arquivo e sem log: `{"timestamp":"2026-12-04T11:00:00+00:00",...} | ConvertFrom-Json | Select-Object -Property timestamp` mostra `04/12/2026 08:00:00`. A hora sai **local, sem fuso**.
- **O conflito:** o texto diz "Mostra a hora (UTC)" e manda convertê-la para a hora local. O operador subtrai de novo e chega a uma diferença de 3 h para o clique. Pelo texto, isso leva a "não bater: anotar e acionar o responsável".
- **Consequência:** a falha é fechada, mas é um falso desencontro. No sucesso, as conferências "não fecham", o 9b vira aborto e cai no D1 ("na dúvida: contrato"), o que pode levar a um rollback sem motivo.
- **Regressão:** o `gera_defs_r_s3.ps1:8-9,58-62` já evita esse problema (G9, J-07), tirando a hora do texto bruto.
- **Mudança mínima:** montar a saída com `[regex]::Match($linha,'"timestamp"\s*:\s*"([^"]+)"').Groups[1].Value` sobre a linha bruta, no lugar da propriedade convertida. O filtro de INTENCAO, o `-Last 1` e a ausência do aprovador continuam como estão.
- **Teste:** no `test_r5_comando_da_ref_roda_e_mostra_a_ultima_intencao`, exigir `2026-12-04T11:00:00+00:00` literal no stdout.
- **Controle negativo:** no pwsh 7, o teste falha no código atual. No 5.1 ele passaria nas duas versões, porque lá o texto fica como string; por isso o teste deve exigir `pwsh` ou registrar o motor usado.
- **Mutante de controle:** voltar para `-Property timestamp`.

### Menores

- **m1:** o banner de sucesso só aparece depois da resposta do LLM.
  - Não há `st.success`: o `aviso_ui` vai para `messages` (`app.py:648`) e só é desenhado no rerun (`:946`), depois do `chat.completions.create` sem timeout (`:657`).
  - Os erros, ao contrário, aparecem na hora (`:587,594,601`).
  - O gatilho "a Web trava" não tem prazo. Sugestão: dar um teto (por exemplo, 3 min de spinner, dentro dos 12) e dizer que o banner depende do LLM.
- **m2:** o (2b) cita "as conferências (2) a (4) da linha 9b dos passos" dentro de uma ordem que já tem o seu próprio (2). Sugestão: "(2), (3) e (4) da coluna Conferir".
- **m3** (inferência, porque não li o `.env`):
  - a Web lê o `.env` com `load_dotenv(override=False)` (`app.py:89`); o comando da `ref` e o gerador leem `AGENTDBA_LOG_DIR` do shell do operador;
  - se o `.env` definir essa variável, o operador lê outro log. A falha é fechada (sem INTENCAO do 9b, o processo para) e o problema já existe no gerador;
  - sugestão: conferir na pré-checagem.
- **m4:** `KILL_DESABILITADO` (`app.py:581-587`) não tem nome no D1. Cai em "NÃO executada" e "na dúvida: contrato". É conservador; com o gate ligado, seria mais exato classificar como Infra.
- **m5:** o (1) do sucesso não manda anotar o detalhe "Notificação SMTP" do banner (`app.py:606`), e a regra SMTP do D1 depende dele.
- **m6:** `conferencia_janela.sql:68` imprime "a tentativa do passo 7 ... e a ultima", texto enganoso no 9b. Os testes de permissão usam uma lista de frases proibidas, e uma paráfrase passaria (limite inerente aos testes de texto).

## 4. Testes e mutação (saídas fornecidas)

- `mut_p2_roteiro.md`: m0 com 136 passed; **37/37 DETECTADA**, nenhuma inválida.
- A cópia de mutação tem só `test_roteiros_janela.py`. O teste novo de `test_web_loopback.py` não entrou na bateria; ele conta `CMD` == 1 na linha 161.
- `controle_negativo.txt` em `HEAD~`: 12 failed e 2 passed. Os 2 que passam são, por inferência, guardas de ausência ou de texto do `app.py`, que também passam na base.
- Os testes não pegam o M2 e consolidam o M1.

## 5. Decisões do responsável

- **PENDENTE APROVAÇÃO:** a trava de conta no código (R5-02 técnico). Hoje é residual, com mitigação humana.
- A emenda ao E1:144 do M1 (nome do arquivo do rollback depois do 9b e regra de não sobrescrever) muda o texto do plano aprovado. Por isso, precisa do aceite do responsável.
- O M2 e os menores são da sessão principal (Opus), no bloco das linhas 119 e R-S3, antes do pedido do delta ao Gemini.
