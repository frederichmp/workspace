# Leitura C8 (2ª delegação) — 1.11-b14-b18, P5

Modelo: claude-haiku-5-5
Disparo: 2026-12-10 14:49:19 -0300
HEAD: 2dea912f961f3d33f4d8d23117b1cc5bae622cec (3ª linha do c8_final2.md: `2dea912`, confere)

Resultado: FALHA (3.6, por status já gravado em c8_final2.md; nenhuma checagem refeita)

Aceite de mtime: as cinco saídas têm mtime 2026-12-10 14:56:40, posterior ao disparo.

Status por passo (copiado de c8_final2.md):

| Passo | Status |
|---|---|
| 0 | OK |
| 1 | OK |
| 2 | OK |
| 3.1 | OK |
| 3.2 | OK |
| 3.3 | OK |
| 3.5 | OK |
| 3.6 | FALHA: 1 linha, 1ª em docs/entregas/revisao-subagentes-v2/medir_subagentes.py:58 |
| 3.4 | OK |
| 3.7 | OK |
| 3.8 | OK |

Pytest (c8_final2_pytest.txt, linha 56): 2419 passed, 32 skipped, 0 failed, 16 warnings em 437.16 s (0:07:17).
Esperado: 2419 passed, 32 skipped. Skipped: 32 (conftest.py:188, sem ORACLE_SANDBOX).
Duração: 437.16 s. Limite 900 s (conforme pedido): razão 48,6%, abaixo de 75% (675 s). Sem alerta.
Observação: o limite de 900 s foi tirado do pedido; não conferi contra TIMEOUT_PYTEST em tools/verificacao_padrao.py, fora da lista de arquivos permitidos.

Checagens próprias do plano: não feitas nesta leitura (a lista de arquivos permitidos do pedido não inclui docs/plans/1.11-b14-b18.md nem a seção Verificação).

Saídas lidas: docs/entregas/1.11/b14_b18/c8_final2.md, c8_final2_pytest.txt. Demais (c8_final2_greps.txt, c8_final2_perfil.txt, c8_final2_git_status.txt) só mtime e status, conforme o c8_final2.md.
