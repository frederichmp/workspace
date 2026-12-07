# C7 restrita do P1 (1.11-aj13-b7): destino do `kill_approval.log` na subida

- Conferente: `seguranca`, modelo `claude-opus-5-5`. Só leitura; sem Oracle e sem pytest.
- Base: `main` em `15bd9d2`, com o diff do P1 no working tree.
- Veredito: **CONFORME** nos quatro pontos de segurança. Há uma condição documental para o fechamento (item 6).

## 0. O diff conferido é o do working tree (fato)
- `git diff` de `app.py`, `src/main.py`, `src/tools/oracle_dba.py` e `tests/test_carga_env_entrada.py` é idêntico às linhas 1-111 de `p1/diff_p1.diff` (`diff` sem saída).
- `tests/test_aj13_destino_log.py` (não rastreado) é idêntico ao bloco "new file" do mesmo diff.
- O diff tem só inserções (60 linhas nos 4 arquivos rastreados, mais o arquivo novo).

## 1. A função é só leitura e segue a precedência de `_caminho_log_efetivo` (CONFORME)
- **Precedência da gravação.** `oracle_dba.py:1481-1487`: primeiro o `caminho_log` dado, depois o gancho `CAMINHO_LOG_APROVACAO_PADRAO` e, por fim, `_diretorio_log_aprovacao()`. Esta última (`:1476-1478`) lê `os.getenv("AGENTDBA_LOG_DIR") or DIRETORIO_LOG_PADRAO`.
- **A função nova (`:1490-1506`):**
  - tira o caminho de `_caminho_log_efetivo(None)` (`:1496`), sem montá-lo de novo;
  - testa a origem na mesma ordem: gancho em `:1497`, `os.getenv` com verdade em `:1499`, que trata `""` como o padrão, e padrão no `else`;
  - para saber se o arquivo existe, usa só `os.path.exists` (`:1503`). Não há `makedirs`, `open` nem conexão.
- **As entradas usam o mesmo destino.** Nem `app.py` nem `src/main.py` passam `caminho_log=` (grep sem ocorrência). Logo, a gravação usa `_caminho_log_efetivo(None)` (`:1708`, `:1731`, `:1937`, `:2430`), o mesmo destino do diagnóstico.
- **Exceção.** Nenhum caminho da função levanta exceção na prática: `Path(str)` não levanta, e `os.path.exists` devolve `False` em `OSError` e `ValueError`. Isto é inferência pela semântica da stdlib. Se levantasse, a entrada pararia antes da UI, o que é falha fechada.
- **Mutantes (fato, pelos relatórios).** `ORDEM_DA_ORIGEM`, `CAMINHO_PROPRIO`, `VAZIO_COMO_PASTA`, `CRIA_PASTA` e `ORIGEM_FIXA` deram DETECTADA (`mut_p1_aj13_od_b.md:10-18`).
  - Observação: o `ORIGEM_FIXA` só troca o ramo `AGENTDBA_LOG_DIR`, enquanto o plano (`:122`) fala em "sempre padrão".
  - O ramo do gancho fica coberto pela igualdade exata em `test_aj13_destino_log.py:169` e `:191`. Isto é inferência pela leitura; esse mutante não foi rodado.

## 2. Nenhum valor do `.env` sai além do caminho (CONFORME)
- O texto (`:1504`) só interpola `caminho`, `origem` (um de 3 literais) e `existe` (`sim`/`não`).
- A saída vai para três lugares, todos com o mesmo texto:
  - `auditoria_oracle.log`, pelo INFO em `app.py:203` e `main.py:197`;
  - stderr da CLI (`main.py:198`);
  - caption da barra lateral (`app.py:749`).
- O texto não vai para o JSONL de aprovação, para o `OPS_KILL_AUDIT` nem para o e-mail.
- `VAZA_AMBIENTE` deu DETECTADA. O teste de entrada procura o valor único do `.env` fictício no log, no stderr, no stdout e na tela (`test_carga_env_entrada.py:851-852` no diff).

## 3. A linha vem depois da carga e do descarte, nas duas entradas (CONFORME)
- **CLI.**
  - O bloco carga-env vai até `main.py:121`.
  - `"ok"` só é gravado depois do `finally` que descarta `ORACLE_SANDBOX` (`:103-109`), e o estado diferente de `ok` levanta exceção (`:111-120`).
  - A linha fica em `:195-198`, depois do import de `tools.oracle_dba` (`:167-193`). Ela só sai com `_CARREGOU_AGORA`, ou seja, uma vez por processo.
  - `_DESTINO_LOG_APROVACAO` não é usado fora desse `if` (grep).
- **Web.**
  - O bloco vai até `app.py:135`; o descarte fica em `:117-123` e a exceção para estado diferente de `ok` em `:125-134`.
  - O texto é montado em `:201`, a cada rerun e sempre depois desse controle. O INFO fica em `:202-203`, uma vez por processo, e a caption em `:749`, dentro do `with st.sidebar:` (`:746`).
  - Os reruns e as abas compartilham `os.environ`. A carga só roda uma vez, sob lock, e o resto é só leitura. Logo, todas as abas veem o mesmo destino que a gravação usará. Isto é inferência pelo código; não há escrita de `AGENTDBA_LOG_DIR` em tempo de execução.
- **Mutantes `ANTES_DA_CARGA` e `WEB_ANTES_DA_CARGA`.** Os dois deram DETECTADA pelo motivo certo. A asserção `esperado in log_total` caiu e a linha mostrou `padrao do codigo` (saídas `_M_AJ13_ANTES_DA_CARGA.txt:25-26` e `_M_AJ13_WEB_ANTES_DA_CARGA.txt:24-26`).

## 4. Nada muda na gravação, no lock, no TTL, no HITL nem na carga-env (CONFORME)
- O único hunk de `oracle_dba.py` (`@@ -1487,6 +1487,23`) insere a função entre `_caminho_log_efetivo` e o `_travar_arquivo`.
- Os hunks de `app.py` e `main.py` ficam depois de `# <<< carga-env` (`:135` e `:121`).
- Nenhuma linha removida. Nenhuma expectativa antiga muda: `test_carga_env_entrada.py` só ganha o teste novo, e `test_fluxo_web.py` não está modificado.
- Nenhum teste novo define `ORACLE_SANDBOX`.

## 5. Ataques
- **TOCTOU entre o caminho e a origem.** `os.getenv` é lido duas vezes, em `:1496` (dentro de `_caminho_log_efetivo`) e em `:1499`. Os dois valores só divergiriam se outra thread escrevesse `AGENTDBA_LOG_DIR` entre as duas leituras, e nenhuma escreve. É residual teórico e não muda o destino gravado.
- **Ambiente.** Com `AGENTDBA_LOG_DIR` vinda do shell ou do perfil do Windows, ela vence o `.env` (`override=False`). Como a gravação lê o mesmo `os.environ`, a linha continua certa. A origem diz só `AGENTDBA_LOG_DIR` e não separa shell de `.env`. É limite informativo, coberto pelo aviso de sombreadas (`app.py:156-157`). Este caso não tem teste de entrada.
- **Interrupção ou exceção.** A função não grava nada, então uma interrupção não deixa estado parcial.
- **Disponibilidade.** Com `AGENTDBA_LOG_DIR` numa UNC fora do ar, `os.path.exists` pode demorar a cada rerun da Web. É inferência; a gravação e a reconciliação já tocam esse caminho.
- **Fidelidade da caption (residual, inferência pela documentação do Streamlit).** O `st.caption` renderiza Markdown. Um caminho com `\_`, `\\servidor`, `~…~` (nomes curtos `FREDER~1`) ou `$…$` pode aparecer diferente do valor real. O destino padrão `C:\AgentDBA\logs\kill_approval.log` não é afetado.
  - O teste não pega isso, porque o `AppTest` devolve o texto cru.
  - O destino gravado não muda; o que muda é só o que o operador lê. Mudar a caption agora alteraria o teste e a barra lateral, o que bate no PARE1 do plano. Fica para o responsável (item 7).
- **Injeção no log.** Uma quebra de linha no valor da variável forjaria uma linha no `auditoria_oracle.log`. Esse valor só pode vir do ambiente do operador, e um caminho assim não é válido. Residual baixo.

## 6. Condição de fechamento (documental, sessão principal)
- **`M_AJ13_SEM_LINHA_WEB`: não verificado por mim.**
  - Não há saída em `docs/entregas/1.11/aj13_b7/` nem registro do limite "cópia manual" no plano ou no `GOVERNANCA_LOG`: grep por `SEM_LINHA_WEB` só acha `plans/1.11-aj13-b7.md:118`.
  - Pela leitura, remover a caption faz `test_aj13_web_barra_lateral_mostra_o_destino` cair, porque `captions == [...]` vira `[]` (`test_aj13_destino_log.py:190-191`). Isto é inferência.
  - Pedido: versionar a saída da cópia manual em `p1/` e anotar o limite no plano e no log antes do commit.
- **O limite da Web (C002, AJ2) só está no comentário do teste.** O `tela_texto` não traz a caption, e a ordem da caption é provada pela variável compartilhada.
  - Um mutante em que a caption use outro valor, montado antes da carga, passaria. O plano (`:110`) manda levar esse limite para o plano e para o log.
- **Contagem (fornecida, não rodada aqui).** O baseline de 2089 passed é 2081 + 8: são 6 testes do arquivo novo e mais 2 da parametrização `cli`/`web`. Os 32 skipped são iguais ao baseline.

## 7. PENDENTE APROVAÇÃO (responsável)
- Aceitar o residual de fidelidade da caption (Markdown) ou abrir um ajuste futuro para mostrar o caminho literal (por exemplo, entre crases ou com `st.text`). O ajuste muda o teste e a barra lateral; está fora do PARE1.
- Nada no P1 toca privilégios, `db/ops_kill.sql`, `registry/` ou a lista de protegidos.
