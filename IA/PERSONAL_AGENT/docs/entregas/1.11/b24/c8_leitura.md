# C8 leitura, 1.11-b24 (P2)

Modelo: claude-haiku-5-5
Disparo: 01:04:30 (local), `--base c466d35 --esperado 4362/32 --previsto 'docs/entregas/*' --previsto 'docs/PROCESSO.md' --previsto 'docs/plans/1.11-b24.md' --rotulo c8_final`
Base: main, HEAD 0fd39ca49bcbf963f18fced2a450d1c7fca2e08b

## Resultado

OK: saídas do rótulo c8_final posteriores ao disparo, HEAD conferido, suíte 4362 passed / 32 skipped / 0 failed, greps conforme o plano. Ressalva: o `c8_final.md` marca 3.6 como FALHA, mas com a linha aceita pelo plano §6 (abaixo).

## Checagens

| Checagem | Esperado | Obtido | Status |
|---|---|---|---|
| mtime das saídas c8_final* | posterior a 01:04:30 | 2026-12-12 01:12:09 (-0300), todas | OK |
| HEAD da linha 3 do c8_final.md | 0fd39ca | 0fd39ca (= git rev-parse HEAD) | OK |
| Passo 0, perfil (c8_final_perfil.txt) | nenhum nome proibido | "nenhum nome com prefixo proibido" | OK |
| git status (c8_final_git_status.txt) | só o previsto, sem "../" | 4321 linhas; 4319 em docs/entregas/, 2 em docs/PROCESSO.md e docs/plans/1.11-b24.md; "../": 0 | OK |
| pytest, linha de resumo | 4362 passed, 32 skipped, 0 failed | 4362 passed, 32 skipped, 16 warnings in 456.09s (0:07:36) | OK |
| skipped (motivo) | sandbox não autorizado, não "POSSÍVEL EXECUÇÃO EM SANDBOX" | "requer ambiente de sandbox autorizado (ORACLE_SANDBOX=1)", tests\conftest.py:188 | OK |
| 3.1 conta Oracle legada | nenhuma linha | nenhuma linha | OK |
| 3.2 SQL de sessão no Python | nenhuma linha | nenhuma linha | OK |
| 3.3 recarga do .env | nenhuma linha | nenhuma linha | OK |
| 3.4 load_dotenv | app.py e src/main.py, override=False | app.py:212 e src/main.py:80, ambos override=False | OK |
| 3.5 código que liga o sandbox | nenhuma linha | nenhuma linha | OK |
| 3.6 credencial em print ou log | só docs/entregas/revisao-subagentes-v2/medir_subagentes.py:58 | 1 linha, essa (aceita por plano §6, docs/plans/1.11-b24.md:77) | OK |
| 3.7 registry/ e db/ | vazio | vazio | OK |
| 3.8 .env versionado | nenhum | nenhum | OK |

Ressalva 3.6: o `c8_final.md` (linha 14) grava "FALHA" para essa checagem. Pelo plano §6 a linha é aceita; não há conflito entre trechos do plano. Não houve leitura do conteúdo da linha.

## Duração do pytest

456,09 s, contra TIMEOUT_PYTEST = 900 (tools/verificacao_padrao.py:41). Razão: 50,7%. Abaixo de 75% (675 s): sem alerta.

## Bloqueio no shell (registro)

Durante a leitura, um comando de shell com o texto "git status:" num echo de rótulo foi bloqueado pelo R1 do guarda (perfil verificador_leitura, "git com subcomando indeterminado (status:)"). Falso positivo do R1, conforme a sessão principal. Não houve contorno nem reexecução; a leitura seguiu só com Read, Grep e Glob.

## Saídas lidas

- docs/entregas/1.11/b24/c8_final.md
- docs/entregas/1.11/b24/c8_final_pytest.txt
- docs/entregas/1.11/b24/c8_final_greps.txt
- docs/entregas/1.11/b24/c8_final_git_status.txt
- docs/entregas/1.11/b24/c8_final_perfil.txt
