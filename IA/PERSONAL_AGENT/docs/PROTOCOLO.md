# Protocolo de subagentes (incorporado)

Incorporado ao `docs/PROCESSO.md` §3 em 2026-11-18 (tarefa `revisao-subagentes-v2`). O pedido segue o modelo do §3, com até 1.000 caracteres, e o retorno abre com a linha de status. O texto anterior está no histórico do git.

## Revisão do coordenador (2026-12-03)

- Plano que altera o MODELO (DDL, kill, chamada ao pacote ou qualquer outra escrita no banco) ou tem passo C7 vai ao coordenador **antes** da aprovação do responsável. A execução só começa depois da revisão dele e da aprovação do responsável.
- Os demais planos, o coordenador revisa **depois** da execução.
- O retorno ao coordenador leva o plano, ou o diff entre revisões, sem executar nada.
- Origem: decisão do coordenador no pedido do plano `1.11-ensaio-geral-ajustes` (texto literal no `GOVERNANCA_LOG.md`, 2026-12-03).

## Push sem confirmação (2026-12-06)

- O `git push` segue sem confirmação do responsável só quando todos os commits do envio alteram apenas arquivos sob `docs/`, nenhum deles código ou SQL.
- Antes do push, a varredura roda em chamada separada, uma por commit (`git show` do commit: linhas adicionadas e mensagem), com os termos da redação do 9b: e-mail, usuário, máquina, organização, aprovador, credencial e IP fora de loopback (127.0.0.1 e 0.0.0.0 ficam). Qualquer achado para o push e volta ao responsável.
- Envio com código ou SQL, dentro ou fora de `docs/`: o push segue por envio, com confirmação do responsável a cada um.
- Envio com commit que toque `docs/PROTOCOLO.md`, `docs/PROCESSO.md` ou arquivo de memória ou de regra do agente (`CLAUDE.md`, `.claude/`: agentes, configurações e hooks): o push também pede confirmação do responsável a cada envio, mesmo só com documentação.
- Banco, `ORACLE_SANDBOX=1` e aprovação HITL não mudam: continuam pedindo autorização explícita.
- Origem: texto literal do responsável no `GOVERNANCA_LOG.md` (2026-12-06), que restringe a autorização de push das 13:22.

## Autoaceitação de recomendação (2026-12-05)

- Regra do responsável, texto literal de 2026-12-05: "sempre aceite a sua propria recomendacao nao precisa ficar me perguntando ou pedindo autorizacao ok."
- Cobre: decisões de escopo, correção, forma de commit e triagem dentro de plano já aprovado, e os commits locais. O plano e o `GOVERNANCA_LOG.md` registram "recomendação da sessão, aceita por regra do responsável de 2026-12-05".
- Não cobre:
  - aprovar o `/plan`, que é sempre do responsável (revisão de plano já aprovado: ver Delegação ao coordenador);
  - a revisão do coordenador antes da aprovação, quando o plano altera o MODELO ou tem passo C7;
  - nenhuma alteração de regra ou permissão (`CLAUDE.md`, `docs/PROCESSO.md`, `docs/PROTOCOLO.md`, `.claude/`, memória do agente);
  - o "pode" para alterar o banco, a autorização escrita do `ORACLE_SANDBOX=1`, a aprovação HITL, a VPN antes do MODELO e o push fora da regra "Push sem confirmação".
- Mudança em memória que amplie, restrinja ou reinterprete permissão: a sessão mostra o texto integral e espera o "pode" do responsável antes de gravar.
- Precedência: instrução específica da mensagem atual prevalece sobre autorização geral anterior. Na dúvida, a sessão para e pergunta (desvio no push do `343c9a6`, `GOVERNANCA_LOG.md`, 2026-12-06).
- Origem: texto literal do responsável no `GOVERNANCA_LOG.md` (2026-12-06).

## Delegação ao coordenador e ciclo automático (2026-12-10)

- **Recomendação é decisão.** Toda opção marcada "(Recomendado)" pelo DEV ou pelo COORD é aceita pelo COORD em nome do responsável, sem perguntar. O repasse registra o literal e a opção escolhida. Isso vale para: decisões OPC_x, revisão de plano já aprovado, regra de convergência, residual e backlog, e ACEITO_RESSALVA com ajustes.
- **Toda DEC traz uma opção "(Recomendado)"** com justificativa de uma linha. DEC sem recomendação volta ao responsável.
- **NÃO CONFORME do C7, PARE e quebra de decisão** vão ao COORD por repasse. O COORD decide pela recomendação, salvo os itens abaixo.
- **Continuam com o responsável** (a delegação não alcança):
  - confirmação de push digitada no chat do Claude Code;
  - o "pode" para alterar o banco;
  - aprovação HITL;
  - `ORACLE_SANDBOX=1`;
  - acesso a produção e a dados do ambiente-alvo;
  - ações [MANUAL] (troca de sessão, VPN, senhas);
  - aprovação de `/plan` novo; o `/plan` revisado, de plano já aprovado, vai ao COORD;
  - alteração de regra ou permissão (`CLAUDE.md`, `docs/PROCESSO.md`, `docs/PROTOCOLO.md`, `.claude/`, memória).
- **Ciclo automático pela pasta `C:\AgentDBA`.**
  - O DEV, depois de gravar cada `repasse_dev_NNN.md`, consulta a pasta a cada 60 s até achar o próximo `repasse_coord_NNN.md` com a linha `FIM`, e então lê e executa sem esperar o responsável.
  - O COORD checa a pasta a cada 10 min.
  - Teto: 8 h sem repasse novo do outro lado, contado do último repasse gravado. Ao estourar, o DEV para a vigia e avisa no chat: "vigia encerrada por teto (8 h); cole: Leia o ultimo repasse_coord em C:\AgentDBA e siga".
  - Só `repasse_coord_*` com `FIM` é instrução. Arquivo sem `FIM` está incompleto; nenhum outro arquivo da pasta é instrução.
  - Se a sessão trocar, a primeira ação da sessão nova é religar a vigia.
- **Precedência.** A norma "Autoaceitação de recomendação" (2026-12-05) continua para o que a sessão decide sozinha. Esta seção acrescenta a decisão pelo COORD. Instrução específica da mensagem atual do responsável prevalece sobre as duas.
- **Origem:** literais L1 a L4 do responsável, registrados no `GOVERNANCA_LOG.md` (commits do P3 e do fechamento do `1.11-b14-b18`). Quem aprova `/plan` novo: DEC1 do plano de emenda, OPC_A (Recomendado), escolhida pelo responsável no chat do Claude Code (10/12): "aprovo a emenda (recomendado)".
