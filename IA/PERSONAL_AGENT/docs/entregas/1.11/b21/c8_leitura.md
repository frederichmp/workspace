# C8 leitura, 1.11-b21 P2 (verificador_leitura)

Modelo: claude-haiku-5-5. Disparo: 2026-12-11 19:11:39 (-03). HEAD esperado: 8848a8b. Baseline: 3890 passed, 32 skipped.

Resultado: FALHA (passo 3.6 em critério ambíguo; demais passos conferidos).

## Aceite da leitura
- mtime das saídas c8_final*: 19:21:52 (-03), posterior ao disparo. OK.
- HEAD da 3ª linha de c8_final.md: 8848a8b, igual ao `git rev-parse HEAD`. OK.

## Pytest
- Linha de resumo (c8_final_pytest.txt): 3890 passed, 32 skipped, 16 warnings in 607.52s (0:10:07).
- Baseline: 3890 passed, 32 skipped, 0 failed. OK.
- SKIPPED [32] com a razão "requer ambiente de sandbox autorizado (ORACLE_SANDBOX=1)". Esperado. OK.
- Duração 607.52 s / TIMEOUT_PYTEST 900 s = 67,5%. Abaixo de 75%, sem alerta.

## Passos do c8_final.md (conferidos contra o c8_final.md e o baseline)
- Passo 0 (perfil, c8_final_perfil.txt): "nenhum nome com prefixo proibido". OK.
- Passo 1 (git status): não confirmado. O arquivo tem 4178 linhas, todas `??`; 93 estão em docs/entregas/1.11/b21/. As outras 4085 são não rastreadas fora da tarefa, por exemplo docs/entregas/1.11/item1/abc/1_env.txt e docs/entregas/1.11/ensaio_geral_ajustes/r5_revisao_gemini.md. O pedido não traz a lista do "previsto", então não dá para confirmar o OK do disparo. Caminho a revisar pela sessão principal (L12).
- Passo 2 (pytest): OK, conferido acima.
- Passos 3.1, 3.2, 3.3, 3.5: nenhuma linha. OK.
- Passo 3.4 (load_dotenv): app.py:212 e src/main.py:80, override=False. OK.
- Passo 3.6 (credencial em print ou log): 1 linha, docs/entregas/revisao-subagentes-v2/medir_subagentes.py:58. O disparo marcou FALHA.
  - Critério ambíguo: docs/plans/1.11-b21.md:71 diz "3.6 só o da L48" (o acerto esperado é o hit da L48). docs/entregas/1.11/b21/c8_final.md:14 e a tabela do §5 dizem "nenhuma linha" (docs/PROCESSO.md:226 traz o grep). Não decidido aqui.
  - Conteúdo da linha 58: `print(... M tokens de entrada")`, o falso positivo "tokens" descrito em docs/PROCESSO.md:310 (L48). A linha 58 não é credencial. Número da linha do baseline da L48 não está registrado no plano.
- Passo 3.7 (registry/ e db/): vazio. OK.
- Passo 3.8 (.env versionado): nenhum. OK.

## Saídas lidas
- docs/entregas/1.11/b21/c8_final.md
- docs/entregas/1.11/b21/c8_final_pytest.txt
- docs/entregas/1.11/b21/c8_final_greps.txt
- docs/entregas/1.11/b21/c8_final_perfil.txt
- docs/entregas/1.11/b21/c8_final_git_status.txt
