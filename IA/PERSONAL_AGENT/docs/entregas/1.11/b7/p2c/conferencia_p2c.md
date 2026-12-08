# C7 restrita do P2''' (emenda E2''), plano 1.11-b7 §9.1

Conferente: subagente de segurança, modelo claude-opus-5-5, 2026-12-08. Base: `main`, HEAD `7c9fe5d`. Não houve conexão ao Oracle. Não rodei pytest: os resultados de teste abaixo são os que a sessão principal forneceu em `p2c/`.

**Veredito: CONFORME.** Há uma observação não bloqueante (O1) e um residual para o responsável (R1).

## 0. O diff conferido é o do working tree [C]

- O `git diff HEAD -- app.py docs/plans/1.11-b7.md tests/test_carga_env_entrada.py tests/test_entrada_web.py` é idêntico a `p2c/diff_p2c.diff` (`diff -q` vazio).
- Stat: 56 inserções e 2 remoções. As 2 remoções são a assinatura e uma linha da docstring de `_rodar`.

## 1. O pop fica fora do carga-env, que segue igual byte a byte [C]

- `app.py:253` tem `# <<< carga-env`. O pop está em `app.py:258`, depois de um comentário de 3 linhas (`app.py:255-257`), e fica fora do bloco.
- O bloco de `# >>> carga-env` até `# <<< carga-env`:
  - no `app.py` do HEAD (`git show`, LF), normalizado para LF, é igual ao do working tree: `True`;
  - no working tree tem 5736 bytes e 92 CRLF, com o mesmo sha256 do bloco do `src/main.py` (`a21975e83fecb558…`), que continua igual entre as duas entradas.
- Conclusão: o PARE1 é respeitado.
- O pop não grava nem mostra o valor (`app.py:258`):
  - o retorno é descartado;
  - não há log, `print` nem `st.*`.
- O aviso de sombreadas (`app.py:202-205`) não chega a ver o nome. O `entrada-web` já tirou a variável em `app.py:52`, antes de a checagem (`app.py:141-147`) liberar a carga.
- O pop roda a cada rerun e não fica preso ao lock. É idempotente.
- **Janela entre o `load_dotenv` (`app.py:207`) e o pop (`app.py:258`) [I, pela leitura]:**
  - Nenhuma thread passa da linha 258 antes de a 1ª carga terminar com "ok": quem chega espera o lock em `app.py:221` ou levanta em `app.py:243-252`. Por isso nenhum código do agente roda com a variável presente.
  - Entre essas linhas não há chamada `st.*`, então o pedido de rerun ou stop do Streamlit não interrompe o fluxo ali (inferência sobre o mecanismo do Streamlit).
  - Se algo interromper mesmo assim, o rerun seguinte faz o pop.

## 2. Prova `p2c/prova_e2b1.md`

### (a) Sem troca de token e sem DoS [C]

- `app.py:68-75`: uma leitura sob o lock. O `finally` marca `lido`.
- `app.py:128-138`: a checagem consulta só `_ENTRADA_WEB["token"]` e nunca o `os.environ`.
- Um valor que reapareça no ambiente:
  - não é lido de novo;
  - não autentica ninguém;
  - não fecha a entrada.
- Confere com a prova.

### (b) Ninguém mais lê o .env

- **Filhos [C]:**
  - Fiz um grep de `subprocess|os.system|Popen|os.exec|os.spawn|multiprocessing|ProcessPool|os.startfile|getoutput|os.popen` em `app.py`, `src/**` e `tools/**`.
  - Os únicos acertos são `tools/controle_mutacao.py`, `tools/verificacao_padrao.py` e um comentário em `tools/guarda_agentes.py:13`.
  - Nem o `app.py` nem o `src/` criam filho.
- **Leitores do .env:**
  - Pela leitura, a carga em `app.py:30-31,203,207` está dentro do bloco [C].
  - O grep dos nomes do dotenv em todo o repositório foi **barrado pelo guarda** (R2, "Grep sobre o .env"). Não contornei.
  - A parte "só `app.py` e `src/main.py`" fica como [C] da sessão principal, não refeita por mim. Ela é coerente com o bloco idêntico em `src/main.py`, que conferi por hash.

## 3. O teste novo e o `checar_filho` provam o E2''.3 sem vazar o valor

- **`tests/test_entrada_web.py:321-341`:**
  - a entrada é um `.env` fictício com um valor estático de formato válido (43), diferente do token do lançador;
  - roda com `runs=2` e `sessoes=2`.
- **Harness (`tests/test_carga_env_entrada.py:219-247`):**
  - os 2 `AppTest` são criados antes, e a 2ª sessão roda depois da carga da 1ª, com o `k` do lançador;
  - a asserção por run (excecoes vazias, `MENSAGEM` ausente em `erro_tela` e `tela_texto`, sentinela "1") cobre as duas sessões nos dois runs.
- **Mutantes implícitos [I]:** se o token fosse relido a cada rerun ou depois da carga, o valor estático falharia na comparação com o arquivo de entrada. A recusa daria `MENSAGEM` e o teste cairia. Esses mutantes não foram rodados.
- **Valor:**
  - `_token_no_filho` (`tests/test_carga_env_entrada.py:265-270`) devolve só `str(bool)`;
  - o teste exige que o estático não apareça em `stdout_resto`, `stderr` nem `log_total` (`tests/test_entrada_web.py:340-341`);
  - a falha do controle negativo mostra só `assert True is False`.
- **Neto fail-closed [C, pela leitura]:**
  - um erro do subprocess derruba o filho, e `returncode != 0` falha em `test_carga_env_entrada.py:359`;
  - um neto sem saída devolve `""`, diferente de `"False"`.
- **Controle positivo do neto [C, sonda minha em `python -I -c`, mesmo comando do harness, valor fictício]:** `ausente_inicial False`, `posta True`, `depois_do_pop False`. O comando não é vácuo.
- **O1 (não bloqueante):**
  - No controle negativo e no mutante, o teste cai em `token_web_no_environ` (`tests/test_entrada_web.py:339`). A asserção do neto (linha 340) nunca é vista caindo dentro do harness. A sonda acima cobre o comando, não a fiação `cfg["checar_filho"]`.
  - Mudança mínima, se o responsável ou a sessão principal quiserem a prova no próprio teste: trocar as linhas 339 e 340 por `assert (dados["token_web_no_environ"], dados["token_web_no_filho"]) == (False, "False")` e refazer só o controle negativo (`-k e2b`, `app.py` do HEAD).
  - Resultado esperado: a diferença mostra `(True, 'True')`. Se mostrar `(True, None)` ou `(True, 'False')`, a fiação está errada.
  - As asserções são novas, então a troca não fere o "nenhuma asserção antiga".

## 4. Nenhuma asserção antiga foi trocada ou enfraquecida [C]

- Os `-` do diff são só `tests/test_carga_env_entrada.py:306` (o kwarg novo `checar_filho=False`, com padrão que não muda nenhuma chamada antiga) e a linha da docstring (`:313-314`).
- O campo novo `token_web_no_filho` vale `None` quando `checar_filho` é falso (`:296`), e nenhum teste antigo o lê.
- Informativo: o working copy de `tests/test_entrada_web.py` está todo em LF (`w/lf`, `i/lf`). O conteúdo commitado não muda.

## 5. Bastam o controle negativo e o mutante?

- `p2c/controle_negativo.txt`: com o `app.py` do HEAD (`7c9fe5d`), `-k e2b` dá rc=1 e cai na linha 339. Atende ao "no `7c9fe5d`, ele cai".
- `p2c/mut_app.md`, com `mut_app.json`:
  - m0 dá 45 passed;
  - `M_E2B_SEM_POP_DEPOIS_DA_CARGA` (o pop removido, que é a forma proposta usada como mutação, L17) é DETECTADA, com só o teste novo caindo.
- Bastam para o E2''.2 e o E2''.4. Para a perna "filho" do E2''.3, ver o O1: a prova vale por inferência e pela sonda, não por uma queda observada no harness.

## 6. Residual para o responsável

- **R1 [I], PENDENTE APROVAÇÃO (aceite de risco, ao lado do A7 no fechamento):**
  - Quando a carga termina em "falhou" depois de uma escrita parcial, o pop da linha 258 nunca roda, porque `app.py:248-252` levanta a cada rerun. A escrita parcial vem de um OSError no meio do `load_dotenv`, de um ValueError por NUL ou de uma interrupção.
  - Um `AGENTDBA_WEB_TOKEN` do .env já escrito fica no `os.environ` desse processo.
  - Impacto baixo:
    - o agente não é carregado;
    - o app não cria filho;
    - o valor não autentica nada;
    - o processo já pede reinício.
  - Fechar isso exigiria mexer dentro do carga-env (PARE1). Não proponho mudança.
- O [I] da CLI (`src/main.py`) continua fora da E2'', como o plano registra (§9.1).
