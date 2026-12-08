# E2''.1: prova antes do código (C011)

Sessão principal (claude-opus-5-5), 2026-12-08, sobre `7c9fe5d`.

## (a) Leitura do token nos reruns e efeito de um AGENTDBA_WEB_TOKEN que reaparece [C]

Fonte: a leitura de `app.py:42-76`, no bloco `entrada-web`.

- **Uma leitura por processo.**
  - O estado fica em `vars(sys)["_personal_agent_entrada_web"]`, com `lock`, `lido` e `token`.
  - Sob o lock, `_ler_token_entrada_web()` só roda se `lido` for falso. O `finally` marca `lido = True` também quando a leitura falha.
  - Nos reruns seguintes, e em qualquer outra sessão do mesmo processo, ninguém volta a ler o `os.environ`.
  - A checagem (`_entrada_web_liberada`) só consulta `_ENTRADA_WEB["token"]`.
- **Um `AGENTDBA_WEB_TOKEN` que aparece no `os.environ` depois do 1º `pop`** pode vir do `.env`, pela carga, que roda depois da 1ª sessão autenticada, ou de qualquer outra origem. Ele:
  - não troca o token do processo, porque ninguém o lê de novo;
  - não derruba a entrada: a checagem não olha o ambiente, então não há DoS por fail-closed;
  - não autentica ninguém, porque o `k` é comparado só com o token lido na subida.
- **O único efeito é a herança pelos filhos**, que é o O1 da C7 do P2''. O E2''.3 prova as duas coisas em subprocesso, com 2 sessões e 2 runs. A 2ª sessão abre depois de a carga do .env ter posto o valor estático no ambiente, e entra com o `k` do lançador.

**Resultado:** não é PARE.

## (b) Quem lê o .env por conta própria [C]

Comando: `git grep -n -E "load_dotenv|dotenv_values|find_dotenv|from dotenv|import dotenv" -- '*.py' '*.ps1' '*.toml' '*.cfg' '*.ini'`, fora de `tests/`.

- **Produção:** só o `app.py` (linhas 30, 31, 203 e 207) e o `src/main.py` (linhas 18, 19, 71 e 75). Os dois leem o .env no bloco carga-env, uma vez por processo, com `stream=` e `override=False`.
- **`tools/guarda_agentes.py`:** cita os nomes só numa regex de bloqueio.
- **`tools/verificacao_padrao.py`:** cita os nomes só no grep 3.4.
- **Processo filho no código do app:** `git grep -n -E "subprocess\.|os\.system|Popen|os\.exec|os\.spawn|multiprocessing|ProcessPool" -- app.py 'src/*.py' 'tools/*.py'` só encontra `tools/controle_mutacao.py` e `tools/verificacao_padrao.py`. São ferramentas de desenvolvimento, que o app não importa. Nem o `app.py` nem o `src/` criam filho.
- **Filhos possíveis:** só os de bibliotecas de terceiros, que herdam o `os.environ` do processo. Nenhum filho lê o .env por conta própria.

**Resultado:** o `pop` no `app.py` basta para a Web. Não é PARE.

**[I], fora do escopo da E2'':** a CLI (`src/main.py`) também põe no próprio ambiente um `AGENTDBA_WEB_TOKEN` vindo do .env. Isso já existia antes do B7. A CLI não tem a entrada da Web e não usa a variável.
