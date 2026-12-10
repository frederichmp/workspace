# P1, prova antes do código (plano `1.11-b14-b18`)

Base: `9a6a907`. Gerado pela sessão principal (claude-opus-5-5) com `b14_p1_prova.py`, só leitura.

## (a) `override=False` pula a chave presente, mesmo vazia

- python-dotenv 1.2.4; `DotEnv.set_as_environment_variables`: `if k in os.environ and not self.override:`.
- Em memória (stream, chave fictícia `B14_PROVA_MARCADOR`): com o marcador `""`, o valor do stream não entra: **True**; sem o marcador, entra: **True** (controle).
- Resultado: **[C]**.

## (a') escritas no ambiente dentro do bloco carga-env

- `app.py` (bloco `:161-253`):
  - `:203` `nome for nome, valor in dotenv_values(stream=io.StringIO(texto)).items()`
  - `:207` `load_dotenv(stream=io.StringIO(texto), override=False)`
  - `:235` `if not _sandbox_do_shell and os.environ.pop("ORACLE_SANDBOX", None) is not None:`
  - `:237` `if not _kill_do_shell and os.environ.pop("OPS_KILL_PKG_VERSAO", None) is not None:`
- `src/main.py` (bloco `:29-121`):
  - `:71` `nome for nome, valor in dotenv_values(stream=io.StringIO(texto)).items()`
  - `:75` `load_dotenv(stream=io.StringIO(texto), override=False)`
  - `:103` `if not _sandbox_do_shell and os.environ.pop("ORACLE_SANDBOX", None) is not None:`
  - `:105` `if not _kill_do_shell and os.environ.pop("OPS_KILL_PKG_VERSAO", None) is not None:`
- Leitura: a única escrita é o `load_dotenv(..., override=False)`; o `dotenv_values` só lê (devolve um dict); os `pop` são só os de `ORACLE_SANDBOX` e `OPS_KILL_PKG_VERSAO`, no `finally`. Na carga parcial, a exceção nasce dentro do próprio `load_dotenv`, que pula a chave presente antes de escrever.
- Resultado: **[C]**.

## (b) `app.py`: o token do lançador é lido antes do ponto do marcador

- `_ENTRADA_WEB["token"] = _ler_token_entrada_web()` em `:71`; `# <<< checagem-entrada-web` em `:148`; `# >>> carga-env` em `:161`.
- Leitura uma vez por processo (`if not _ENTRADA_WEB["lido"]`): **True**. Nos reruns, o marcador não alcança a leitura, que já foi feita.
- Resultado: **[C]**.

## (c) a CLI não lê `AGENTDBA_WEB_TOKEN`

- `git grep -n AGENTDBA_WEB_TOKEN -- src/`: sem ocorrência.
- Resultado: **[C]**.

## (c') nenhum processo filho em `src/` nem no `app.py` (C026, AJ2)

- `git grep -nE 'subprocess|Popen|os\.system|os\.exec|os\.spawn|startfile|multiprocessing|os\.popen|pty\.spawn' -- src/ app.py`: sem ocorrência.
- Residual [I]: um filho criado por biblioteca de terceiros também não recebe o token, porque depois do P1 o valor não está no ambiente.
- Resultado: **[C]**.

## Veredito

**Todos [C]: o código do P1 pode ser escrito.**
