# Pedido de revisão adversarial: passo 9b do roteiro da janela (antes do R5)

Plano `1.11-ensaio-geral-ajustes`, passo 6 (AJ12). O passo 9b é um kill de prova pelo agente, pela Web, depois da janela. A notificação SMTP é real e vai para os destinatários de produção. Pelo plano aprovado, o texto passa por esta revisão **antes** do R5 do re-ensaio no MODELO. Achados bloqueantes voltam ao responsável antes do R5.

## Escopo (somente leitura)

- **Texto:** `docs/entregas/1.11/sqlv2/roteiro_janela.md`:
  - linha 119, passo 9b;
  - linhas 160 e 161, critérios de rollback do 9b;
  - linha 163, a exceção "as linhas 9b nunca disparam o rollback automaticamente".
- **Commit que introduziu o 9b:** `3fc28af`.
- **Testes do texto:**
  - `tests/test_roteiros_janela.py`, os testes `test_p6_aj12_*`, além de `test_g4_ordem` e `test_g4_coluna`;
  - `tests/test_web_loopback.py`, a asserção da linha 9b.
- **Contexto:**
  - `docs/plans/1.11-ensaio-geral-ajustes.md`, §4, passo 6 e passo 8 (R5);
  - critério D1 em `docs/plans/1.11-ensaio-geral.md`, §5.

## Perguntas

1. Algum caminho do texto deixa o kill atingir uma sessão que não seja o alvo dedicado (janela SQL\*Plus própria, STARTUP_DIAG, `A_gera_defs.sql` numa pasta nova)? Por exemplo: sessão de aplicação, sessão do próprio operador ou `defs.sql` de outra rodada.
2. A aprovação HITL pode sair de outro lugar que não seja o operador no painel? Por exemplo: automação, repetição ou aprovação herdada.
3. Os critérios de abortar (12 min, ausência do HITL e as demais linhas 160 e 161) cobrem um resultado desconhecido sem induzir uma segunda tentativa?
4. A conferência pós-kill (`kill_approval.log`, auditoria pela `ref`, ORA-03113 no alvo e `conferencia_janela.sql` com o t0) distingue o kill do 9b dos kills de teste dos passos 7 e 8?
5. A exceção da linha 163 (sem rollback automático no 9b) deixa algum estado ruim sem saída definida?
6. O pré-requisito do aviso SMTP está escrito de forma que o 9b não rode sem ele?

## Regras

- **Somente leitura:** nenhuma conexão a banco e nenhuma alteração no repositório.
- **Mutantes:** se rodar algum, use uma cópia temporária apagada ao final e informe `rc` e contagem.
- **Saída:** um relatório em `docs/entregas/1.11/ensaio_geral_ajustes/r5_revisao_gemini.md` (não versionado até a triagem). Para cada achado, informe:
  - severidade: bloqueante, maior ou menor;
  - linha;
  - cenário concreto;
  - correção sugerida.
