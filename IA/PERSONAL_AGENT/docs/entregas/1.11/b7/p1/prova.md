# P1 do plano `1.11-b7`: prova das hipóteses H1 a H3, do lançador e da ExecutionPolicy

> Sessão principal, claude-opus-5-5, em 2026-12-07. A sonda rodou só numa cópia `git archive 39bab8a` no scratchpad, em loopback nas portas de teste 8599 (sonda) e 8598 (`app.py`), nunca na 8501.
>
> O `.env` fictício tinha DSN `127.0.0.1:1/NADA_B7`, uma porta em loopback sem listener, e nenhuma credencial nem `ORACLE_SANDBOX`. Nada abriu VPN nem tocou o MODELO.
>
> Saídas redigidas pela L57 nesta pasta. O bruto, com a 1ª tentativa, está em `C:\AgentDBA\b7\p1\`.
>
> Nível de evidência: [C] comprovado, [F] forte correlação, [X] contextual, [H] hipótese.

## Resultado

| Item | Resultado | Evidência |
|---|---|---|
| **Servidor do 1.67** | [C] Starlette/uvicorn, não tornado. O logger de acesso a olhar seria o `uvicorn.access`, e o Streamlit o sobe com `access_log: False` ([F] `web/server/starlette/starlette_server.py:276`) | leitura do pacote instalado |
| **H1, Origin em `st.context.headers`** | **[C] confirmado.** Os cabeçalhos são os do handshake do WebSocket (`StarletteClientContext`, `starlette_websocket.py:283-310`). A sessão aberta com `Origin: http://localhost:9999` registrou essa Origin, e a da própria origem registrou `http://127.0.0.1:8599` | `resultado.json`, `A_registros` |
| **H1, aceite da Origin hostil** | [C] o WebSocket com `Origin: http://localhost:9999` foi aceito com o `config.toml` de produção. É o vetor do B7 reproduzido: `_is_origin_allowed` compara a origem só pelo nome (`starlette_websocket.py:148-189`) | `A2_origin_hostil_conecta` |
| **H2, reconexão** | **[C] confirmado: a retomada só exige o id da sessão.** O id é o 3º item do `Sec-WebSocket-Protocol` (`_parse_subprotocols`, `starlette_websocket.py:67-91`). Sem login do Streamlit, o `user_info` é igual para todos, e a checagem de identidade (`websocket_session_manager.py:149-197`) não diferencia ninguém | ver abaixo |
| H2, id aleatório | [C] uma conexão com Origin hostil e um `uuid4` qualquer recebeu uma **sessão nova**, não autenticada | `A2_id_aleatorio_*` |
| H2, id da sessão autenticada | [C] uma conexão com Origin hostil e o id da sessão autenticada (já desconectada) **retomou a mesma sessão, com a autenticação** (`autenticada_antes = true`) | `A3_*` |
| H2, Origin na sessão retomada | [C] a sessão retomada passa a ver a Origin da **conexão nova** (`http://localhost:9999`), não a da original | `A_registros[2]` |
| H2, de onde viria o id | [F] o id é um `uuid4` (`app_session.py:224`) e só vai à página do operador, no `new_session`. A página de outra origem não lê a aba do operador. O aviso "Session with id %s is already connected" só sai quando a sessão ainda está ativa; nesta sonda não saiu | `A_stderr.txt` |
| **H3, query string em log** | **[C] refutado.** As três sentinelas, do GET antes da 1ª sessão, da sessão e do GET depois, não aparecem no stdout, no stderr nem nos dois `auditoria_oracle.log` da cópia. O log de aprovação apontado para o `tmp` não foi criado | `H3_sentinela_por_destino` |
| H3, telemetria | [C] `browser.gatherUsageStats = false` efetivo | `H3_gatherUsageStats_efetivo` |
| **Lançador** | **[C] funciona antes do servidor.** O arquivo `web_entrada.url` não existia antes; depois do dot-source, existia **antes da 1ª sessão**, no formato `[InternetShortcut]` + `URL=http://127.0.0.1:8501/?k=<43 caracteres>`. A variável chegou ao processo do Streamlit, a sessão com o `k` do arquivo autenticou, e o token não aparece no stdout nem no stderr, que trazem só o caminho | `A_*` |
| `k` repetido | [C] `st.query_params.get_all("k")` devolve os dois valores (`n_k = 2`). A regra do X4 é aplicável | `A_registros[3]` |
| **ExecutionPolicy (X2)** | [C] o dot-source do lançador provisório **no caminho real do repositório (OneDrive)** rodou sob a política efetiva (`LocalMachine` = `RemoteSigned`, demais `Undefined`), sem `-ExecutionPolicy` e sem `Unblock-File` | `A_stdout.txt` (caminho) |

## Consequências para o plano

- **H1 [C]:** o P3 entra.
- **H3 refutado:** não há mitigação de log no P2, e o `.streamlit/config.toml` não muda.
- **Lançador e ExecutionPolicy [C]:** o desenho do P2 vale como está.
- **H2 [C], retomada só com o id: PARE pela regra do §3, P1 do plano.**
  - O (a') sozinho marca a sessão como autenticada em `st.session_state`. Quem tiver o id herda essa marca.
  - Fechamento proposto, que depende de decisão: a checagem da Origin (c) roda **a cada rerun**, não só na autenticação. Pela sonda, a sessão retomada vê a Origin da conexão nova, então a retomada vinda de origem hostil para no `st.stop()`, mesmo com o id. Com isso, o P3 deixa de ser segunda camada opcional e passa a fechar o H2.

## Incidente da 1ª tentativa (efeito fora da cópia)

- **O que houve:** a 1ª tentativa chamou `python` pelo alias, dentro de um `pwsh` com `LOCALAPPDATA` trocado para o scratchpad. O alias do Python Install Manager não achou o runtime e:
  - **baixou do python.org e instalou o Python 3.15.2** no scratchpad;
  - **regravou `HKCU\Software\Python\PythonCore\3.15`** apontando para essa cópia.
- **O que não mudou:** o `python` do shell normal continuou no Python real.
- **Reparo**, com a escolha do responsável "py install --refresh (Recomendado)":
  - `py install --refresh` regravou o registro para o Python real;
  - a conferência não achou nenhuma referência ao scratchpad em `HKCU\Software\Python`;
  - a cópia baixada foi apagada.
- **Correção da sonda:** o interpretador passou a ser chamado pelo caminho completo (`sys.executable`). As saídas da 1ª tentativa estão no bruto (`tentativa1\`).
- **Lição candidata:** teste ou sonda que troca `LOCALAPPDATA` nunca chama `python` ou `py` pelo alias; usa o caminho do interpretador.

## Emenda E1 (C007): inventário e observação do E1.7

- **E1.1 e E1.2:** `inventario_callbacks.md` desta pasta.
  - [C] O `app.py` não tem callback nem fragment, e só ele importa o `streamlit`.
  - Os widgets do HITL e do chat são tratados no corpo do script, depois da checagem. O E1.2 não dá PARE.
- **E1.7, retomada com a aba do operador ainda conectada** (`e17/resultado_e17.json`; sonda `sonda_e17.py`, sem `LOCALAPPDATA` trocado e com o interpretador por `sys.executable`):

| Observação | Resultado |
|---|---|
| Conteúdo enviado à conexão nova **antes** do 1º `rerun_script` | [C] **nenhum**: nem delta nem `new_session` em 8 s. **Não há PARE pelo E1.7** |
| Conexão do operador quando outra retoma o id | [C] o WebSocket do operador continua aberto e não recebe mais nada. O servidor tira a sessão dele (`disconnect_session`) e a entrega à conexão nova |
| Conexão nova depois do rerun | [C] recebe a mesma sessão, com a autenticação. A Origin vista é a dela (P1) |
| Log | [C] o Streamlit registra "Session with id … is already connected! Reconnecting to existing session." com o id. O id só chega ao log depois de uma retomada, e o arquivo é local, ou seja, processo do mesmo usuário, fora do modelo |
| Token de teste no stdout ou no stderr | [C] ausente |

## Estado final depois do incidente (C007, INC1)

O bruto completo, com o PATH do usuário, está em `C:\AgentDBA\b7\p1\inc1\`. As cópias redigidas estão em `inc1/` nesta pasta.

- **`py list`:** um runtime só, o 3.15.2, que o `--format=exe` aponta para `C:\Users\<usuario>\AppData\Local\Python\pythoncore-3.15-64\python.exe`, a instalação real.
- **`reg query HKCU\Software\Python /s`:** 0 referências ao scratchpad. Só existe a subchave `PythonCore\3.15`.
- **PATH do usuário:**
  - 8 entradas, nenhuma com scratchpad ou `Python\bin`;
  - o `py install --refresh` avisou que **não** acrescentou o `Python\bin`;
  - [C] a última gravação de `HKCU\Environment` foi às 08:51:29, **antes** do incidente (~09:02). Logo, o incidente não mexeu no PATH. A origem dessa gravação das 08:51 não foi identificada [H]; as chamadas desta sessão nesse horário só leram.
- **Foto de antes do incidente:** não existe. A comparação é pela hora da última gravação: `PythonCore\3.15` está com 2026-11-01, e `PythonCore\3.15\InstallPath` com 09:07:37, que é o reparo.
- **Causa-raiz:**
  - o `python` da estação é o App Execution Alias do Python Install Manager (`WindowsApps\python.exe`), que acha o runtime pelo `LOCALAPPDATA`;
  - a sonda trocou o `LOCALAPPDATA` num processo filho e chamou `python` pelo nome;
  - o alias tratou isso como uma instalação sem runtime e instalou um.
