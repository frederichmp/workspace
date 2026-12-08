# P2'' do plano `1.11-b7` (emenda E2, C008): inventário E2.1 dos erros que chegam à tela

> Sessão principal, claude-opus-5-5, em 2026-12-08, sobre `1d76cf8`. Só leitura e provas em cópia; nada do repositório mudou além desta pasta.
>
> Nível de evidência: [C] comprovado, [F] forte correlação, [X] contextual, [H] hipótese.
>
> **Resultado: PARE (C008, ACAO2 e E2.3).** O valor `"none"` tira do operador a mensagem do carga-env e derruba 7 asserções antigas. As opções estão no D010.
>
> **Desfecho (C009, emenda E2'):** pela DEC1 do responsável ("OPC_B (Recomendado)"), `"none"` e `"type"` foram **descartados**. O `config.toml` não muda. A leitura do token e a checagem foram para antes do carga-env (`notas_p2b.md`). Os pontos (1) e (2) **seguem na tela do operador autenticado** [C] (`viva/resultado.json`, `falha_autenticada`), e a conexão recusada não os recebe.

## 1. Inventário do `app.py` (`1d76cf8`)

| # | Ponto | Linhas | Hoje (padrão `full`) | O operador precisa? |
|---|---|---|---|---|
| 1 | `RuntimeError` do carga-env, falha nesta subida | 127-131 | mensagem na tela: tipo da falha (`PermissionError`, `FileNotFoundError`…) e a ação "recarregue a página" | **sim**: diz se basta recarregar ou se precisa corrigir o `.env` |
| 2 | `RuntimeError` do carga-env, estado não "ok" | 132-136 | mensagem na tela: tipo (`NaoEArquivoRegular`, `interrompida`…) e a ação "Corrija o .env e reinicie o processo" | **sim**: é a instrução de reinício |
| 3 | Erro de import dos `tools.*`, do `basicConfig` ou da pasta de log | 187-254 | traceback com caminhos | não foi desenhado para o operador; serve de diagnóstico ao desenvolvedor |
| 4 | Exceção não tratada depois da checagem, em sessão autenticada (por exemplo, `json.loads(coletar_top_sql(...))` na aba Top SQL, `obter_cliente_llm()` e `verificar_acessibilidade_host` na barra lateral) | 859-1093 | traceback com caminhos | diagnóstico eventual; não há texto próprio |
| 5 | `st.exception` | — | [C] nenhum no `app.py` | — |
| 6 | `traceback`/`format_exc` mostrado | — | [C] o `app.py` não importa `traceback` | — |
| 7 | Erros tratados com `st.error`/`st.warning` (HITL, aprovador vazio, kill, reconciliador, avisos da carga, Gemini, Oracle, VPN) | 565, 591, 638-671, 798, 804-812, 845-850, 884, 895, 1002, 1032, 1061 | texto próprio | **não mudam** com o `showErrorDetails`, que vale só para exceção não tratada [C] |

- Os pontos 1 a 3 rodam **antes** da checagem. Por isso chegam também à conexão recusada (R1 da C7).
- Os pontos 1 e 2 repetem a cada rerun enquanto a carga falhar.

## 2. Efeito de cada valor no cliente

Pela leitura de `streamlit/elements/exception.py` (`_error_detail_visibility` e `marshall`, Streamlit 1.67.0) [F], confirmado no AppTest para `full`, `type` e `none` [C] (`prova_apptest.md`):

| Valor | Mensagem | Tipo | Stack trace (com caminhos) |
|---|---|---|---|
| ausente (`full`) | a original | `RuntimeError` | sim |
| `stacktrace` | texto genérico em inglês | sim | sim (e o trecho de código traz o texto do `raise`) |
| `type` | texto genérico em inglês | `builtins.RuntimeError` | não |
| `none` | texto genérico em inglês | vazio | não |

- **`type` não salva o diagnóstico:** a mensagem some do mesmo jeito que no `none`. Ele só acrescenta o nome da classe, que é `RuntimeError` nos dois casos do carga-env.
- **Texto genérico:** "This app has encountered an error. The original error message is redacted to prevent data leaks. Full error details have been recorded in the logs…".

## 3. Para onde vai o traceback no servidor ([C], corrigido no P2'')

- **Correção:** a 1ª versão desta seção, que era [F] e foi ao D010 como ACH2, dizia que o traceback ia só para o stderr. **Estava errada.**
- **O que acontece [C]:** o `logger.enableRich` está ativo nesta instalação. O `streamlit.error_util._log_uncaught_app_exception` imprime o traceback pelo `Console` do `rich`, no **stdout**. A sonda viva do P2'' achou o traceback no stdout do servidor e não no stderr (`viva/sonda_p2b.py`, `tracebacks_no_servidor`).
- **Sem o rich**, cairia no logger `streamlit`, que tem `propagate = False` e um `StreamHandler` no stderr.
- **Consequência:** com o redirecionamento do roteiro (`> j9_web_stdout.txt`), o traceback **vai** para o `j9_web_stdout.txt`. A premissa do E2.2 estava certa quanto ao arquivo. O REC1 do C009 (redirecionar o stderr) perde a razão principal e fica para a decisão do P4.
- **Não vai** para o `auditoria_oracle.log`, em nenhum dos dois caminhos.

## 4. Efeito nos testes atuais [C]

- O AppTest aplica o `showErrorDetails` lido do `config.toml` da pasta corrente.
- O `_rodar` de `tests/test_carga_env_entrada.py` roda o filho com `cwd=RAIZ` (`:335`), então lê o `config.toml` versionado.
- **Prova:** numa cópia `git archive 1d76cf8` no scratchpad, com `[client] showErrorDetails = "none"` no `config.toml` da cópia, `pytest tests/test_carga_env_entrada.py -k web` deu 7 failed e 16 passed (`prova_none_testes_antigos.txt`). Os 7 que caem:
  - `test_c1_nul_nao_deixa_oracle_sandbox[web]`;
  - `test_c2a_rerun_apos_falha_nao_promove_a_shell[web]`;
  - `test_f4a_oserror_antes_da_escrita_permite_nova_tentativa[web]`;
  - `test_f4c_env_diretorio_fail_closed[web]`;
  - `test_f4c2b_env_ausente_preserva_sandbox_do_shell[web]`;
  - `test_f4e_escrita_parcial_fail_closed[web]`;
  - `test_f4g_ok_so_depois_do_descarte[web]`.
- Todos exigem na exceção a mensagem "Carga do .env falhou" com o tipo e a ação. Passar com o `"none"` exige trocar asserção, o que é PARE pelo E2.3, ou fixar `full` no harness, o que fica para decisão (D010).

## 5. Premissa da alternativa (D010, opção B) [C] no AppTest

- No Streamlit 1.67, um `st.error` seguido de `st.stop()` **antes** do `st.set_page_config` não gera exceção. Um elemento antes do `set_page_config` também não (`prova_apptest.md`).
- Em servidor vivo, isso ainda não foi provado [F].
