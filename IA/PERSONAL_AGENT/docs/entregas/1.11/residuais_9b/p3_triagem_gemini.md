# Triagem da revisão do Gemini (plano `1.11-residuais-9b`, passo 3)

- **Relatório:** `r5_revisao_gemini.md` nesta pasta. É uma cópia sem edição do arquivo gravado pelo Antigravity em `ensaio_geral_ajustes/` (sha256 `7242a56c…95da`, gravado às 17:23).
- **Base revisada pelo Gemini:** `85d303f`. Depois dela, o C3 entrou em `2f5cce7`.
- **Triagem:** sessão principal (Opus 5.5), 2026-12-04. Cada achado foi conferido no código e no roteiro do HEAD `2f5cce7`.
- **Vereditos:**
  - **CONFIRMADO:** o defeito existe como descrito;
  - **PARCIAL:** parte já resolvida ou fora do escopo;
  - **JÁ PREVISTO:** coincide com um item do plano.

## Conferências feitas

| Afirmação | Onde | Resultado |
|---|---|---|
| Sem `-IdIntervencao`, o gerador pega só o último RESULTADO desconhecido e falha com `throw` quando não há | `gera_defs_r_s3.ps1:42-44` | confirmada |
| TTL de 300 s; a tela diz "Peça ao agente para reconsultar a sessão" | `oracle_dba.py:77`; `app.py:573` | confirmada |
| "estado desconhecido" é um texto diferente de "resultado desconhecido" | `app.py:537` | confirmada |
| `MARCADA_PARA_KILL` conta como executada (banner verde) | `oracle_dba.py:84` | confirmada |
| Órfã só é reconciliada depois de TTL + 300 s | `oracle_dba.py:81` | confirmada |
| Fechamento pós-HITL chama o LLM sem timeout explícito | `app.py:657` | confirmada |
| A Web aceita qualquer `USER` fora de `USUARIOS_PROTEGIDOS`; a lista de sessões vem com ACTIVE primeiro, 10 linhas | `oracle_dba.py:123,941,505-507` | confirmada |
| `conferencia_janela.sql` já traz `ref_aprovacao` e o trio, e o roteiro não manda cruzar | `conferencia_janela.sql:49-50`; roteiro linha 119 | confirmada (a correção é só de texto) |
| Passo 3 da R-S3: "ENCERRADA: seguir" e "repetir em 1 minuto" sem teto | roteiro linhas 92-93 | confirmada |
| Linha 134 (INVALID → rollback) contra "manter o v2" da linha 161 | roteiro | confirmada |
| Rollback passo 2 grava `j7_conferencia_janela.txt`, já gravado na 7c | roteiro linha 173 | confirmada |
| `allowedHosts` ausente | `.streamlit/config.toml` em `85d303f` | **resolvido em `2f5cce7`** (C3) |

## Vereditos

| ID | Sev. Gemini | Veredito | Correção proposta (roteiro e testes; nenhum código Python) |
|---|---|---|---|
| R5-01 | bloqueante | CONFIRMADO | Linha 119: `gera_defs_r_s3.ps1` **sempre com `-IdIntervencao <ref>`**, com a ref tirada da INTENCAO do 9b no `kill_approval.log` e o trio conferido contra o `defs.sql`; `conferencia_janela.sql` na **pasta da rodada** (com o `t0.sql`), salva em `j9b_conferencia_janela.txt`, exigindo `ref_aprovacao` igual à ref e o trio igual ao `defs.sql` |
| R5-02 | bloqueante | CONFIRMADO (texto); trava técnica **fora** | Linha 119: pasta nova, vazia e local; `defs.sql` não vazio, com `STARTUP_DIAG`; o pedido no chat informa inst_id, sid e serial; antes do ✅, conferir no cartão os 7 campos e a instância contra o `defs.sql`. A trava de conta no código (aceitar só `STARTUP_DIAG`) mudaria o produto, que é código de segurança: fica como residual para decidir |
| R5-03 | bloqueante | CONFIRMADO; a parte 1 é o C6 (JÁ PREVISTO) | Linha 160: tudo dentro do (2b), com a janela do alvo aberta: o gerador com `-IdIntervencao`, a R-S3, até 3 repetições de MARCADA (1 min) e a `conferencia_janela.sql`. Trocar "segue o passo 3 da R-S3" por uma regra própria do 9b: **nenhuma conclusão autoriza nova tentativa** e tudo vai para o D1. Linha 119: tratar `MARCADA_PARA_KILL` do banner verde da mesma forma |
| R5-04 | bloqueante | CONFIRMADO | Linha 160: novos gatilhos de aborto, cada um sem nova tentativa: turno sem cartão HITL, TIMEOUT (ignorar o "reconsultar" da tela), "estado desconhecido", "NÃO executada", falha ao gravar RESULTADO, e queda ou F5 depois do ✅. O (2b) vale **sempre que o ✅ foi clicado ou há dúvida se foi**, não só com "resultado desconhecido". Linha 119: avisar que o cartão expira em 5 min |
| R5-05 | maior | CONFIRMADO | Pré-requisitos (linhas 9-14): item condicional do 9b com o aviso SMTP registrado no log antes do ▶ (destinatários e data/hora). Linha 119: conferir o horário avisado e o destinatário mostrado na Web. Linha 160: aviso ausente, destinatário divergente ou fora do horário bloqueia |
| R5-06 | maior | CONFIRMADO | Linha 161: fechar o shell do passo 9 e subir em shell limpo com o comando de loopback, sem "HABILITADO", com as conferências do Rollback passo 1. Teste: `CMD` também na linha 161 |
| R5-07 | maior | PARCIAL: o item 3 foi resolvido em `2f5cce7` | Linha 119: aba única e limpa (🗑️ Limpar Chat, sem cartão herdado), "Ollama Local: Online" na barra lateral, proibição expressa de a sessão principal ou uma automação de navegador pedir ou clicar, e aprovador humano identificado. Linha 160 (1): o REJEITADO é gravado antes da resposta do LLM; não esperar o spinner para seguir ao (2) |
| R5-08 | maior | JÁ PREVISTO (R1 e R2 do passo 2) | Conforme o plano |
| R5-09 | maior | CONFIRMADO | Linha 161: pacote INVALID leva ao rollback (vale a linha 134; sem "manter o v2"), e a proibição de recompilar vai até a decisão pós-9b. Rollback pós-9b: o passo 2 grava `j9b_conferencia_janela.txt`, sem sobrescrever o `j7_`. D1: mapear `FALHA_LOG_APROVACAO`, falha de RESULTADO, TIMEOUT, recusa antes do PKG, MARCADA persistente e falha de SMTP |
| R5-10 | menor | CONFIRMADO | Linha 119: `exit` do alvo ao fim das conferências do caminho feliz, mais o lembrete da L57. Linha 45: incluir o alvo do 9b. Linha 163: os passos 8, 9 e 9b não disparam rollback automático, e a ordem 1 → 2 → 3 continua |
| R5-11 | menor | CONFIRMADO | Testes do 9b com ordem e ausência de permissões contraditórias. Os 7 mutantes do Gemini entram na bateria de mutação e precisam sair DETECTADA |

## Efeito no plano

- Os 4 bloqueantes, e também os maiores, pedem só mudanças de texto no roteiro e nos testes. Nenhum pede código Python.
- **O escopo cresce além do passo 2 aprovado**, que tratava só do C6, R1 e R2. Pelo plano, achado bloqueante volta ao responsável antes da janela.
- A janela do passo 4 **não começa** antes de:
  - essas correções;
  - um novo pedido de revisão (delta) ao Gemini, sobre o texto corrigido.
- **Residual para decidir:** a Web aceita encerrar qualquer `USER` fora dos protegidos (R5-02, parte técnica). No 9b, a mitigação fica por conta da conferência humana dos 7 campos no cartão.
