# C7 restrita do P2' do plano `1.11-b7`: fechamento do A1 e do R4 da `conferencia_p2.md`

> Agente `seguranca`, claude-opus-5-5, 2026-12-07. Base `main` em `10677b4`, com o diff não commitado.
> Escopo: o A1 e o R4 da `conferencia_p2.md`, e o diff novo desde aquela C7 (seção "Resposta à C7" de `notas_p2.md` e o `diff_p2.diff` regenerado).
> Marcas: **[C]** conferido agora (arquivo:linha ou saída desta sessão), **[E]** evidência fornecida em arquivo de entrega e não reexecutada, **[I]** inferência.
> Não conectei ao Oracle e não rodei pytest.
> - O guarda barrou dois comandos meus: um `git diff --no-index` (R1) e um `grep -rn` (R2). Não os contornei com outro git. A comparação dos arquivos novos foi feita só por leitura (o `awk` extrai as linhas `+` da entrega e o `cmp` as compara com o arquivo). A busca foi pela ferramenta Grep.
> - As sondas desta sessão foram `python -I -c` sem gravar arquivo e sem trocar o `LOCALAPPDATA`.

## Status: **CONFORME**

O A1 e o R4 estão fechados, e o único diff novo é o comentário. Há uma pendência de aceite (P1, abaixo), que fica fora desta C7 restrita.

---

## 0. Integridade e diff novo desde a C7

- [C] **Arquivos rastreados.** O `git diff` atual de `app.py`, `test_carga_env_entrada.py`, `test_fluxo_web.py` e `test_rag_offline.py` é idêntico, sem contar o CR, às linhas 1 a 309 do `diff_p2.diff` (`cmp`: igual, 309 linhas).
- [C] **Arquivos novos.** `tools/preparar_entrada_web.ps1`, `tests/_entrada_web.py` e `tests/test_entrada_web.py` são idênticos às linhas `+` das seções deles no `diff_p2.diff`.
- [C] **Estatística.** O `git diff --stat` dá `app.py` +113/-0, o mesmo da C7.
- [C] **Linhas da C7.** As linhas citadas na C7 continuam valendo: o entrada-web vai de 139 a 181, o `set_page_config` está na 728 e a checagem vai de 735 a 800 (`app.py`). Os blocos de produção da checagem (`app.py:751-799`) e da leitura do token (`:150-180`) são os que a C7 aprovou.
- [C] **Comentário.** O texto novo está em `app.py:140-141`: "...no mesmo pwsh antes do / comando de subida da docstring: ...". A única ocorrência de `streamlit run` no `app.py` é a da docstring (`app.py:7`), com `--server.address 127.0.0.1 --server.port 8501` e nada além disso. Assim, o `tests/test_web_loopback.py:58-66` (AJ8) passa a ler só o comando real, e o teste não mudou (`test_web_loopback.py` fora do `git status`).
  - [I] O texto anterior citava `streamlit run` sem as opções. Não há cópia dele: a entrega foi regenerada.
- [C] **Mutantes.** Os 20 `de` do `mut_app.json` e o do `mut_app_a1.json` aparecem exatamente uma vez no `app.py` atual, e nenhum toca o comentário. Os mutantes da C7 continuam aplicáveis.
- [C] **Horários de modificação.** Os testes alterados, o `_entrada_web.py` e o lançador foram modificados entre 09:27 e 09:40, antes dos mutantes da C7 (10:06). Depois deles, só mudaram o `app.py` (10:13), o `test_entrada_web.py` (10:17) e a entrega. [I] Isso confirma o "único outro diff" do `notas_p2.md`, desde que o horário de modificação não tenha sido alterado.
- [C] O `hash_fiacao_antes_c7.txt` e o `hash_fiacao_depois_c7.txt` são iguais.
- [C] Pelo `git status`, `src/`, `db/`, `registry/` e `.streamlit/` não foram alterados.

## 1. A1: a autenticação é por sessão, não por processo. **CONFORME**

- [C] **Teste.** `tests/test_entrada_web.py:126-155`, `test_autenticacao_e_por_sessao_nao_por_processo`:
  - a 1ª sessão, com `k`, é liberada;
  - uma 2ª sessão, `AppTest` no mesmo processo e sem `k`, recebe só o erro com a mensagem fixa (144). Nela não há exceção, `chat_input`, `button` nem `text_input`, e a marca da sessão fica ausente (146). O log de aprovação e o lock ficam byte a byte iguais, e o reconciliador não roda (147);
  - **controle positivo:** com o próprio `k`, a 2ª sessão entra e o reconciliador roda uma vez por sessão (149-153);
  - a 1ª sessão continua liberada (154-155).
- [C] **Mesmo contexto.** A 2ª sessão vê o mesmo token e o mesmo contexto de loopback da 1ª:
  - o estado do token fica em `vars(sys)` (`app.py:150-152`), um por processo;
  - o `Host` e a `Origin` vêm do `instalar_contexto`, que troca `streamlit.runtime.context._get_client_context` no processo (`tests/_entrada_web.py:51-58`, `test_fluxo_web.py:245`).
  - Assim, o teste isola a condição (ii) da E1.3.
- [E] **Mutante** `M_B7_AUTENTICACAO_TAMBEM_POR_PROCESSO` (`mut_app_a1.json`). A troca é a que a C7 descreveu, sobre `app.py:784-789`.
  - Cópia manual pela L115: o m0 deu 39 passed (38 da C7 + 1).
  - Com o mutante: 1 failed e 38 passed. Só o teste novo caiu, em `test_entrada_web.py:144`.
  - O motivo é o certo: a 2ª sessão passou pela checagem e mostrou o erro do app (`Gemini Cloud Router`) no lugar da mensagem fixa.
  - Isso prova também que o contexto de loopback chega à 2ª sessão: se não chegasse, o mutante pararia na Origin e sobreviveria.
  - [I] Pelos horários, a rodada usou o `app.py` com o comentário novo (10:13) e o teste final (10:17); a rodada é de 10:18.
- **O1 (observação, não bloqueia).** O teste novo não repete, para a 2ª sessão, as asserções de `_parou` (`test_entrada_web.py:72` e `:75`): sem `warning`, `caption` nem `title`, e sem chamada a LLM, Oracle ou e-mail. [I] O erro exato `[MENSAGEM]`, sem widgets e sem reconciliador, já mata o mutante, e o `st.stop()` (`app.py:799`) vem antes de tudo isso. Se o mecânico mexer de novo nesse teste, vale fazer um snapshot de `len(amb.oracle.conexoes)`, `amb.mensagens_llm` e `amb.emails` antes e depois.

## 2. R4: o AST da L1 também olha `check_call` e `system`. **CONFORME**

- [C] A lista de nomes, em `tests/test_entrada_web.py:379-380`, agora é `run`, `Popen`, `call`, `check_output`, `check_call` e `system`.
- [C] Sonda desta sessão, só sobre texto e com a mesma regra:

  | Chamada | Resultado |
  |---|---|
  | `subprocess.check_call([exe, ...])` | `['exe']`, achado |
  | `os.system(cmd)` | `['cmd']`, achado |
  | `subprocess.check_output([sys.executable])` | `[]`, permitido |

- [E] O teste da L1 está entre os 39 passed do m0. Os cinco harnesses (`_HARNESS_L1`, 349-350) passam na regra nova.
- **R4' (residual baixo, aceito sem nova ação).** A regra só pega chamadas na forma de atributo (`no.func.attr`).
  - Escapariam: `from subprocess import check_call as cc; cc([exe])`, `os.execv`, `os.spawn*`, `subprocess.getoutput` e `asyncio.create_subprocess_exec` (a sonda confirmou as três primeiras).
  - Os nomes `motor` e `args` permitidos (382-383) poderiam levar o alias.
  - É um guarda de padrão contra acidente, e a L1 está coberta pelo mutante `L1_HARNESS_ALIAS` [E, C7].

## 3. Pendências de aceite (fora desta C7 restrita)

- **P1 (A3 da C7, antes do aceite pelo §5).** O `notas_p2.md` diz que a suíte inteira está em `pytest_final.txt`, mas esse arquivo **não existe** em `docs/entregas/1.11/b7/p2/` [C, `ls`].
  - É preciso uma rodada da suíte inteira **depois** do comentário novo, porque a 1ª rodada falhou no AJ8.
  - A rodada deve trazer os skipped comparados ao baseline de 32 e a razão da duração sobre o teto de 900 s (L114).
  - O `notas_p2.md` deve apontar para o arquivo real.
  - Sem isso, não há aceite.
- **Seguem para o D009, sem mudança.** São decisões do responsável, registradas aqui só para ciência:
  - **R1:** PENDENTE APROVAÇÃO;
  - **A2:** declarado;
  - **R2:** vai para o P4;
  - **R3:** aceito como baixo;
  - **DEV1:** ciência.
