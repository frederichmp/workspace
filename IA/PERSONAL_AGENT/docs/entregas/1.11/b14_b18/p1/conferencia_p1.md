# C7 do P1 (plano `1.11-b14-b18`, B14): conferência do diff

- Conferente: `seguranca`, modelo claude-opus-5-5. Base `9a6a907` + diff não commitado.
- Escopo: `p1/diff_p1.diff` (app.py, src/main.py, tests/test_carga_env_entrada.py), `p1/prova.md`, `p1/controle_negativo.txt`, `p1/mut/mut_b14.md`; plano §1 B14, §3 P1, §5.

**Veredito: CONFORME.** O diff fecha os residuais 5 e 6 do B7 sem tocar no bloco carga-env, sem afrouxar nada e sem quebrar a entrada do lançador. Nenhum achado precisa de correção agora.

## 1. Fatos verificados agora [C]

| Ponto | Evidência |
|---|---|
| O diff entregue é o do working tree | `git diff HEAD -- app.py src/main.py tests/test_carga_env_entrada.py` idêntico a `p1/diff_p1.diff` (`diff -q`) |
| A base do controle negativo equivale à do plano | `git diff --stat 1be9c56 9a6a907`: só docs (plano, GOVERNANCA_LOG, implantacao, p0/*). Nenhum código muda, então o controle em `9a6a907` vale como o pedido em `1be9c56` |
| O marcador fica fora do bloco | `app.py:164` antes de `# >>> carga-env` em `:166`; `src/main.py:32` antes de `:34`; o pop da CLI em `src/main.py:129`, depois de `# <<< carga-env` em `:126`. O pop da Web segue em `app.py:263` |
| O python-dotenv pula a chave presente | 1.2.4 (METADATA); `dotenv/main.py:105`: `if k in os.environ and not self.override: continue`, antes da escrita de `:108` |
| (a') o bloco escreve no ambiente por um único caminho | um grep de `os.environ[..] =`, `update`, `setdefault`, `pop`, `clear`, `putenv`, `set_key`, `unsetenv` e `load_dotenv(` nas duas entradas acha, no bloco, só o `load_dotenv(..., override=False)` (`app.py:212`, `src/main.py:80`) e os pops de `ORACLE_SANDBOX` e `OPS_KILL_PKG_VERSAO` (`app.py:240,242`; `src/main.py:108,110`). O `_ESTADO_ENV.update` de `app.py:228` atua sobre um dict, não sobre o ambiente |
| (b) o token é lido antes do marcador, também nos reruns e com várias abas | `app.py:68-75`: a leitura e o `pop` (`:52`) correm sob lock, e `lido=True` fica no `finally`. Toda thread que chega a `:164` já passou por `:68-76`, então a leitura do processo já terminou. A sessão recusada para em `:147` (`st.stop`) antes do marcador |
| (c) a CLI não usa a variável | grep de `AGENTDBA_WEB_TOKEN`: ocorre em `src/` só em `src/main.py:29-32,128-129` (o próprio diff). Nenhum módulo importa `main` (o `runpy` de `tools/rag_*.py` roda outro alvo) |
| Corroboração | `env -u ORACLE_SANDBOX <python 3.15> -m pytest -q -rs -p no:cacheprovider tests/test_carga_env_entrada.py -k b14`: **7 passed, 49 deselected** |
| O marcador vazio no Windows | sonda `python -I -c` sem gravar nada: depois de `os.environ['X']=''`, o mapa do Python vale `''` e o filho vê `None`. No SO, o marcador equivale à ausência, e os testes aceitam AUSENTE ou VAZIO |

## 2. Rastreio por entrada e por ataque

- **Web, carga "ok":** marcador (`:164`), carga com a chave pulada (o nome entra no B3) e pop (`:263`). Ausente.
- **Web, carga parcial (residual 5):** o `RuntimeError` (`:253-257`) sai antes do pop e fica o marcador `""`, que não é segredo nem autentica, porque a autenticação usa `_ENTRADA_WEB["token"]`. **Fechado.**
- **Web, rerun com estado "falhou" ou None:** o marcador é reposto em cada rerun. No retry com None (`:216`, sem escrita), quem carrega é a própria thread, que acabou de pôr o marcador. **Concorrência entre abas:** um pop (`:263`) só ocorre com estado "ok", que é terminal, então nenhum pop cai entre o marcador e a carga de outra thread [C pela leitura de `:226-247`].
- **CLI, "ok" e parcial (residual 6):** o marcador sobrescreve o valor herdado (DEC2), a carga pula a chave e o pop limpa. Na falha fica `""`, e o processo encerra. **Fechado.**
- **Interrupção (BaseException) dentro da carga:** o estado fica "falhou" (`app.py:228`) e a chave já tinha sido pulada. Falha fechado.
- **Interpolação do .env (efeito colateral positivo):** com `override=False`, o ambiente vence na interpolação (`dotenv/main.py:306-313`). Um `X=${AGENTDBA_WEB_TOKEN}` no `.env`, que antes copiaria o token do arquivo para `X` na Web, agora resolve para `""`. [C] pela leitura; não há teste.
- Os registros (JSONL de aprovação, `OPS_KILL_AUDIT`, e-mail, `auditoria_oracle.log`), o HITL e a conta KILL não são tocados. O teste confere que o log, o stdout, o stderr e a tela não contêm o valor (`tests/test_carga_env_entrada.py:961-962, 998-1000`).

## 3. Testes, controle negativo e mutantes

- Os testes de carga parcial injetam a falha em `SENTINELA_FASE3`, depois da linha do token no `.env`. Assim, sem a correção, o token entra antes da falha: o controle negativo mostra SENTINELA no processo e no neto (7 failed).
- Os 6 mutantes do plano dão DETECTADA. O m5 derruba 25 testes, e esse é o controle positivo da entrada. O m6 (`setdefault`) cai só em `cli-pai` parcial, o que basta para ele.
- O m0 (56 passed) inclui o T1 com o código atual.

## 4. Achados e classificação

| # | Achado | Classe |
|---|---|---|
| A1 | `tests/test_fluxo_cli.py:153` e `tests/test_rag_offline.py:134` fazem `import main` no processo do pytest. O marcador e o pop mexem no `os.environ` do pytest fora do `monkeypatch`. Se o shell do pytest tiver o token do lançador, ele some para o resto da sessão. É uma restrição, não uma abertura, e nenhum teste depende do token no processo do pytest [I] | residual, baixo |
| A2 | A prova (a) foi feita em memória, não em subprocesso. Os 7 testes novos, em subprocesso com `.env` fictício, cobrem (a) de ponta a ponta | registrar, sem correção |
| A3 | O efeito declarado no §5, "fica um AGENTDBA_WEB_TOKEN vazio", vale só no mapa do Python. No Windows, o ambiente do SO e os filhos ficam sem a variável (sonda acima) | precisão no fechamento |
| A4 | Um `AGENTDBA_WEB_TOKEN=` vazio no `.env` não gera aviso B3 (`""==""`). Não carrega valor | residual, informativo |
| A5 | A interpolação `${AGENTDBA_WEB_TOKEN}` não tem teste (§2) | opcional, fora do escopo do P1 |

## 5. Decisões do responsável

Nenhuma nova. O P1 não toca no `db/`, no `registry/`, em privilégios nem em usuários protegidos. Os residuais do §5 do plano continuam como declarados, com a precisão do A3.
