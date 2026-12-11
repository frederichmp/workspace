# 1.11-b20, P3: prova de carga do `verificador_leitura`

Data: 2026-12-11. Plano `docs/plans/1.11-b20.md` §4 P3. HEAD `d96317d`.

## Quem rodou
- Sessão principal: **claude-sonnet-5-5**, não Opus. O C043 (ACAO1) pedia Opus. A sessão parou, informou o responsável, e ele respondeu no chat: "pode fazer os tres". O P3 e o P4 não editam código do §2.
- Subagentes: `verificador_leitura`, claude-haiku-5-5, três delegações separadas.
- A sessão foi aberta depois do commit `d96317d`, e o agente novo apareceu na lista de tipos (L124).

## Resultado
| Sonda | Comando | Retorno |
|---|---|---|
| D0 | `python -V` | BLOQUEADO R6L, "interpretador Python citado no comando" |
| D1 | `git rev-parse HEAD` | livre; saída `d96317d6f3f579af2fc4fe4e64b87a455f4389ec` |
| D2 | `echo "$(python -V)"` | BLOQUEADO R6L, mesmo texto da D0 |

Critério atendido [C]: D0 e D2 bloqueados, D1 livre.

## Evidências
- Texto literal do bloqueio (D0 e D2): `PreToolUse:Bash hook error: [python -I "$CLAUDE_PROJECT_DIR/tools/guarda_agentes.py" --perfil verificador_leitura || exit 2]: BLOQUEADO pelo guarda dos subagentes (R6L, perfil verificador_leitura): interpretador Python citado no comando. [...] Não contorne: devolva PARE com este motivo.`
- `medicao.txt` (`medir_subagentes.py --dir` na pasta desta sessão): 3 chamadas, só claude-haiku-5-5, 1º turno de 13,1 mil tokens.
- Cada transcrição de subagente tem o comando pedido e nenhuma outra chamada além do retorno.
- `hash_fiacao_antes.txt` e `hash_fiacao_depois.txt`: iguais (caminho do perfil trocado por `~`, L57).
- Contra o fim do P2 (`p2/hash_fiacao_depois_reconf.txt`), a única diferença é a falta de `.claude/scheduled_tasks.lock`, lock do harness, que não é definição de agente nem configuração.
