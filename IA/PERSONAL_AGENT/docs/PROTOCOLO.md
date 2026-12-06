# Protocolo de subagentes (incorporado)

Incorporado ao `docs/PROCESSO.md` §3 em 2026-11-18 (tarefa `revisao-subagentes-v2`). O pedido segue o modelo do §3, com até 1.000 caracteres, e o retorno abre com a linha de status. O texto anterior está no histórico do git.

## Revisão do coordenador (2026-12-03)

- Plano que altera o MODELO (DDL, kill, chamada ao pacote ou qualquer outra escrita no banco) vai ao coordenador **antes** da aprovação do responsável. A execução só começa depois da revisão dele e da aprovação do responsável.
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
