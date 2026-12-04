# Conferência do passo 1 (C3) do plano `1.11-residuais-9b`

- Conferente: subagente `seguranca`, modelo claude-opus-5-5, em 2026-12-04. Só leitura; não conectou ao Oracle.
- Base: HEAD 85d303f, mais o diff não commitado em `.streamlit/config.toml`, `pre_ambiente.ps1`, `docs/OPERACAO.md`, `tests/test_web_loopback.py` e `tests/test_roteiros_janela.py` (lido com `git diff 85d303f`).
- Streamlit instalado: 1.67.0 (`python -I -c "import streamlit"`). As linhas de `site-packages/streamlit` abaixo foram conferidas agora.

## Veredito

**CONFORME para o C3 (DNS rebinding).** O ajuste A1 (texto do `OPERACAO.md`) entra no mesmo commit. O A2 (teste das opções do comando) é recomendado. O residual R1 (sequestro do WebSocket a partir de outra página de loopback) fica PENDENTE APROVAÇÃO.

## 1. Fatos verificados

| # | Fato | Fonte |
|---|---|---|
| F1 | No 1.67 só existe o servidor Starlette (`web/server/` não tem mais Tornado). O WebSocket `_stcore/stream` chama `_is_origin_allowed(origin, host)` antes do `accept` e fecha com 1008 se a checagem recusar | `starlette_websocket.py:432-445` |
| F2 | `_is_origin_allowed` chama primeiro `is_host_allowed(host)`. Depois aceita Origin ausente, ou Origin com `netloc == Host` (mesma origem), ou `is_url_from_allowed_origins` | `starlette_websocket.py:171-189` |
| F3 | Com `allowedHosts` vazio, `is_host_allowed` devolve True para qualquer Host (`:110-111`). Por isso, antes do diff, o DNS rebinding passava pela regra de mesma origem (`:185`). Com a lista preenchida, compara o hostname exato (porta ignorada, ponto final removido); `*` e `*.` são curingas | `starlette_websocket.py:107-145` |
| F4 | As rotas da API de agente também consultam `is_host_allowed`, e a API vem de `server.enableAgentApi` | `starlette_agent_routes.py:175-181`, `:431` |
| F5 | Os padrões do 1.67 já são `enableCORS=True`, `enableXsrfProtection=True` e `enableAgentApi=False`. Só o `allowedHosts` muda o comportamento; as outras três chaves fixam o valor contra mudança futura de padrão e entram no teste estático | `config.py:1119-1129`, `:1171-1180`, `:1302-1321` |
| F6 | O XSRF não protege o WebSocket: o Streamlit não exige token para abrir a conexão | `config.py:1176-1178`, `:3420-3421` |
| F7 | O `is_url_from_allowed_origins` compara **só o hostname** da Origin, sem esquema nem porta. Além do `corsAllowedOrigins`, a lista embutida aceita `localhost`, `0.0.0.0`, `127.0.0.1`, o `server.address`, o IP interno e o IP externo da estação. O IP externo vem de um GET em `checkip.amazonaws.com`, feito só quando a Origin não casa antes | `server_util.py:68-104`, `url_util.py:64-72`, `net_util.py:24-55` |
| F8 | Ordem dos arquivos de config: global (`~/.streamlit`), depois `$CWD/.streamlit`, depois `.streamlit` na pasta do script principal, se for outra. O arquivo de depois vence. Por cima vêm as variáveis `STREAMLIT_*` e as opções da linha de comando | `config.py:3264-3301` |
| F9 | `streamlit run <arquivo>` grava `config._main_script_path` antes de carregar o config | `cli.py:400-405` |
| F10 | O `app.py` não usa mídia, upload nem componente (Grep de `download_button`, `st.image`, `file_uploader`, `components.` nos `.py` do projeto: vazio) | Grep, agora |

**Sonda, sem gravar arquivo.** `python -I -c`, cwd no scratchpad (fora da raiz), sem `STREAMLIT_*` no ambiente:

```
cwd_fora_da_raiz script_path=None   []                         False True True True True
cwd_fora_da_raiz script_path=app.py ['127.0.0.1', 'localhost'] False False True False True
```

As colunas são `allowedHosts`, `enableAgentApi` e `is_host_allowed` para `evil.example:8501`, `127.0.0.1:8501`, `evil.localhost:8501` e `127.0.0.1.:8501`.

## 2. Veredito por ponto

1. **`allowedHosts` (C3): fechado.** Com o config do projeto, um Host fora de `127.0.0.1` e `localhost` é recusado antes do `accept` (F1 a F3). Um ataque de rebinding manda o domínio do atacante no Host e cai aí. Isso vale também para `*.localhost` (sonda: `evil.localhost` dá False). `127.0.0.1.` é aceito, e não faz mal: só a própria estação o envia.
2. **CORS e origens: configurado só com loopback, mas o efeito é mais largo do que o `OPERACAO.md` diz.** A frase "liga o CORS só para `http://127.0.0.1:8501` e `http://localhost:8501`" é falsa no 1.67: a porta é ignorada e a lista embutida entra sempre (F7). Corrigir o texto (A1). O residual que sobra é o R1.
3. **XSRF e API de agente: conforme.** Estão explícitos e testados (F5). O XSRF não cobre o WebSocket (F6); quem barra o rebinding é o `allowedHosts`.
4. **`pre_ambiente.ps1`, item 7: conforme.** Lê os 3 escopos (`Process`, `User`, `Machine`) e só usa os nomes (`.Keys`). O `-like` não diferencia maiúsculas, como o ambiente do Windows. `@()` garante o `.Count`. Nenhum valor é impresso: `Item` escreve só o rótulo (`pre_ambiente.ps1:9-12`). O teste executa o script com `STREAMLIT_SERVER_ENABLE_AGENT_API` definida e confere a linha FALHA, a ausência do valor e o exit 1. Os 3 itens de `STREAMLIT_SERVER_ADDRESS` continuam.
5. **Teste comportamental: prova o que promete.** Ele chama o mesmo `is_host_allowed` do F1, num subprocesso `-I` sem `STREAMLIT_*` e sem `ORACLE_SANDBOX`, então o estado global do `config` não vaza para o pytest. O controle sem o arquivo (`tmp_path`) mostra que o resultado depende do config. Se o `~/.streamlit/config.toml` global tiver `allowedHosts`, o controle falha de forma visível, ou seja, fecha. O teste cobre o carregamento pelo `$CWD`, não o do script (ponto 6).
6. **Web subida fora da raiz: lê as opções, se o comando aponta para o `app.py` do projeto.** Com `streamlit run <raiz>\app.py` de outra pasta, o config da pasta do script entra por último e vence o do `$CWD` e o global nas chaves que define (F8, F9; sonda, linha 2). Sem o script (linha 1), as opções não entram. A rota documentada sobe da raiz, onde as duas pastas coincidem. Um `.streamlit/config.toml` na pasta de início ainda pode definir chaves que o projeto não define (por exemplo `global.developmentMode`). Esse residual é anterior e baixo, e o `OPERACAO.md` já manda subir da raiz.
7. **Evidência:** `controle_negativo.txt` tem os 4 failed (os 3 testes novos e a contagem do `pre_ambiente`). O arquivo **não registra o commit** em que rodou (o plano diz 896a32e, o pedido diz 85d303f; entre os dois só mudou o plano). Registrar no commit. `mut_p1_config.md` tem 8 DETECTADAS e `mut_p1_pre.md` tem 4, com m0 OK nos dois. `pytest_p1.txt`: 131 passed. Os mutantes do plano (`:72`) estão todos cobertos.

## 3. Ataque à proposta

- **Rebinding pelo HTTP:** `is_host_allowed` só protege o WebSocket e a API de agente. Por rebinding, o atacante ainda lê o HTML estático, o `health` e o `host-config`. Sem WebSocket não há sessão, e o app não serve mídia nem upload (F10). Residual baixo, sem dado do banco.
- **Variáveis e opções que sobrepõem o arquivo:**
  - `STREAMLIT_*`: coberto pelo item 7.
  - Opção na linha de comando (`--server.allowedHosts=*`, `--server.enableCORS=false`): vence o arquivo (F8). O teste atual só confere `server.address` e `server.port` em cada `streamlit run` (`test_web_loopback.py:58-64`). Uma opção a mais no roteiro passaria (A2).
  - `set_option` no código já é proibido (`:135-144`), assim como a string `STREAMLIT_SERVER` (`:125`).
- **Escopo `Process`:** é o do shell que roda o `pre_ambiente`. Se a Web subir de outro shell, o item não vê as variáveis definidas só nesse outro shell. É o mesmo residual dos itens de `STREAMLIT_SERVER_ADDRESS`. O passo 4 (J4) fecha com a sonda real do Host.
- **CORS com `get_external_ip`:** uma Origin estranha faz o servidor consultar a AWS (F7). Já era o comportamento padrão antes do diff; só registrar.

## 4. Mudanças propostas

**A1 (entra no commit), `docs/OPERACAO.md`, linha do C3.** Trocar a frase sobre o CORS por algo como:

> O `allowedHosts` é a barreira contra o rebinding. O CORS fica ligado com `corsAllowedOrigins` de loopback, mas o Streamlit 1.67 compara só o nome, sem a porta, e sempre aceita também `localhost`, `127.0.0.1`, `0.0.0.0` e os IPs interno e externo da estação. Uma página servida nesses nomes, em qualquer porta, consegue abrir o WebSocket.

É só texto, sem teste.

**A2 (recomendado), `tests/test_web_loopback.py:62-64`.** Acrescentar ao laço:

```python
assert re.findall(r"--([\w.]+)", cmd) == ["server.address", "server.port"], (arquivo.name, cmd)
```

- **Controle negativo:** o mutante que troca, na docstring do `app.py:7`, `--server.port 8501` por `--server.port 8501 --server.allowedHosts=*` sai PASSOU no código atual: `_valores` ainda acha os dois valores, e `CMD` continua substring em `test_comando_nos_lugares...`. Com a linha nova, sai DETECTADA.
- **m0 obrigatório:** o `_comandos` corta na crase, no `|` e no fim da linha. A sessão principal precisa confirmar que nenhum comando dos 3 arquivos traz outro `--` no mesmo trecho.

## 5. Residuais e decisões do responsável (PENDENTE APROVAÇÃO)

- **R1, sequestro do WebSocket a partir de uma origem local:** uma página servida pela estação em `localhost`, `127.0.0.1` ou `0.0.0.0`, em qualquer porta, ou no IP interno ou externo da estação, abre o WebSocket com Host `127.0.0.1:8501` e passa (F2, F7). Quem abre a conexão age como o operador na Web (widgets, inclusive a aprovação HITL). Em teoria (o caminho até o kill não foi rastreado aqui), isso exige código do atacante servido numa origem local. O 1.67 não oferece configuração que feche isso. A alternativa é um proxy na frente da Web ou um segredo por sessão no app, mudanças fora deste plano. Decisão: aceitar o risco ou abrir um item.
- **R2:** rebinding pelo HTTP sem WebSocket (estático, `health`, `host-config`): aceitar.
- **R3:** um `.streamlit/config.toml` na pasta de início define chaves que o projeto não define: aceitar. O `OPERACAO.md` já manda subir da raiz.
- **R4:** consulta à AWS quando chega uma Origin estranha: aceitar, porque é o padrão anterior. A alternativa é desligar o CORS, o que pioraria o R1.
- Nada aqui toca `db/ops_kill.sql`, `registry/`, privilégios ou a lista de usuários protegidos.
