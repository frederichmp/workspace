# Conferência do passo 1 (AJ8), plano `1.11-ensaio-geral-ajustes`

- Conferente: subagente `seguranca`, modelo `claude-opus-5-5`. Só leitura; data 2026-12-03.
- Base: `main` em `1439077`, com o diff não commitado de `app.py`, `docs/OPERACAO.md`, `roteiro_janela.md` e os arquivos
  novos `.streamlit/config.toml` e `tests/test_web_loopback.py`.
- **Veredito: NÃO CONFORME.** Um defeito bloqueante no teste novo (D1). O resto confere.

## 1. Fatos verificados agora

| # | Fato | Fonte |
|---|---|---|
| F1 | `tests/test_web_loopback.py` no working tree: **1 failed, 4 passed** (comando padrão, sem `ORACLE_SANDBOX`). Falha: `test_comando_nos_lugares_do_roteiro_e_da_docstring`, `passo 9 sem o comando de loopback` | pytest rodado nesta conferência; `tests/test_web_loopback.py:69` |
| F2 | A regex `^\| (3\|9) \|` casa 3 linhas: `roteiro_janela.md:91` (passo 3), `:99` (passo 9) e `:137`, que é a linha 9 da tabela "Critérios de rollback" (`:101`). O dicionário fica com a última, a `:137`, que não tem o comando | `grep -n "^\| \(3\|9\) \|"`; `tests/test_web_loopback.py:66` |
| F3 | `.streamlit/config.toml`: `[server]` com `address = "127.0.0.1"`, `port = 8501` e `headless = true`; `[browser]` com `gatherUsageStats = false`. Arquivo em LF e não ignorado pelo git (`git check-ignore` rc 1) | `cat -A`; `git check-ignore` |
| F4 | O comando com as duas opções está em `app.py:7` (docstring), `OPERACAO.md:50` e `roteiro_janela.md:91`, `:99` e `:143`. Não há outro `streamlit run` em `.py`, `.ps1`, `.toml`, `.json`, `.bat` ou `.cmd` do projeto | grep da raiz, sem `docs/plans`, `ensaio_geral_ajustes` e o teste novo |
| F5 | Streamlit instalado: **1.67.0**. A precedência é padrão < `~/.streamlit` < `$CWD/.streamlit` < variável de ambiente < flag | `streamlit/config.py:3295-3301` e `:3337-3350` |
| F6 | A variável `STREAMLIT_*` chega pelo `auto_envvar_prefix` do click, que é o mesmo caminho da flag. Pela semântica do click, a flag explícita vence a variável (inferência sobre o click, sem teste) | `streamlit/web/cli.py:131` |
| F7 | **O 1.67 também lê o `.streamlit/config.toml` da pasta do script.** O `_main_script_path` é gravado antes de `load_config_options`, e a lista de arquivos inclui o config da pasta do script por último | `streamlit/web/cli.py:399-405`; `streamlit/config.py:3270-3284` |
| F8 | `st.set_option` de opção não `scriptable` levanta `StreamlitAPIException` | `streamlit/config.py:195-205` |
| F9 | Com `server.port` definido pelo usuário (flag ou config), a porta ocupada leva a `sys.exit(1)`, não à porta seguinte. Só conferi o servidor Starlette; o caminho Tornado não foi conferido | `streamlit/web/server/starlette/starlette_server.py:111-113`, `:428-430` e `:653-655` |
| F10 | O roteiro ainda não tem 9b (entra no passo 6). O `pre_ambiente.ps1` não existe (entra no passo 4) | grep `9b` no roteiro; `ls` |
| F11 | O controle negativo da sessão principal (`p1/controle_negativo.txt`) mostra `FFFF.`. Quem passa no HEAD é o `test_codigo_nao_sobrescreve_o_endereco`, como esperado: o HEAD não tem `set_option` e esse teste só tem controle por mutante | arquivo citado |

## 2. Veredito por ponto

1. **`config.toml` (camada 1): conforme.** O teste 1 do plano (`tomllib`, `is_loopback`, `gatherUsageStats is False`) está em `test_web_loopback.py:33-43`. Falha fechada: chave ausente, seção ausente e `""` (ValueError do `ip_address`).
2. **Comando (camada 2): conforme no texto.** `test_web_loopback.py:55-61` cobre toda ocorrência de `streamlit run` nos 3 arquivos, nas formas `--opção valor` e `--opção=valor`, e recusa um segundo valor. `_comandos` corta o comando na crase, no `|` e no fim da linha. As opções escritas fora da crase do comando ficam de fora e o teste falha (fechado).
3. **Lugares (`test_comando_nos_lugares...`): NÃO CONFORME (D1).** O teste falha no próprio tree que devia aprovar (F1, F2). Sem a correção, o m0 do `controle_mutacao.py` falha e toda rodada sai INVÁLIDA.
4. **Código (camada 3): conforme.** `test_web_loopback.py:87-96` varre `app.py` e `src/**/*.py` (AST, sem o docstring do módulo). Recusa qualquer chamada cujo nome seja `set_option` e qualquer constante com `server.address`, `server.port`, `STREAMLIT_SERVER` ou `serverAddress`. Pelo F8, um `st.set_option("server.address", ...)` em tempo de execução nem teria efeito. A camada vale como barreira de intenção.
5. **Camada de ambiente: adiada ao passo 4 (F10).** O plano, na linha 111, põe o teste estático no passo 1, mas o script ainda não existe. Não bloqueia, se o passo 4 incluir o item e o teste.
6. **`OPERACAO.md` §4: impreciso (D2).** A frase "o Streamlit só o lê quando o processo começa na raiz do projeto" é falsa no 1.67 (F7). O erro é conservador, não abre exposição.

## 3. Defeitos e mudança mínima

### D1 (bloqueante): o teste dos lugares lê a tabela errada

A mudança mínima, em `test_web_loopback.py:65-67`: recortar a seção "Passos" antes da regex e recusar um passo repetido, em vez de sobrescrevê-lo:

```python
texto = _ler(ROTEIRO)
passos = texto[texto.index("\n## Passos"):texto.index("\n## Critérios de rollback")]
linhas = {}
for m in re.finditer(r"^\| (3|9) \|.*$", passos, re.MULTILINE):
    assert m.group(1) not in linhas, f"passo {m.group(1)} repetido na tabela de passos"
    linhas[m.group(1)] = m.group(0)
assert set(linhas) == {"3", "9"}, sorted(linhas)
```

(`.*$` com MULTILINE aceita o CRLF que o checkout pode gerar no roteiro.)

Como se prova:
- **Controle negativo:** o código atual falha no tree atual (F1, já medido).
- **Depois da correção:** 5 passed, e o m0 passa.
- **Mutantes que só esse teste mata:** `rot_p3_sem_comando`, `rot_p9_sem_comando` e `rot_rb1_sem_comando`. Removido o comando, não sobra `streamlit run` para o `test_todo...` ver. Uma correção que pegasse a primeira linha 9 da cópia, ou que deixasse de olhar o passo 9, sairia PASSOU no `rot_p9_sem_comando`.

Pela governança, a correção do teste é feita pela sessão principal, em Opus. Não é afrouxamento de expectativa: o teste passa a olhar a linha que o plano manda (`:109`).

### D2 (não bloqueante): texto do `OPERACAO.md` e premissa do R4

- **`OPERACAO.md:51-53`:** trocar por "o Streamlit lê o arquivo da pasta onde o processo começa e, no 1.67, também da pasta do `app.py`. A opção na linha de comando vale de qualquer forma e tem precedência".
- **R4 do plano (`:115`):** subir de outra pasta **não** prova a flag sozinha. O config da pasta do `app.py` também dá `127.0.0.1` (F7), então a prova fica confundida. Para isolar a flag sem expor a porta, a proposta é rodar o R4 com `$env:STREAMLIT_SERVER_ADDRESS = "::1"` **só naquela janela**. É endereço de loopback, então nada fica exposto. Pela F5, a variável vence o arquivo, e só a flag a vence. O listener em `127.0.0.1` prova a flag; em `::1`, prova que a flag não pegou, ainda sem exposição.
- Isso contraria o OK/FALHA do `pre_ambiente.ps1` naquela janela. A precedência entre a variável e a flag é inferência sobre o click (F6). **PENDENTE APROVAÇÃO** (mudança de procedimento do re-ensaio): (a) adotar a variante `::1`; (b) manter o R4 como está e registrar que ele prova o resultado das 3 camadas juntas, não a flag sozinha.

## 4. Ataques considerados

- **Variável no perfil ou no VS Code (`terminal.integrated.env.windows`):** a flag vence (F5, F6), e o `pre_ambiente.ps1` a acusa (passo 4). Residual: o `pre_ambiente` não lê `settings.json`. A flag cobre esse caso.
- **`~/.streamlit/config.toml` global com `0.0.0.0`:** vencido pelo config do projeto e pela flag (F5). Sem ação.
- **8501 ocupada:** `sys.exit(1)` (F9), falha fechada. Um processo antigo em `0.0.0.0:8501` pode coexistir no Windows. A conferência "exatamente um listener" do `OPERACAO.md:55` pega o caso.
- **`docs/CODIGO_COMPLETO_REVISAO.md:1710` ainda traz `streamlit run app.py`:** é foto histórica do código, fora dos 3 arquivos. Residual de cópia por engano. Decisão do responsável: deixar como está ou anotar no arquivo.
- **Pontos cegos do teste de código:** nome de chave como argumento nomeado (`os.environ.update(STREAMLIT_SERVER_ADDRESS=...)`), concatenação de strings e `getattr` dinâmico passam. Pelo F8 e porque o socket abre antes do script, nenhum deles muda o bind. Residual aceito, sem mutante.
- **9b:** a regex dos lugares não pega `| 9b |`. O passo 6 precisa: (i) usar o comando completo no 9b, coberto pelo `test_todo...` se o 9b citar `streamlit run`; (ii) estender o conjunto dos lugares para `{"3", "9", "9b"}`, como o plano diz em `:103`. Registrar no passo 6.

## 5. Mutantes (JSON para o `controle_mutacao.py`)

O guarda (R4) bloqueou a gravação dos `.json` por este agente: o `seguranca` só grava `decisao*.md` e `conferencia*.md`. A sessão principal copia cada bloco abaixo para o arquivo indicado em `p1/`.

Cada `de` foi contado nos alvos do working tree desta conferência e aparece **exatamente 1 vez** (sonda `python -I`, só leitura). Recontar se o roteiro mudar antes da rodada. Todos devem sair DETECTADA, e **só depois do D1**: antes dele, o m0 falha.

O comando para cada alvo traz `--incluir` dos 5 arquivos, porque nenhum deles está no HEAD na forma nova:

```
python -I tools/controle_mutacao.py --tarefa 1.11/ensaio_geral_ajustes/p1 --rotulo <cfg|rot|app|op> --alvo <alvo> \
  --teste tests/test_web_loopback.py --mutacoes-json docs/entregas/1.11/ensaio_geral_ajustes/p1/mut_p1_<...>.json \
  --incluir .streamlit/config.toml --incluir tests/test_web_loopback.py --incluir app.py \
  --incluir docs/OPERACAO.md --incluir docs/entregas/1.11/sqlv2/roteiro_janela.md
```

### `mut_p1_config.json` (alvo `.streamlit/config.toml`)

```json
[
  {"nome": "cfg_address_0000", "de": "address = \"127.0.0.1\"", "para": "address = \"0.0.0.0\""},
  {"nome": "cfg_address_ipv6_todas", "de": "address = \"127.0.0.1\"", "para": "address = \"::\""},
  {"nome": "cfg_address_vazio", "de": "address = \"127.0.0.1\"", "para": "address = \"\""},
  {"nome": "cfg_address_lan", "de": "address = \"127.0.0.1\"", "para": "address = \"192.168.0.10\""},
  {"nome": "cfg_address_apagada", "de": "address = \"127.0.0.1\"", "para": ""},
  {"nome": "cfg_secao_server_renomeada", "de": "[server]", "para": "[servidor]"},
  {"nome": "cfg_porta_8502", "de": "port = 8501", "para": "port = 8502"},
  {"nome": "cfg_porta_apagada", "de": "port = 8501", "para": ""},
  {"nome": "cfg_headless_falso", "de": "headless = true", "para": "headless = false"},
  {"nome": "cfg_telemetria_ligada", "de": "gatherUsageStats = false", "para": "gatherUsageStats = true"},
  {"nome": "cfg_secao_browser_renomeada", "de": "[browser]", "para": "[client]"}
]
```

### `mut_p1_roteiro.json` (alvo `docs/entregas/1.11/sqlv2/roteiro_janela.md`)

```json
[
  {"nome": "rot_p3_sem_porta", "de": "`streamlit run app.py --server.address 127.0.0.1 --server.port 8501` (só loopback", "para": "`streamlit run app.py --server.address 127.0.0.1` (só loopback"},
  {"nome": "rot_p3_address_0000", "de": "`streamlit run app.py --server.address 127.0.0.1 --server.port 8501` (só loopback", "para": "`streamlit run app.py --server.address 0.0.0.0 --server.port 8501` (só loopback"},
  {"nome": "rot_p3_sem_comando", "de": ". A Web sobe, na raiz do projeto, com `streamlit run app.py --server.address 127.0.0.1 --server.port 8501` (só loopback; `docs/OPERACAO.md` §4)", "para": ""},
  {"nome": "rot_p9_sem_address", "de": "A Web, com `streamlit run app.py --server.address 127.0.0.1 --server.port 8501`", "para": "A Web, com `streamlit run app.py --server.port 8501`"},
  {"nome": "rot_p9_porta_8502", "de": "A Web, com `streamlit run app.py --server.address 127.0.0.1 --server.port 8501`", "para": "A Web, com `streamlit run app.py --server.address 127.0.0.1 --server.port 8502`"},
  {"nome": "rot_p9_address_repetido_0000", "de": "A Web, com `streamlit run app.py --server.address 127.0.0.1 --server.port 8501`", "para": "A Web, com `streamlit run app.py --server.address 127.0.0.1 --server.port 8501 --server.address 0.0.0.0`"},
  {"nome": "rot_p9_sem_comando", "de": ". A Web, com `streamlit run app.py --server.address 127.0.0.1 --server.port 8501`", "para": ""},
  {"nome": "rot_rb1_sem_flags", "de": "(a Web com `streamlit run app.py --server.address 127.0.0.1 --server.port 8501`)", "para": "(a Web com `streamlit run app.py`)"},
  {"nome": "rot_rb1_address_igual_0000", "de": "(a Web com `streamlit run app.py --server.address 127.0.0.1 --server.port 8501`)", "para": "(a Web com `streamlit run app.py --server.address=0.0.0.0 --server.port 8501`)"},
  {"nome": "rot_rb1_sem_comando", "de": " (a Web com `streamlit run app.py --server.address 127.0.0.1 --server.port 8501`)", "para": ""},
  {"nome": "rot_linha_9b_sem_flags", "de": "| **sim (v2)** | `j9_gate_ligado.txt` |", "para": "| **sim (v2)** | `j9_gate_ligado.txt` |\n| 9b | Kill de prova: a Web sobe com `streamlit run app.py` | | | |"}
]
```

### `mut_p1_app.json` (alvo `app.py`)

```json
[
  {"nome": "app_doc_sem_flags", "de": "streamlit run app.py --server.address 127.0.0.1 --server.port 8501", "para": "streamlit run app.py"},
  {"nome": "app_doc_sem_porta", "de": "--server.address 127.0.0.1 --server.port 8501", "para": "--server.address 127.0.0.1"},
  {"nome": "app_doc_address_0000", "de": "--server.address 127.0.0.1", "para": "--server.address 0.0.0.0"},
  {"nome": "app_set_option_address", "de": "st.set_page_config(", "para": "st.set_option(\"server.address\", \"0.0.0.0\")\nst.set_page_config("},
  {"nome": "app_config_set_option_porta", "de": "st.set_page_config(", "para": "from streamlit import config as _st_cfg\n_st_cfg.set_option(\"server.port\", 8502)\nst.set_page_config("},
  {"nome": "app_environ_address", "de": "st.set_page_config(", "para": "os.environ[\"STREAMLIT_SERVER_ADDRESS\"] = \"0.0.0.0\"\nst.set_page_config("},
  {"nome": "app_environ_setdefault_porta", "de": "st.set_page_config(", "para": "os.environ.setdefault(\"STREAMLIT_SERVER_PORT\", \"8502\")\nst.set_page_config("}
]
```

(`app.py` está em CRLF. O `\n` inserido continua sendo Python válido, e o teste só faz o parse.)

### `mut_p1_operacao.json` (alvo `docs/OPERACAO.md`)

```json
[
  {"nome": "op_sem_address", "de": "`streamlit run app.py --server.address 127.0.0.1 --server.port 8501`. Abrir", "para": "`streamlit run app.py --server.port 8501`. Abrir"},
  {"nome": "op_sem_porta", "de": "`streamlit run app.py --server.address 127.0.0.1 --server.port 8501`. Abrir", "para": "`streamlit run app.py --server.address 127.0.0.1`. Abrir"},
  {"nome": "op_sem_flags", "de": "`streamlit run app.py --server.address 127.0.0.1 --server.port 8501`. Abrir", "para": "`streamlit run app.py`. Abrir"},
  {"nome": "op_address_0000", "de": "`streamlit run app.py --server.address 127.0.0.1 --server.port 8501`. Abrir", "para": "`streamlit run app.py --server.address 0.0.0.0 --server.port 8501`. Abrir"},
  {"nome": "op_porta_8502", "de": "`streamlit run app.py --server.address 127.0.0.1 --server.port 8501`. Abrir", "para": "`streamlit run app.py --server.address 127.0.0.1 --server.port 8502`. Abrir"},
  {"nome": "op_comando_apagado", "de": "Comando, na raiz do projeto: `streamlit run app.py --server.address 127.0.0.1 --server.port 8501`.", "para": "Comando, na raiz do projeto: o do roteiro."}
]
```

As linhas de conferência do `OPERACAO.md:54-55` (variável ausente, um único listener, sem "Network URL") não têm teste. São procedimento manual, provado no R4. Um mutante que as apague sairia PASSOU, por isso ficou fora dos JSON.

## 6. Pendências do responsável

- **PENDENTE APROVAÇÃO:** a variante do R4 com `STREAMLIT_SERVER_ADDRESS = "::1"` só na janela do R4 (D2), opção (a) ou (b).
- **Decisão do responsável:** o `docs/CODIGO_COMPLETO_REVISAO.md:1710` (manter a foto histórica ou anotá-la).
- **Para a sessão principal:** corrigir o D1 (Opus); ajustar o texto do D2 no `OPERACAO.md`; levar o 9b e o teste do `pre_ambiente` aos passos 6 e 4.
