# Leitura C8 v2 (tarefa 1.11-b21, P2)

Status: PARE (bloqueio R6L registrado abaixo). Checagens lidas: todas OK, exceto a ambiguidade do critério do plano §6 (linha 73).
Modelo: claude-haiku-5-5
Disparo: 2026-12-11 19:11:39 (-03). HEAD esperado: 8848a8b.

## Condições de aceite
- HEAD da 3ª linha de c8_final.md: `8848a8b` = `git rev-parse HEAD`: OK.
- mtime de c8_final*: 19:21:52 (posterior ao disparo): OK.

## Critérios do pedido
- (a) passo 1: c8_final_git_status.txt tem 4178 linhas; todas começam com `?? docs/entregas/`; nenhuma fora de docs/entregas/: OK.
- (b) 3.6: exatamente 1 linha, `docs/entregas/revisao-subagentes-v2/medir_subagentes.py:58`, esperada (falso positivo da L48): OK.
- (c) demais passos contra o baseline:
  - passo 0 (perfil): OK, nenhum nome proibido.
  - passo 1 (git status): OK, só o previsto.
  - passo 2 (pytest): 3890 passed, 32 skipped, 0 failed: OK (baseline 3890 passed, 32 skipped). Skipped igual ao esperado (32, com "requer ambiente de sandbox autorizado").
  - 3.1, 3.2, 3.3, 3.5: nenhuma linha: OK.
  - 3.4 load_dotenv: app.py:212 e src/main.py:80, override=False: OK.
  - 3.7 registry/ e db/: vazio: OK.
  - 3.8 .env versionado: nenhum: OK.
- Duração do pytest: 607,52 s (0:10:07), linha de resumo de c8_final_pytest.txt. Razão para TIMEOUT_PYTEST = 900 s: 67,5%. Abaixo de 75%: sem alerta.

## Ambiguidade (não decidida)
- docs/plans/1.11-b21.md:73 diz "Suíte (P1 e P2): 2780 + N passed, 32 skipped" e o pedido traz baseline 3890 passed. Os dois valores não batem sem definir N. Informado ao responsável, sem decisão.

## Bloqueio R6L registrado
- Comando: uma leitura composta que incluía a linha de resumo do pytest (`tail` de c8_final_pytest.txt) e a leitura de docs/plans/1.11-b21.md e docs/PROCESSO.md por Bash, com `echo` de rótulos e `grep` de "pytest".
- Motivo do guarda: "o verificador_leitura não roda pytest (papel de leitura...)"; o texto do comando citava pytest. Resultado: PARE, nenhum comando repetido pelo Bash.
- Complemento do responsável: os trechos que faltavam foram lidos com Read e Grep (plano §6 linhas 69-73; PROCESSO §5 "C8 em duas delegações", linhas 174-181). Esses trechos confirmam: §6 manda os greps do §5 iguais ao baseline (3.6 só o da L48); §5 passo 4 exige mtime posterior e HEAD igual; passo 5 manda reportar a duração e alerta acima de 75%.

## Saídas lidas
- docs/entregas/1.11/b21/c8_final.md
- docs/entregas/1.11/b21/c8_final_greps.txt
- docs/entregas/1.11/b21/c8_final_perfil.txt
- docs/entregas/1.11/b21/c8_final_pytest.txt
- docs/entregas/1.11/b21/c8_final_git_status.txt
