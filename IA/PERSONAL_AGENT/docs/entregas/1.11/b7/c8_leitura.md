# C8 leitura (1.11-b7, P6)

Modelo: claude-haiku-5-5. Papel: leitura. Disparo: 2026-12-09 12:58:47 -0300 (rótulo c8_final).

Status: OK pelo critério do plano (todos OK, salvo o 3.6). O script registrou FALHA só no 3.6, que é a exceção prevista em docs/plans/1.11-b7.md §4 (P6).

## Checagens de procedimento
- mtime das saídas c8_final*: 13:05:08, posterior ao disparo (12:58:47). OK.
- HEAD da 3ª linha de c8_final.md: 9b94168; git rev-parse HEAD: 9b941688e32c9511d02a2d85ba1c74f9cf0c971d. Confere. OK.

## Pytest
- Resumo (c8_final_pytest.txt, linha 52): 2158 passed, 32 skipped, 16 warnings in 378.47s (0:06:18). 0 failed.
- Skipped 32 = esperado 32; motivo: ORACLE_SANDBOX ausente no shell. OK.
- Duração: 378,47 s. TIMEOUT_PYTEST = 900 s (tools/verificacao_padrao.py:41). Razão: 42,1%. Abaixo de 75% (675 s): sem alerta.
- Durações anteriores citadas pelo plano (docs/plans/1.11-b7.md:268): 609,83 s (67,8% do teto) e 380,35 s (42,3% do teto). Esta rodada: 378,47 s.

## Passos do script (c8_final.md)
| Passo | Checagem | Status |
|---|---|---|
| 0 | perfil do Windows | OK |
| 1 | git status | OK |
| 2 | pytest sem conexão | OK |
| 3.1 | conta Oracle legada | OK |
| 3.2 | SQL de sessão no Python | OK |
| 3.3 | recarga do .env | OK |
| 3.5 | código que liga o sandbox | OK |
| 3.6 | credencial em print ou log | FALHA (1 linha: docs/entregas/revisao-subagentes-v2/medir_subagentes.py:58; arquivo versionado) |
| 3.4 | load_dotenv override=False (app.py:207, src/main.py:75) | OK |
| 3.7 | registry/ e db/ | OK |
| 3.8 | .env versionado | OK |

## Checagens próprias do plano
Não rodadas nesta leitura: o pedido não listou checagens extras além das saídas c8_final*. O plano (§4, P6) pede só "C8 em duas delegações, todos OK salvo 3.6, durações reportadas", coberto acima.

## Observações
- O 3.6 aponta para um arquivo de docs/entregas, fora de tests/, src/ e raiz (L12 não se aplica como caminho fora do previsto). Não li o conteúdo do arquivo.
- A referência "L48" do pedido não foi confirmada em docs/PROCESSO.md nas linhas lidas (44-52). O critério foi aplicado como o pedido e o plano o descrevem.

## Saídas lidas
- docs/entregas/1.11/b7/c8_final.md
- docs/entregas/1.11/b7/c8_final_perfil.txt
- docs/entregas/1.11/b7/c8_final_git_status.txt
- docs/entregas/1.11/b7/c8_final_greps.txt
- docs/entregas/1.11/b7/c8_final_pytest.txt
