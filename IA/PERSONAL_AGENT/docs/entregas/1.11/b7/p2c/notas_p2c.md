# P2''' do plano 1.11-b7: emenda E2'' (token do .env fora do ambiente)

Feito pela sessão principal (claude-opus-5-5) em 2026-12-08, sobre `7c9fe5d`. Decisão: C011, DEC1 "OPC_A (Recomendado)" (plano §9.1).

## O que mudou

- **`app.py`:** um `os.environ.pop("AGENTDBA_WEB_TOKEN", None)` logo depois do `# <<< carga-env`, fora do bloco. O carga-env ficou igual byte a byte (PARE1). Não há aviso no log (E2''.2: exigiria dois pontos).
- **`tests/test_entrada_web.py`:** o teste novo `test_e2b_token_do_env_fica_fora_do_ambiente_e_nao_derruba_a_entrada` (E2''.3). Ele usa um `.env` fictício com um `AGENTDBA_WEB_TOKEN` estático de formato válido, 2 sessões e 2 runs.
  - As duas sessões entram nos dois runs. A 2ª abre depois de a carga pôr o valor no ambiente, e isso prova que não há DoS (E2''.1 a).
  - A asserção `(token_web_no_environ, token_web_no_filho) == (False, "False")`.
  - O valor não aparece no stdout, no stderr nem no log.
- **`tests/test_carga_env_entrada.py`, harness com mudança declarada:** `_rodar(..., checar_filho=False)`. Ligado, o filho abre no fim um neto com `sys.executable` (L1) e o ambiente herdado. O neto responde só o booleano, nunca o valor.
- **`docs/plans/1.11-b7.md`:** §9.1.

## Provas

| Item | Resultado | Arquivo |
|---|---|---|
| E2''.1 (a) e (b), antes do código | [C]: sem troca de token e sem DoS; só app.py e src/main.py leem o .env, no carga-env; o app não cria filho | `prova_e2b1.md` |
| Controle negativo (app.py de `7c9fe5d`) | 1 failed: `(True, 'True') == (False, 'False')` | `controle_negativo.txt` |
| Mutante "pop removido" | m0 OK (45 passed); DETECTADA, com `(True, 'True')` | `mut_app.md` |
| C7 do `seguranca` | CONFORME; O1 aplicado; R1 residual | `conferencia_p2c.md` |
| Hash da fiação antes e depois da C7 | igual | `hash_fiacao_antes_c7.txt`, `hash_fiacao_depois_c7.txt` |
| Suíte inteira | 2135 passed (o novo baseline mais 1), 32 skipped, 0 failed, 464,41 s | `pytest_p2c.txt` |
| Greps do PROCESSO §5 | iguais aos do P2'' | `greps.txt` |

**Ordem declarada:**
- A 1ª suíte começou antes do O1 e foi interrompida, junto com o processo do pytest. A suíte de `pytest_p2c.txt` roda com o texto final.
- O controle negativo e o mutante foram refeitos depois do O1.

## Para o coordenador

- **R1 da C7, residual para o fechamento:** uma carga do `.env` que falha depois de escrever parte do ambiente sai antes do `pop`. Impacto baixo; fechar isso exigiria mexer no carga-env (PARE1).
- **[I]:** a CLI também põe no ambiente um `AGENTDBA_WEB_TOKEN` vindo do `.env`. Isso já existia antes do B7, e a CLI não usa a variável.
- **(2b) da C7:** o guarda (R2) barrou o grep de leitores do .env feito pelo agente, que não o contornou. Esse [C] é da sessão principal, em `prova_e2b1.md`.
