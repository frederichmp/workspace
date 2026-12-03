# Veredito do ensaio geral (plano `1.11-ensaio-geral`, 2026-12-03, MODELO)

**Veredito: ensaio completo.** O `roteiro_janela.md` rodou inteiro, de 0–2 até o 9, com kill pelo agente. O rollback completo rodou na ordem 1 → 2 → 3, e o estado final é o v1. Nenhuma chamada ao pacote ficou sem explicação. Os desvios estão em `desvios.md`, os ajustes em `ajustes.md` e os tempos em `tempos.md`.

- **t0:** `2026-12-03 14:53:51.372984`, do `r1_janela/t0.sql`.
- **`inicio_janela`:** `2026-12-03 14:53:51.533898` (parte 2).
- **Fim da janela (■):** 14:54:40. ▶ → ■ levou **49 s**, contra o limite de 30 minutos.
- **Quem executou:** a sessão principal (claude-opus-5-5), por decisão do responsável. O responsável deu os "pode", as respostas do ponto de parada e a aprovação HITL do passo 9. Os textos literais estão no `GOVERNANCA_LOG.md`.

## Cobertura pedida

| # | Item | Resultado | Evidência |
|---|---|---|---|
| 1 | A: caso normal | `defs.sql` com 7 linhas da sessão STARTUP_DIAG | `r2_a_normal/` |
| 1 | A: conta errada (-20005) | A como STARTUPADMIN gerou um `defs.sql` vazio, e a B deu **ORA-20005**. A auditoria tinha 17 linhas antes e 17 depois | `r3_conta_errada/` |
| 2 | B: NAO no ponto de parada (-20003) | **ORA-20003**; auditoria 17 → 17 | `r4_nao/` |
| 2 | B: `ref.sql` antigo ou ausente (-20004) | No B integrado, um `ref.sql` antigo só leitura deu `SP2-0606` antes da chamada (17 → 17). No bloco isolado, o `ref.sql` antigo deu **ORA-20004** e o ausente saiu pelo `OSERROR` (desvio D8, decisão D2) | `r5_ref_antigo/`, `r5b_ref_isolado_antigo/`, `r5b_ref_isolado_ausente/` |
| 2 | B: SIM com chamada real | `p_status=ENCERRADA`. A janela A deu ORA-03113. A C mostrou a auditoria ENCERRADA, `campos_divergentes` nulo, a sessão ausente e a mesma `ref` (`61bf9672…`) | `r6_sim/` |
| 3 | C + passo 7 + 7c com t0; j7 salvo | O passo 7 teve 1 passed. A 7c deu `referencia = T0 (t0.sql)`, início igual ao t0 e a última tentativa de STARTUP_KILL ENCERRADA, com a sessão ausente. O `j7_conferencia_janela.txt` ficou salvo | `r1_janela/j7_*` |
| — | 3, 4–5, 6, 8 | O passo 3 rodou sem o aviso. Nos passos 4–5, S1 passou, `DBA_ERRORS` ficou vazio, VALID, 9 argumentos sem DEFAULT, grant e `DBA_SOURCE` com 2 e 4. O 6 deixou perfil e `settings.json` sem a variável e só os processos do passo 3. O 8 teve 21 passed e 1 skipped (teste só v1) | `r1_janela/` |
| — | 9 com kill pelo agente | Aviso HABILITADO na Web (15:05:04) e na CLI (15:05:27). Kill pela Web com HITL aprovado pelo responsável: INTENCAO e RESULTADO ENCERRADA com a mesma `ref` (`3214ccaa…`) e o mesmo hash; auditoria ENCERRADA; ORA-03113 no alvo | `r7_agente/` |
| 4 | Rollback completo (gate → conferência salva → script) | Passo 1: Web com o gate parada e subida de novo sem a variável, processos novos, perfil e `settings.json` sem a variável. Passo 2: `jr_conferencia_janela.txt` salvo com o t0. Passo 3: S1 passou, `DBA_ERRORS` vazio, VALID, 4 argumentos e grant. Durou **34 s**; com o ▶ → ■, são **83 s** contra 30 minutos | `r8_rollback/` |
| 5 | Estado final | PKG v1 VALID (LAST_DDL 15:18:41), 4 argumentos, 0 erros e grant STARTUP_KILL. Nenhum processo da CLI ou da Web, nenhuma janela A do ensaio e 0 sessões STARTUP_DIAG. `OPS_KILL_PKG_VERSAO` e `ORACLE_SANDBOX` ausentes em User, Machine e no shell. Pytest sem conexão: 1972 passed, 32 skipped (baseline) | `r8_rollback/e5_estado_final.txt`, `r8_rollback/e5_pytest.txt` |

## Tentativas registradas desde o t0 (`r7_agente/j9_conferencia_janela.txt`)

São 19 linhas de STARTUP_KILL:
- **4 ENCERRADA:** o passo 7, o teste de kill do passo 8, o r6 do B e o agente no passo 9;
- **15 recusas esperadas dos testes do passo 8:** 4 ALVO_DIVERGENTE, 6 ALVO_NAO_ENCONTRADO, 4 PARAM_INVALIDO e 1 USUARIO_PROTEGIDO.

Nenhuma linha vem de fora do ensaio.

## Decisão 1 do G5

O procedimento de classificação do "failed" está no plano (§5, D1). Ele não foi exercido, porque não houve `failed` nem `error`.
