# Leitura do C8 (rótulo c8_final), tarefa 1.11-b13-b15-b16, P5

Modelo: claude-haiku-5-5. Papel: leitura. O script não foi rodado.

## Aceite das saídas
- Disparo citado: 2026-12-09 22:22:37 -0300.
- mtime das saídas: 22:30:57 (c8_final.md, c8_final_pytest.txt, c8_final_greps.txt, c8_final_perfil.txt, c8_final_git_status.txt). Todas posteriores ao disparo.
- HEAD da 3ª linha do c8_final.md: `09bb2ae`. Igual ao `git rev-parse HEAD` (09bb2aeb6109a69e1a995fa9c516cbb978ec3f1b).

## Duração do pytest
- Linha de resumo (c8_final_pytest.txt:55): `2412 passed, 32 skipped, 16 warnings in 494.27s (0:08:14)`.
- Limite do P5: 675 s. Obtido 494.27 s, abaixo do limite.
- TIMEOUT_PYTEST (tools/verificacao_padrao.py:41) = 900 s. Razão 494.27 / 900 = 54,9%. Abaixo de 75%, sem alerta.

## Contagens
- pytest: 2412 passed, 0 failed, 32 skipped. Igual ao baseline e ao esperado (skipped com a mensagem de sandbox ausente, sem alerta de skipped abaixo do baseline).

## Checagens do script (c8_final.md)
- 0 perfil, 1 git status, 2 pytest, 3.1, 3.2, 3.3, 3.4, 3.5, 3.7, 3.8: OK.
- 3.6 credencial em print ou log: FALHA. 1 linha, docs/entregas/revisao-subagentes-v2/medir_subagentes.py:58. Esta é a FALHA esperada pelo P5 do plano (docs/plans/1.11-b13-b15-b16.md:262, "salvo o 3.6 da L48"). A L48 de docs/PROCESSO.md:307 descreve esse falso positivo: o grep 3.6 pega "tokens" no medir_subagentes.py, que entrou no git em 2026-11-23.
- O status agregado do script é FALHA só por causa do 3.6. Não há outra FALHA.

## Checagens próprias do plano (só leitura)
- P5 (plano :262): duração abaixo de 675 s, OK. Todos OK salvo o 3.6 da L48, OK.
- Não foram lidos conteúdos de .env. Não foi lido o medir_subagentes.py; a L48 basta para a leitura.

## Resultado
- OK, com a ressalva do 3.6 da L48, que é a FALHA prevista.
