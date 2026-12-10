# C8 leitura (1.11-b14-b18, P5)

Papel: leitura. Disparo em 2026-12-10 14:26:28 -0300. Saídas lidas: `docs/entregas/1.11/b14_b18/c8_final*`, mtime 2026-12-10 14:34:13 (posterior ao disparo).

HEAD: `9a829d997e88acfcce47fdc64bb3448189a82b7f`; 3ª linha de `c8_final.md` (`9a829d9`) confere. Aceito.

## Pytest
- Linha de resumo: `2419 passed, 32 skipped, 16 warnings in 457.77s (0:07:37)`. Esperado 2419 passed e 32 skipped: OK. 0 failed.
- Skipped: 32, motivo `ORACLE_SANDBOX=1` ausente (esperado).
- Duração 457,77 s = 50,9% de `TIMEOUT_PYTEST` (900 s, `tools/verificacao_padrao.py:41`). Abaixo de 75%: sem alerta.
- Limite do P5 (675 s): 457,77 s, dentro do limite.

## Checagens do script (`c8_final.md`)
| Passo | Checagem | Status do script | Leitura |
|---|---|---|---|
| 0 | perfil | OK | OK |
| 1 | git status | OK | OK (status do script; arquivo de 300 KB não lido linha a linha) |
| 2 | pytest | OK | OK |
| 3.1 | conta Oracle legada | OK | OK |
| 3.2 | SQL de sessão | OK | OK |
| 3.3 | recarga do .env | OK | OK |
| 3.5 | liga sandbox | OK | OK |
| 3.6 | credencial em print/log | FALHA | esperado (L48): `docs/entregas/revisao-subagentes-v2/medir_subagentes.py:58` |
| 3.4 | load_dotenv | FALHA | NÃO ESPERADO (ver abaixo) |
| 3.7 | registry/ e db/ | OK | OK |
| 3.8 | .env versionado | OK | OK |

### 3.4 (FALHA não esperada)
- Obtido pelo script: `esperado app.py e src/main.py; obtido ['app.py', 'app.py', 'src/main.py', 'src/main.py']`.
- Linhas do grep (`c8_final_greps.txt`): `app.py:161` (comentário), `app.py:212` (chamada), `src/main.py:30` (comentário), `src/main.py:80` (chamada). Todas contêm `override=False`.
- Causa provável: `tools/verificacao_padrao.py:210` monta `arquivos` a partir de cada linha do grep, não de cada arquivo distinto; com comentários e duas ocorrências por arquivo, a comparação com `["app.py", "src/main.py"]` (linha 211) falha mesmo com o conteúdo correto.
- O critério do plano (`docs/plans/1.11-b14-b18.md:267`, "todos OK, salvo o 3.6 da L48") não prevê essa FALHA. Não decidi se é falso positivo do classificador: fica para a sessão principal.

## Resumo
- Demais checagens OK.
- Status da leitura: FALHA, por causa do 3.4 não esperado.
- Sem NÃO VERIFICADO: data, HEAD e mtime conferem.
