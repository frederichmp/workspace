# Protocolo de subagentes (incorporado)

Incorporado ao `docs/PROCESSO.md` §3 em 2026-11-18 (tarefa `revisao-subagentes-v2`). O pedido segue o modelo do §3, com até 1.000 caracteres, e o retorno abre com a linha de status. O texto anterior está no histórico do git.

## Revisão do coordenador (2026-12-03)

- Plano que altera o MODELO (DDL, kill, chamada ao pacote ou qualquer outra escrita no banco) vai ao coordenador **antes** da aprovação do responsável. A execução só começa depois da revisão dele e da aprovação do responsável.
- Os demais planos, o coordenador revisa **depois** da execução.
- O retorno ao coordenador leva o plano, ou o diff entre revisões, sem executar nada.
- Origem: decisão do coordenador no pedido do plano `1.11-ensaio-geral-ajustes` (texto literal no `GOVERNANCA_LOG.md`, 2026-12-03).
