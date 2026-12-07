# P2' do plano `1.11-b7`: entrada da Web com token por processo e checagem a cada rerun

> Sessão principal, claude-opus-5-5, em 2026-12-07, sobre `10677b4`. É o código do §2 (pontos de entrada), escrito só por Opus. O diff completo está em `diff_p2.diff`.
>
> Nível de evidência: [C] comprovado, [F] forte correlação, [X] contextual, [H] hipótese.

## O que mudou

| Arquivo | Mudança |
|---|---|
| `app.py` | Imports `hmac` e `re`. Bloco `entrada-web` logo depois do `# <<< carga-env` (leitura única do token sob lock próprio, em `vars(sys)["_personal_agent_entrada_web"]`). Bloco `checagem-entrada-web` logo depois do `st.set_page_config`. O carga-env, o HITL, o lock/TTL e o log de aprovação **não mudam** (PARE1). |
| `tools/preparar_entrada_web.ps1` | Novo lançador. O corpo roda num scriptblock `& { }`, para não vazar variáveis nem `$ErrorActionPreference` no dot-source. Começa limpando `$env:AGENTDBA_WEB_TOKEN`, grava o arquivo **antes** de definir a variável e imprime só o caminho. |
| `tests/_entrada_web.py` | Novo auxiliar dos harnesses: token, arquivo de entrada e troca de `streamlit.runtime.context._get_client_context`. |
| `tests/test_entrada_web.py` | 39 testes novos (38 + o do A1 da C7) (AppTest, subprocesso, lançador nos dois motores e AST da L1). |
| `tests/test_fluxo_web.py`, `tests/test_carga_env_entrada.py`, `tests/test_rag_offline.py` | **Troca de harness, declarada:** preparam a variável, o arquivo, Host e Origin de loopback e o `k` certo. **Nenhuma asserção antiga muda.** Asserções novas: `web_liberada` nos 2 testes Web da RAG. Campos novos no JSON do `_rodar`: `token_web_no_environ` e `token_web`. |

## Desvios do plano aprovado (para a C7 e o D009)

- **DEV1, a porta das origens vem do `Host` do handshake, não de `st.get_option("server.port")`.**
  - **Motivo [C]:** `tests/test_web_loopback.py::test_codigo_nao_sobrescreve_o_endereco` proíbe a constante `"server.port"` no `app.py`. Usar `st.get_option("server.port")` obrigaria a trocar uma asserção antiga, o que é PARE. Montar a string por partes para fugir do teste seria contornar a regra.
  - **Desenho:**
    - exige exatamente um `Host` e exatamente uma `Origin`;
    - o nome do `Host` tem de estar em `127.0.0.1`/`localhost` e a porta tem de ser só dígitos;
    - a `Origin` tem de ser `http://127.0.0.1:<porta do Host>` ou `http://localhost:<porta do Host>`.
  - **Por que equivale ao A8 [F]:**
    - o `Host` é definido pelo navegador a partir do destino real da conexão, e a página não o escolhe;
    - quem conecta em `127.0.0.1:8501` manda `Host: 127.0.0.1:8501`, então a porta é a efetiva do servidor;
    - a página hostil não forja a `Origin`;
    - processo local que forja os dois continua fora do modelo (§2 do plano).
  - **Prova [C]:**
    - `test_origens_acompanham_a_porta_efetiva` (8501 e 8599, os dois nomes);
    - o mutante `M_B7_PORTA_FIXA_8501` é DETECTADO;
    - o P1 registrou que o `Host` chega em `st.context.headers` (`p1/resultado.json`, `nomes_cabecalhos`).
  - **Redundância declarada:** como a `Origin` só é aceita com nome de loopback, a conferência do nome do `Host` é defesa extra. Um mutante que a remova é equivalente, e por isso não entrou na lista.
- **DEV2, harness da RAG:** o plano citava só o `montar_web` e o `_rodar`. Na variante Web, o `tests/test_rag_offline.py` também sobe o `app.py` por AppTest.
  - Sem adaptação, a asserção `all(... == sonda_vpn ...)` passaria vazia e a cobertura cairia em silêncio.
  - O harness foi adaptado e ganhou a asserção nova `web_liberada`.
  - O `LOCALAPPDATA` é trocado só no filho, em volta do `at.run()`, e restaurado antes da RAG.
- **DEV3, mutantes do `app.py` em cópia manual (L115):** o m0 do `controle_mutacao.py` saiu INVÁLIDO (`mut_app.md`, `mut_app_m0.txt`).
  - **Causa:** o `snapshot_logs_reais` do `montar_web` acusa os `auditoria_oracle.log`, que os `FileHandler` do `app.py` criam na cópia `git archive` (são ignorados pelo git).
  - **Saída:** a rodada válida é a `mut_app_manual.md`, em cópia manual com os logs vazios criados antes e a mesma regra de classificação.
  - Os mutantes do lançador e o da L1 rodaram no `controle_mutacao.py`, porque não usam o `montar_web`.

## L1 (C007), interpretador nunca pelo alias

- **Os três harnesses:**
  - o `montar_web` troca o `LOCALAPPDATA` só no processo do pytest, por monkeypatch, sem subprocesso;
  - o `_rodar` troca o `LOCALAPPDATA` do filho, que é `sys.executable`, pelo caminho completo;
  - o filho da RAG troca o `LOCALAPPDATA` dentro de si mesmo.
- **Teste do lançador:** o motor (`pwsh` também é alias do WindowsApps) sobe com o `LOCALAPPDATA` real. Só o corpo `-Command` o troca.
- **`test_l1_harness_nunca_chama_python_pelo_nome`:**
  - confere que o `sys.executable` não está em `WindowsApps`;
  - confere que nenhum subprocesso dos harnesses começa por `python`, `py` ou `pip`, e que nenhuma constante tem esses nomes;
  - o mutante `M_B7_L1_HARNESS_ALIAS` é DETECTADO. Rodou só o teste AST, por nodeid, e o `_rodar` mutado não foi executado.
- **[C] `reg query HKCU\Software\Python /s`** ficou igual antes e depois de todas as rodadas (foto no scratchpad).

## Verificação

| Prova | Resultado |
|---|---|
| `tests/test_entrada_web.py` | 39 passed |
| Harnesses: `test_fluxo_web.py` / `test_carga_env_entrada.py` / `test_rag_offline.py` | 35 / 49 / 14 passed, sem asserção trocada |
| Controle negativo (`controle_negativo.txt`) | 37 failed, 1 passed (L1, que é do harness) |
| Mutantes do lançador (`mut_lancador.md`) | 3/3 DETECTADA |
| Mutante da L1 (`mut_l1.md`) | 1/1 DETECTADA |
| Mutantes do `app.py` (`mut_app_manual.md`) | 20/20 DETECTADA, m0 OK (38 passed) |
| Sonda viva [C] (`viva/resultado.json`, `viva/sonda_p2.py`) | E1.4: a retomada hostil (mesma sessão) para. E1.5: a reconexão legítima (mesma sessão) segue autenticada. A Origin hostil com o `k` certo para. O token não aparece no stdout, no stderr nem no log. Controle negativo (`app.py` antigo): a retomada hostil vê o app |
| Hash da fiação (`hash_fiacao_antes.txt`) | só o `.claude/scheduled_tasks.lock` mudou desde o C8, e é o lock do agendamento das 04:00 desta sessão |

O bruto da sonda viva, com caminhos do usuário, está em `C:\AgentDBA\b7\p2\viva\`.

## Resposta à C7 (`conferencia_p2.md`, NÃO CONFORME por A1)

- **A1 (bloqueante, só teste): corrigido.**
  - Teste novo: `test_autenticacao_e_por_sessao_nao_por_processo`. A 2ª sessão do mesmo processo, sem `k`, para mesmo com uma sessão já autenticada e com Host/Origin de loopback; o log de aprovação e o lock ficam iguais; o reconciliador não roda. Controle positivo: com o próprio `k`, a 2ª sessão entra, e o reconciliador roda uma vez por sessão autenticada.
  - Mutante `M_B7_AUTENTICACAO_TAMBEM_POR_PROCESSO` (`mut_app_a1.json`, `mut_app_manual_a1.md`), em cópia manual pela L115: m0 com 39 passed; com o mutante, 1 failed e 38 passed, e **só o teste novo cai**. A lacuna existia, e o teste novo a fecha.
- **A2 (observação):** a sonda viva do E1.4 retoma a sessão com a Origin hostil, mas **sem** o `widget_states` do botão de aprovar. O clique está coberto só pelo AppTest (`test_e14_...`). Fica declarado aqui e no D009.
- **A3 (observação):** a suíte inteira está em `pytest_final.txt`, com os skipped comparados aos 32 do baseline e a razão da duração sobre o teto de 900 s (L114).
- **R1 (PENDENTE APROVAÇÃO do responsável):** uma exceção **antes** da checagem (`RuntimeError` do carga-env, erro de import) chega também à conexão recusada com o traceback, porque o `client.showErrorDetails` não está definido. Isso é anterior ao P2', e o carga-env é PARE1. Vai ao D009 com as opções: aceitar o risco ou abrir item próprio (por exemplo, `showErrorDetails` no `config.toml`).
- **R2:** entra no P4 (apagar o arquivo e o `$env` na parada; o F5 pede o arquivo).
- **R3 (baixo):** aceito. Só acontece com o id da sessão, que a página hostil não tem.
- **R4 (baixo): corrigido.** O teste AST da L1 também olha `check_call` e `system`.
- **Ajuste depois da 1ª suíte inteira:** 1 failed em `test_web_loopback.py::test_todo_comando_de_subida_traz_loopback_e_porta`. Um comentário novo do `app.py` citava o comando de subida pelo nome, e o teste AJ8 o lê como comando. O texto do comentário mudou ("antes do comando de subida da docstring"); o teste não mudou. Os mutantes não dependem dessa linha.
