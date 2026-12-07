# C7 do P2' do plano `1.11-b7`: entrada da Web com token por processo e checagem a cada rerun

> Agente `seguranca`, claude-opus-5-5, 2026-12-07. Base `main` em `10677b4`, com o diff não commitado.
> Leitura do plano: §3 P2/P3 (linhas 131 a 220) e §7 E1 (308 a 337). Escopo: `diff_p2.diff`, `notas_p2.md`, mutantes, controle negativo e `viva/`.
> Marcas: **[C]** conferido agora (arquivo:linha, saída de comando desta sessão), **[E]** evidência fornecida (arquivo de entrega, que não reexecutei), **[I]** inferência.
> Não conectei ao Oracle e não rodei pytest. Um comando meu (um `grep -r` sobre o `.venv`) foi barrado pelo guarda (R2). Não o contornei pelo shell: segui pela ferramenta Grep/Glob, a alternativa que o próprio guarda indica.

## Status: **NÃO CONFORME** (1 achado bloqueante, só de teste; o código de produção está aprovado como está)

---

## 0. Integridade do que foi conferido

- [C] `git diff -- app.py` é idêntico ao trecho do `app.py` em `diff_p2.diff`. Os três arquivos novos (`tools/preparar_entrada_web.ps1`, `tests/_entrada_web.py`, `tests/test_entrada_web.py`) e os três testes alterados batem byte a byte com a entrega, sem contar o CR.
- [C] `git diff --stat`: `app.py` +113/-0. Nos testes, são 3 linhas removidas: em `test_carga_env_entrada.py`, o `ats.append(...)`; em `test_rag_offline.py`, o `at = ...` e o `at.run()`. **Nenhuma delas é asserção.**
- [C] `git status`: `tools/oracle_dba.py`, `src/`, `db/`, `registry/`, `.streamlit/` e `.env` não aparecem como alterados.

## 1. Checagem a cada rerun, antes de qualquer aviso, widget ou reconciliador: fail-closed e sem traceback. **CONFORME**

**Ordem no `app.py`, conferida agora [C]:**

| Linha | O que roda |
|---|---|
| 45–137 | carga-env |
| 139–181 | entrada-web |
| 187–195 | `basicConfig`, só com `FileHandler` do `auditoria_oracle.log` |
| 212–253 | imports |
| 728 | `set_page_config` |
| 735–800 | checagem |
| 803–811 | avisos (`st.warning`) |
| 837–849 | reconciliador |
| 859 | barra lateral |
| 929 | conteúdo |

- [C] Não existe `pages/`, e entre a linha 1 e a 727 não há chamada `st.*` no nível do módulo.
- [C] Fail-closed:
  - `_entrada_web_liberada` (780) exige o token, e depois a Origin (781), **antes** de consultar a marca da sessão (784);
  - a chamada fica dentro de `try/except Exception` (793–796);
  - em qualquer falha, o resultado é o `st.error` de texto fixo seguido do `st.stop()` (797–799);
  - o `clear()` (788) vem antes da marca (789). Se a marca falhar, a sessão continua sem autenticar.
- [E] `_parou` (`tests/test_entrada_web.py:66`) exige, em todas as recusas:
  - nenhuma exceção e só a mensagem fixa;
  - nenhum `chat_input`, `button`, `text_input`, `warning`, `caption` nem `title`;
  - o reconciliador não chamado;
  - o log de aprovação e o lock ausentes (A4);
  - nenhuma chamada a LLM, Oracle ou e-mail.
- [E] Os mutantes `CHECAGEM_DEPOIS_DA_BARRA`, `SEM_STOP` e `K_NONE_TRACEBACK` deram DETECTADA.
- [I] A5: no Streamlit 1.67 instalado, um `widget_states` forjado com o id `_b7_sessao_autenticada` não vira `True`.
  - `SessionState._getitem` consulta antes o `_new_session_state` (`session_state.py:797-801`).
  - O `WStates.__getitem__` de um valor serializado sem metadado levanta `KeyError` (`:186-191`).
  - O mutante `FLAG_EM_KEY_DE_WIDGET` foi DETECTADO.

## 2. Token só lido, nunca gerado, impresso nem logado, e retirado do `os.environ`. **CONFORME**

- [C] `os.environ.pop` é a 1ª instrução da leitura (`app.py:157`). Ele roda também quando o token não vale.
- [C] O token é conferido em três pontos:
  - o formato, com `fullmatch` (158);
  - um único `URL=` do arquivo, com `fullmatch` (149 e 167);
  - a igualdade com `hmac.compare_digest` (168).
- [C] A leitura é uma por processo, sob lock próprio, e o `lido` é marcado no `finally` (173–180).
- [C] No `app.py` não há `secrets`, `token_urlsafe` nem log ou print do token.
- [C] **Sonda desta sessão:** com o `sys.executable` por caminho completo, uma variável herdada do processo pai chega ao filho antes do `pop` e não chega depois (`herdada_antes_do_pop: True | herdada_depois_do_pop: False`). O `pop` limpa também o bloco de ambiente do Windows, e por isso o `token_web_no_environ` basta para os filhos.
- [E] Os mutantes `APP_GERA_TOKEN`, `TOKEN_NO_STDOUT`, `TOKEN_NO_LOG` e `VARIAVEL_NO_ENVIRON` deram DETECTADA.
- [E] Na sonda viva, com servidor real, `nova_token_no_stdout_ou_stderr` e `nova_token_em_log` deram `false`.
- [E] O log de acesso do GET `/?k=`, antes e depois do `basicConfig`, foi refutado no P1 com o mesmo `basicConfig` (`p1/prova.md:23`). [I] Esse resultado vale para o P2', que não mexe em log.
- **Lançador:**
  - [C] O token fica num escopo `& { }`. A variável é zerada no começo, e o arquivo é gravado antes de ela ser definida.
  - [C] O lançador imprime só o caminho.
  - [E] Os testes rodam nos dois motores, e os 3 mutantes deram DETECTADA.

## 3. DEV1: a porta vem do `Host` do handshake. **Decisão: equivale ao A8 no modelo de ameaça. Aceito.**

- [C] **Motivo:** o `tests/test_web_loopback.py:137` (`_PROIBIDOS`) e o `:147-156` proíbem a constante `"server.port"` no `app.py`. Usar o `get_option` exigiria trocar uma asserção antiga, e isso é PARE.
- [C] **Regra (`app.py:759-767`):** um `Host` e uma `Origin`, sem repetição. O nome do `Host` tem de ser loopback, e a porta só dígitos. A `Origin` tem de ser `http://{127.0.0.1|localhost}:<porta do Host>`.
- **Por que equivale [I]:**
  - **Página hostil no navegador.** O navegador define o `Host` (o destino) e a `Origin` (a página); a página não forja nenhum dos dois. Para os dois coincidirem na porta P, a página tem de vir de loopback:P e conectar em loopback:P. Na porta P só o Streamlit responde, então a página é a do próprio app. É o mesmo conjunto de pares que o A8 aceitaria.
  - **DNS rebinding.** A regra recusa o rebinding pelo nome do `Host`, além da Origin. Nesse ponto ela é mais forte que o A8.
  - **Única diferença.** Um encaminhador (proxy) em outra porta Q de loopback que sirva conteúdo próprio e repasse o WebSocket mantendo o `Host` passaria na Origin. O A8 o recusaria.
    - Se for processo do mesmo usuário, está fora do modelo (§2, linha 66).
    - Se for de outro usuário, ele já forja os cabeçalhos direto. Contra ele, a barreira é o token: o arquivo está sob a ACL do perfil e o ambiente do processo não é legível por ele.
    - A página repassada no navegador do operador não tem o token: não há cookie, e a URL foi limpa. Ela não ganha nada.
- Não há aceitação de risco nova. Registrar no D009 só para ciência do responsável.

## 4. DEV2 e DEV3. **CONFORMES**

- **DEV2 [C]:**
  - o harness da RAG troca o `LOCALAPPDATA` só em volta do `at.run()` e o restaura no `finally` (`test_rag_offline.py:141-155`);
  - o filho é o `sys.executable` (`:225-226`);
  - a asserção `web_liberada` é nova e não substitui nenhuma; sem ela, os testes da variante Web passariam vazios.
  - [C] Os únicos testes que sobem o `app.py` por AppTest são os três harnesses adaptados: `test_fluxo_web.py:249`, `test_carga_env_entrada.py:214` e `test_rag_offline.py:148`. Os `runpy` de outros testes rodam o `conftest`, não o app.
- **DEV3 [E]:** segue a L115 ao pé da letra: cópia manual com os logs vazios criados antes, m0 com 38 passed e 20/20 DETECTADA. As trocas de cada mutante (`mut_app.json`) são substantivas.

## 5. PARE1 intacto. **CONFORME**

- [C] O `app.py` só ganha linhas: os imports `hmac` e `re`, o bloco entrada-web depois de `# <<< carga-env` (137) e o bloco de checagem depois do `set_page_config`.
- [C] O carga-env, o `processar_decisao_hitl`, o lock e o TTL e a gravação do log de aprovação não mudam. O `tools/oracle_dba.py` não foi alterado.
- O reconciliador passa a rodar só em sessão autenticada. Isso estava previsto e foi aceito no C005, A3 (plano §2, 61–64).

## 6. Harness sem asserção antiga trocada, e L1. **CONFORME**

- [C] As 3 linhas removidas não são asserções (§0). Os dois campos novos do JSON do `_rodar` são aditivos.
- [C] L1:
  - os filhos de `_rodar` e da RAG são `sys.executable` (`test_carga_env_entrada.py:333-334` e `test_rag_offline.py:225-226`);
  - o `sys.executable` desta estação é `...\AppData\Local\Python\pythoncore-3.15-64\python.exe`, que não é o alias;
  - o lançador sobe o motor com o `LOCALAPPDATA` real e só troca o valor dentro do `-Command`.
- [E] O mutante `L1_HARNESS_ALIAS` deu DETECTADA.

## 7. Suficiência de testes, mutantes e sonda viva. **NÃO CONFORME (A1)**

### A1 (bloqueante, médio, só teste): nenhum teste prova que a autenticação é **por sessão**, e não por processo

- **Por que importa [C]:** pelo §2 do plano (linha 66), só o processo local do **mesmo** usuário está fora do modelo. O teste da ACL herdada (D1) existe justamente por causa de outro usuário da máquina. Esse usuário forja `Host` e `Origin`, e contra ele a única barreira é o token, exigido por sessão.
- **Lacuna [I], pela leitura:**
  - nenhum teste abre, no mesmo processo, uma 2ª sessão sem `k` depois de uma sessão já autenticada;
  - o `_rodar` com `sessoes=2` dá o `k` às duas (`test_carga_env_entrada.py:214-216`);
  - os testes de `test_entrada_web.py` usam uma sessão só.
- **Mutante que sobrevive [I]:** `M_B7_AUTENTICACAO_TAMBEM_POR_PROCESSO`. Ele substitui de uma vez o bloco `app.py:784-789`:
  - de: `if st.session_state.get(_CHAVE_SESSAO_AUTENTICADA) is True:` … `st.session_state[_CHAVE_SESSAO_AUTENTICADA] = True`;
  - para: o mesmo bloco, com `or _ENTRADA_WEB.get("autenticou")` na condição e `_ENTRADA_WEB["autenticou"] = True` depois da marca.
- **Por que nenhum teste atual o mata:**
  - o E1.4 confere a Origin antes da marca e continua parando;
  - o `_liberou` só olha a própria sessão.
- **Por que o desvio é plausível:** o F5 abre sessão nova e pede o arquivo de novo. É a pressão de usabilidade que levaria alguém a "lembrar" a autenticação por processo.
- **Mudança mínima (sem tocar produção):** acrescentar a `tests/test_entrada_web.py` o teste `test_autenticacao_e_por_sessao_nao_por_processo(montar_web, monkeypatch)`:
  1. `amb = _cenario(...)`; `amb.at.run()`; `_liberou(amb)`;
  2. `outra = AppTest.from_file(str(APP), default_timeout=30)`, sem `k`, no mesmo processo, com o mesmo `vars(sys)` e o mesmo contexto de loopback. Depois de `outra.run()`:
     - só a mensagem fixa;
     - nenhum `chat_input` nem `button`;
     - `_ew.CHAVE_SESSAO not in outra.session_state`;
     - log de aprovação e lock inalterados;
  3. **controle positivo:** `outra.query_params["k"] = amb.token`; `outra.run()` libera (o token vale para outra aba do mesmo processo);
  4. `amb.at.run()` segue liberada.
- **Prova (L17 e L33, quem roda é a sessão principal):**
  - o teste novo passa no código atual;
  - o mutante acima, rodado em cópia manual pela L115, passa na suíte atual (prova da lacuna) e cai com o teste novo (DETECTADA);
  - registrar em `mut_app_manual.md`.

### Demais pontos da suficiência

- **[E] Cobertura das três frentes:**
  - **k da URL:** ausente, vazio, errado, de outro processo, prefixo, sufixo e repetido (3 variantes);
  - **token do processo:** variável ausente, formato errado, arquivo ausente, divergente, com 2 URLs e sem `LOCALAPPDATA`;
  - **Origin:** 10 casos, incluindo `null`, `https`, repetida, sem `Host` e rebinding, mais a porta efetiva com 8501, 8599 e os dois nomes.
- **[E] Controle negativo:** 37 failed e 1 passed. O teste que passa é o da L1, que só depende do harness.
- **[E] Mutantes:** 20 do `app.py`, 3 do lançador e 1 da L1, todos DETECTADA.
- **A2 (observação, não bloqueia):** a sonda viva do E1.4 (`viva/sonda_p2.py:128`) retoma a sessão com a Origin hostil, mas **sem** `widget_states` do botão de aprovar, ao contrário do texto do E1.4 (plano, linha 318).
  - O clique está coberto só pelo AppTest (`test_entrada_web.py:187`).
  - [I] O risco é nulo: não há callback (E1.1 [C] no P1), e o `st.stop()` vem antes de qualquer widget.
  - Basta declarar a diferença no `notas_p2.md` e no D009.
- **A3 (observação, antes do aceite):** a evidência não traz a suíte inteira (`pytest -q`), com os skipped comparados ao baseline de 32. Antes do aceite (§5), mostrar isso e a razão da duração sobre o teto de 900 s (L114). Os 38 testes novos somam cerca de 40 s de AppTest a uma suíte de cerca de 610 s, perto dos 75% do teto.

## 8. Ataques do método

| Ataque | Resultado |
|---|---|
| TOCTOU lançador × servidor | Se outro lançador roda antes da 1ª sessão, o arquivo diverge do ambiente e toda sessão para (fail-closed) [I]. |
| Lançador interrompido | A variável é zerada antes; arquivo sem variável dá fail-closed [C, `ps1:16` e teste `sem_localappdata`]. |
| Exceção entre `clear()` e a marca | A sessão para e o operador reabre o arquivo [C, 788–789 e 793–796]. |
| Concorrência entre sessões | Lock próprio na leitura (173). A marca fica no `session_state` de cada sessão [C]. Falta a prova por teste (A1). |
| CLI | Não tem esse vetor e não muda [C, `src/` fora do diff]. |
| `.env` com token estático | Só passa se o arquivo trouxer o mesmo `k` [C, 167–168], o que o lançador sobrescreve a cada subida. |

## 9. Residuais e decisões do responsável

- **R1 (PENDENTE APROVAÇÃO: aceitar o risco ou abrir item fora do B7).**
  - O que roda **antes** da checagem e levanta exceção chega a qualquer conexão, inclusive à recusada e à página hostil (que lê o WebSocket):
    - o `RuntimeError` do carga-env (`app.py:128` e `:133`);
    - erro de import.
  - O `client.showErrorDetails` não está definido no `.streamlit/config.toml` [C], e o padrão mostra o traceback.
  - É anterior ao P2', e o carga-env é PARE1. A correção passaria pelo `config.toml` ou por outro plano.
  - [I] A mensagem `new_session`, que a conexão recusada recebe [E, a sonda lê o `session_id` dela], também carrega metadados do app, como o caminho do script.
- **R2 (para o P4: roteiro e OPERACAO).**
  - Na parada, apagar o `web_entrada.url` (o plano §2, linha 69, já promete) e rodar `Remove-Item Env:AGENTDBA_WEB_TOKEN` no `pwsh`.
  - Sem isso, um reinício sem lançador reusa o mesmo token, e os filhos daquele `pwsh` (a CLI, o pytest) o herdam.
  - Documentar que o F5 abre sessão nova e pede o arquivo de novo.
- **R3 [I], baixo.** Os valores de widget que não são gatilho, enviados por uma conexão recusada, ficam no estado da sessão até o rerun seguinte, porque o `st.stop()` não limpa widgets. Isso só é possível com o id da sessão, que a página hostil não tem [E, P1, H2].
- **R4, baixo.** O teste AST da L1 olha só `run`, `Popen`, `call` e `check_output`, além dos literais. Um `os.system` ou `check_call` com executável vindo de variável escaparia.
- **DEV1:** equivalente (§3). Basta a ciência do responsável no D009.
