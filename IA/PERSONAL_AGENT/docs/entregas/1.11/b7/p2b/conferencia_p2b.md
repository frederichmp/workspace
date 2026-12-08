# Conferência C7 restrita do P2'' (emenda E2'), plano 1.11-b7

- Conferente: Claude Code, subagente de segurança, modelo `claude-opus-5-5`. Só leitura; nenhum código tocado.
- Base: `main`, HEAD `1d76cf80cf49968105997e862e1942f2bd3f276a` (conferido agora com `git rev-parse HEAD`).
- Diff conferido: `docs/entregas/1.11/b7/p2b/diff_p2b.diff`. Conferido agora: `git diff HEAD --` dos 6 arquivos do pedido é igual byte a byte ao arquivo (34106 bytes, finais de linha normalizados) [C].
- Plano lido: §9 (linhas 339-367) e E1.3 do §7 (linha 313) de `docs/plans/1.11-b7.md`.

Legenda: [C] verificado agora por mim, com o comando ou a linha citada; [F] fornecido pela sessão principal (arquivo do `p2b/`), não reexecutado; [I] inferência.

## Veredito

**CONFORME**, com duas observações não bloqueantes (O1, O2) e os residuais já listados no §9 para o responsável.

## Ponto 1: blocos só mudaram de lugar; carga-env igual byte a byte (PARE1)

- [C] Comparação própria (`git show HEAD:./app.py` pelo pipe contra o `app.py` do working tree, `python -I`, CRLF normalizado; `core.autocrlf=true`, o blob guarda LF e o working tree só CRLF, sem CR solto):
  - bloco `# >>> carga-env` ... `# <<< carga-env`: **idêntico** (5644 bytes nos dois);
  - `entrada-web` e `checagem-entrada-web`: diferem só em linhas de comentário; as linhas de código são iguais;
  - o arquivo sem os dois blocos é idêntico ao de `1d76cf8`;
  - cada marca aparece uma vez; `st.stop()` uma vez.
- [C] O diff de `app.py` não tem nenhuma linha `-`/`+` dentro do carga-env (hunks em `app.py` 31, 136 e 732 do HEAD).
- [C] Ordem no novo `app.py`: imports de terceiros (linhas 28-32), `entrada-web` (34), `checagem-entrada-web`, `# >>> carga-env`, `logging.basicConfig`, `st.set_page_config`. Confere com a `prova_deslocamento.txt` [F], que chegou ao mesmo resultado.
- [C] Os nomes usados pelos blocos movidos (`hmac`, `os`, `re`, `sys`, `threading`, `Path`, `st`) estão importados nas linhas 9-29. Confere com a `prova_dependencias.txt` [F].
- Comentários alterados: os dois cabeçalhos e a frase "a checagem logo abaixo". Corretos para a nova posição.

**Conforme.**

## Ponto 2: a sessão recusada não executa carga, basicConfig nem imports do projeto

- [C] Antes de `# <<< checagem-entrada-web` só há: stdlib (9-20), `os.environ` do HF (25-26), `pandas`, `streamlit`, `dotenv`, `openai` (28-32) e os dois blocos. Os imports do projeto (`tools.os_tools` 284, `tools.oracle_dba` 289, `tools.gemini_router` 325, `tools.rag_search` 326), o `sys.path.insert` (158-159), o `load_dotenv` (207) e o `basicConfig` vêm todos depois.
- [C] O `st.stop()` fica fora do `try`. O `try/except Exception` envolve só `_entrada_web_liberada()`, e o resultado é fail-closed (`_ENTRADA_LIBERADA = False`).
- [C] Testes que provam:
  - `test_e2_recusada_nao_dispara_a_carga_nem_recebe_a_falha` (4 casos, subprocesso). Sem `load_dotenv` nem `dotenv_values`, sem leitura ou stat do `.env`, sem `["basicConfig"]` nos eventos, `destino_log` = `None` para `src.tools.oracle_dba` e `tools.oracle_dba` (`tests/test_carga_env_entrada.py:258-263`: `None` só se o módulo não está em `sys.modules`), sem exceção e só a mensagem fixa;
  - `test_e2_checagem_antes_da_carga_do_env_e_dos_imports_do_projeto` (ordem das marcas e regex estático);
  - `_parou` com `amb.cargas == []` (`tests/test_entrada_web.py:81`) nas 25 cenas de recusa em processo. A cena é significativa: `_fabrica` remove o estado da carga de `sys` antes de cada cenário (`tests/test_fluxo_web.py:275-276`), então a carga rodaria se fosse alcançada.
- [F] Controle negativo em `1d76cf8` (`p2b/controle_negativo.txt`): os 5 testes novos caem.
- [I] Efeito colateral positivo: o token e o `LOCALAPPDATA` agora são lidos **antes** do `load_dotenv(override=False)` (207). O `.env` não influi mais no caminho do arquivo de entrada nem no token lido.

**Conforme.**

## Ponto 3: troca da asserção do teardown (E2'.8, C010 DEC1 "OPC_1 (Recomendado)")

- [C] `tests/test_fluxo_web.py:298-301`: com `espera_carga=True`, `len(amb.cargas) >= 1` e o **mesmo texto** de antes ("a carga do .env não rodou neste teste Web"). Com `False`, `amb.cargas == []` e texto próprio.
- [C] O padrão é `True` em `_fabrica` (`:274`) e em `_cenario` (`tests/test_entrada_web.py:48`). `amb.espera_carga` é gravado em `:278`, antes de `criados.append`.
- [C] O `_parou` também afirma `amb.cargas == []` (`tests/test_entrada_web.py:81`), como pede o E2'.8.
- [C] `espera_carga=False` aparece só em `tests/test_entrada_web.py:99, 170, 206`: `test_k_invalido_para_antes_de_tudo` (9 casos, todos de recusa, incluindo `k_repetido_dois_certos`, recusado pela regra de "exatamente um"), `test_sem_token_valido_toda_sessao_para` (6) e `test_origin_fora_da_loopback_para_mesmo_com_k_certo` (10), 25 cenas no total. Um `grep` em `tests/` não acha `espera_carga` em nenhum outro arquivo. Nenhuma cena que autentica (`test_k_certo...`, `test_autenticacao...`, `test_origens...`, `test_e14...`) passa `False`.
- [C] `test_e14...` autentica antes da retomada hostil (carga >= 1) e não chama `_parou`, então não conflita com `cargas == []`.
- [I] O kwarg não é ignorado em silêncio (L17) nas duas direções. Se `_fabrica` ignorasse o kwarg e ficasse sempre `True`, as 25 cenas de recusa dariam ERROR no m0; se ficasse sempre `False`, toda cena que autentica daria ERROR.

**Conforme.**

## Ponto 4: nenhuma outra asserção antiga trocada ou enfraquecida

- [C] `tests/test_carga_env_entrada.py`:
  - acrescenta `erro_tela` ao estado e o kwarg `conexao_web`, com padrão `"operador"` e `assert` de domínio;
  - no padrão, o caminho é o de antes: cabeçalhos de loopback e `k` só se `_token_web` existe;
  - nenhuma asserção antiga mudou.
- [C] `tests/_entrada_web.py`: só acrescenta `cabecalhos_hostis()`.
- [C] `tests/test_entrada_web.py`: só acréscimos (docstring, kwarg, uma asserção no `_parou`, dois testes novos) e o `espera_carga=False` nas três chamadas de recusa. Nada foi removido.
- [C] `tests/test_fluxo_web.py`: a única asserção alterada é a do teardown, autorizada no C010.

**Conforme.**

## Ponto 5: mutantes e regra do E2'.9

- [F] `mut_app.md`: m0 OK (44 passed). Os 3 mutantes foram DETECTADOS:
  - `CHECAGEM_DEPOIS_DO_CARGA_ENV`: 30 failed e 25 errors;
  - `SEM_STOP_DA_RECUSA`;
  - `BLOCOS_DEPOIS_DO_BASICCONFIG`: 30 failed e 25 errors.
- [I] Os 25 errors batem com as 25 cenas de recusa: é o ramo `False` do teardown caindo. É a prova viva do E2'.8 no sentido "recusa que carrega".
- [F] `mut_e29.md`: m0 OK. `M_E29_ESPERA_CARGA_FALSE_NA_CENA_QUE_AUTENTICA` foi DETECTADA com ERROR no teardown de `test_k_certo_libera_limpa_a_query_e_marca_a_sessao`, com a mensagem do ramo `False` (`mut_e29_M_E29_...txt`, `test_fluxo_web.py:301`). Cumpre o E2'.9.
- [I] **Bastam.** A garantia das cenas de recusa não depende só do flag: o `_parou` afirma `cargas == []` por conta própria. Um mutante que remova o ramo `False` do teardown sobreviveria por redundância, não por lacuna.

**Conforme.**

## Ataque (método, passo 4)

- TOCTOU e concorrência (abas, CLI × Web): o código dos blocos não mudou [C]. Lock, `lido` e `session_state` por sessão continuam como na C7 do P2'. Nada novo.
- Exceção no meio do fluxo: antes da checagem só restam imports de terceiros. É o resíduo já listado no §9 para o responsável.
- Vazamento de ambiente: ver O1.

## Observações (não bloqueantes)

- **O1 [I]:** com a leitura do token antes do `load_dotenv(override=False)`, um `AGENTDBA_WEB_TOKEN` posto no `.env` passa a entrar no `os.environ` depois do `pop` e é herdado pelos filhos. No P2', o `pop` vinha depois da carga e o retirava. Não autentica ninguém: `lido` já é `True`, e o valor estático não é o token do lançador. O risco é baixo. Se o responsável quiser fechar, basta um `os.environ.pop(_VARIAVEL_TOKEN_WEB, None)` depois do carga-env. Isso toca o §2 e fica fora do P2''. Teste com controle negativo: `.env` fictício com a variável, subprocesso, afirmar a ausência no `os.environ` final (cai no código atual).
- **O2 [I]:** a prova em subprocesso cobre só a recusa com a carga **falhando** (2 injeções × 2 conexões). Não há caso de recusa com um `.env` saudável. A ordem estática e as 25 cenas em processo (`cargas == []`) cobrem esse caso, então não é lacuna de segurança.

## Pendências do responsável (PENDENTE APROVAÇÃO; não decididas aqui)

- Os residuais do §9 (imports 9-32, R3, `main_script_path`) e o B13.
- O ACH1 (tempo da suíte, D012).
- O O1, se quiser fechá-lo.

## Execução local

- [C] Comando padrão, sem ORACLE_SANDBOX: `env -u ORACLE_SANDBOX PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -rs -p no:cacheprovider tests/test_entrada_web.py tests/test_carga_env_entrada.py`. Resultado: **93 passed, 0 skipped**, 13 warnings (DeprecationWarning do langsmith), 327,44 s. Isso inclui as 7 asserções [web] do carga-env (operador vê a mensagem inteira).
- [C] Streamlit 1.67.0; `StopException` deriva de `BaseException` (não é engolida por `except Exception`; de todo modo o `st.stop()` está fora do `try`).
- Fora do escopo desta C7: suíte completa contra o baseline (2129 passed, 32 skipped), que é da C8.
