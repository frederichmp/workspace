# Leitura do C8 (1.11-b22-b23, P2)

Modelo: claude-haiku-5-5
Disparo: 22:35:30 (local), rótulo c8_final, base 2a4cfb3, esperado 4187/32
HEAD: 20aad5632e56ced598b6af6c089002fde188b8e9 (= HEAD da 3ª linha do c8_final.md, `20aad56`)

## Resultado
OK. Mtimes de c8_final*: 22:43:42 (posteriores ao disparo). HEAD conferido. Saídas do rótulo presentes (c8_final.md, _perfil, _git_status, _greps, _pytest).

## Pytest
4187 passed, 32 skipped, 0 failed, 16 warnings em 489.69s (0:08:09). Fonte: c8_final_pytest.txt (última linha).
Razão sobre TIMEOUT_PYTEST (900 s, tools/verificacao_padrao.py:41): 489.69 / 900 = 54,4%. Abaixo de 75%, sem alerta.
Skipped: 32, motivo "requer ambiente de sandbox autorizado (ORACLE_SANDBOX=1)" (esperado; não é POSSÍVEL EXECUÇÃO EM SANDBOX).

## Checagens do passo 0 e do git
- Passo 0 (c8_final_perfil.txt): nenhum nome com prefixo proibido. OK.
- git status (c8_final_git_status.txt): 4300 linhas; 4299 "?? docs/entregas/..." e 1 " M docs/PROCESSO.md". Nenhuma linha "../". Só o previsto. OK.
- Arquivo de apoio gerado para esta leitura: docs/entregas/1.11/b22_b23/leitura_git_status.txt (filtro do git status).

## Greps (c8_final_greps.txt)
- 3.1, 3.2, 3.3, 3.5: nenhuma linha. OK.
- 3.6: 1 linha, docs/entregas/revisao-subagentes-v2/medir_subagentes.py:58 (aceito, plano §6 / L48). OK.
- 3.4: app.py:212 e src/main.py:80, override=False. OK.
- 3.7 (registry/ e db/): vazio. OK.
- 3.8 (.env versionado): nenhum. OK.

## Demais
Checagens do .md (sem FALHA além do 3.6 aceito): 9 checagens OK.
