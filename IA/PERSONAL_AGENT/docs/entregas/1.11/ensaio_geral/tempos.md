# Tempos do ensaio geral (plano `1.11-ensaio-geral`, 2026-12-03, MODELO)

As horas são locais (-03:00), tiradas com `Get-Date -Format o` no início e no fim de cada passo. O `inicio_janela` vem da parte 2 e o t0 do `t0.sql`.

## Janela (E1, pasta `r1_janela`)

| Passo | Início | Fim | Duração | Observação |
|---|---|---|---|---|
| pré (porta, sha256, variáveis) | 13:47:05 | 13:47:06 | 1 s | |
| 0–2 (parte 1, passos 0 e 1, colunas e comparação do backup) | 13:47:21 | 13:47:42 | 21 s | o SQL levou 9 s |
| — parada humana | 13:48:06 | 14:33:36 | 45 min 30 s | inclui a instalação do Ollama (desvio D2) |
| 3 (CLI e Web sem o gate) | 14:47:32 | 14:53:31 | 6 min | a CLI levou 341 s: LLM em CPU (D4) |
| ▶ (t0 e parte 2) + 4–5 | 14:53:50 | 14:53:52 | 2 s | t0 = 14:53:51.372984; `inicio_janela` = 14:53:51.533898; `FIM_PARTE2` = 14:53:52.514227 |
| 6 | 14:54:19 | 14:54:20 | 1 s | |
| 7 | 14:54:20 | 14:54:30 | 10 s | pytest com 1 passed em 3,07 s |
| 7c | 14:54:39 | 14:54:40 | 1 s | |
| ■ fim da janela | | 14:54:40 | | |
| **▶ → ■** | **14:53:51** | **14:54:40** | **49 s** | limite de 30 min |
| 8 | 14:54:52 | 14:55:26 | 34 s | pytest em 30,5 s |

## Fechamento manual A/B/C (E2)

| Rodada | Início | Fim | Duração |
|---|---|---|---|
| abertura das 5 janelas A (r2 a r6) | 14:56:05 | 14:56:17 | cerca de 12 s |
| r3, conta errada (B) | 14:56:29 | 14:56:30 | 1 s |
| r5b, bloco isolado (2 casos) | 14:56:47 | 14:56:49 | 2 s |
| espera da resposta humana do ponto de parada | 14:57:03 | 15:03:55 | cerca de 7 min |
| r4, NAO | 15:03:55 | 15:03:56 | 1 s |
| r5, SIM com `ref.sql` antigo | 15:03:59 | 15:04:00 | 1 s |
| r6, SIM (B, A e C) | 15:04:15 | 15:04:22 | 7 s; a chamada do B levou 1 s |

## Passo 9 com kill pelo agente (E3)

| Evento | Hora |
|---|---|
| CLI e Web do passo 3 paradas e Web com o gate | 15:04:53 |
| aviso HABILITADO da Web e da CLI (log) | 15:05:04 e 15:05:27 |
| CLI parada para liberar o Ollama (D4) | 15:12 |
| despacho de `matar_sessao_oracle` | 15:14:40 |
| INTENCAO e RESULTADO no `kill_approval.log` | 15:15:06 e 15:15:07 |
| notificação SMTP | 15:15:12 |
| conferência desde o t0 salva | 15:16:32 |
| **total do passo 9** | **11 min 39 s**, quase todo de espera do LLM |

## Rollback (E4, pasta `r8_rollback`)

| Passo do rollback | Início | Fim | Duração |
|---|---|---|---|
| 1, gate desligado e conferido (inclui a subida da Web sem a variável) | 15:18:08 | 15:18:24 | 16 s |
| 2, conferência salva | 15:18:39 | 15:18:40 | 1 s |
| 3, `rollback_ops_kill_v1.sql` com as conferências | 15:18:40 | 15:18:42 | 2 s |
| **1 → 3** | **15:18:08** | **15:18:42** | **34 s** |

**Pior caso medido (▶ → ■ + rollback inteiro):** 49 s + 34 s = **83 s**, contra o limite de 30 minutos. Se o passo 7 falhar no fim do prazo, o rollback cabe com folga: ele leva menos de 1 minuto e não depende do LLM.

## Estado final (E5)

| Evento | Início | Fim | Duração |
|---|---|---|---|
| app parada e consultas | 15:18:57 | 15:19:02 | 5 s |
| pytest sem conexão (1972 passed, 32 skipped) | cerca de 15:19:12 (fim menos os 561,84 s do pytest) | 15:28:34 | 9 min 21 s |

O fim da abertura das janelas A (14:56:17) também é aproximado: são 12 s de espera depois do início.
