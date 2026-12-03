# Conferência do passo 3 (AJ9), plano `1.11-ensaio-geral-ajustes`

- Quem confere: subagente `seguranca`, modelo claude-opus-5-5. Só leitura; não rodou pytest nem o controle.
- Base: HEAD 547783d + diff não commitado em `app.py`, `src/main.py` e `tests/test_carga_env_entrada.py` (conferido agora com `git diff`).
- Veredito: **CONFORME**. A mudança é a do plano §4 passo 3 (`docs/plans/1.11-ensaio-geral-ajustes.md:160-168`). A expectativa alterada dos K6-T4 e K1-T11 foi **transposta com a mesma força**: antes casava a linha exata T, agora casa a linha exata T + canal. Não ficou mais fraca. Há uma sugestão opcional, não bloqueante (§4), que a deixa estritamente mais estrita.

## 1. Diff de produção (verificado)

| Ponto | Fato (`arquivo:linha`) | Veredito |
|---|---|---|
| Log da Web | `app.py:163` `_log_carga.warning(_AVISO_KILL_HABILITADO + " Canal: WEB")` | conforme o plano:163 |
| Log da CLI | `src/main.py:156` `... + " Canal: CLI")` | conforme |
| Tela da Web sem canal | `app.py:694` `st.warning(_AVISO_KILL_HABILITADO)` intacto | conforme |
| stderr da CLI sem canal | `src/main.py:157` `print(f"[Sistema]: AVISO: {_AVISO_KILL_HABILITADO}", ...)` intacto | conforme |
| Constante intacta | `src/main.py:53-56`, `app.py:67-70`, dentro do bloco carga-env (`main.py:29-121`, `app.py:43-135`) | conforme; as linhas alteradas (156/163) ficam fora do bloco, então o `test_t1_bloco_carga_env_identico_nas_entradas` (`tests/...:725`) não é afetado |
| Destino do log | `basicConfig` com dois `FileHandler` de `auditoria_oracle.log` (`main.py:128-136`, `app.py:141-149`), sem `StreamHandler` | o canal vai só para o arquivo, que as duas entradas compartilham; é ali que o AJ9 desambigua CLI × Web |
| Uma vez por processo | `if _CARREGOU_AGORA` (`main.py:140`, `app.py:152`) | os reruns e as abas da Web não repetem a linha; `test_k6_t4_web_aviso_de_habilitado_em_todo_rerun` (`:804-808`) prova 1 linha de log em 2 runs |
| Nenhum outro "Canal" | Grep em `app.py` e `src/`: só `app.py:163` e `main.py:156` | o `"Canal:" not in stderr` do teste novo não tem falso positivo de outra origem |

Não há SQL, credencial nem conexão no diff. O texto é fixo, sem valor de variável (o nível de exposição não muda).

## 2. Expectativa alterada (K6-T4 e K1-T11)

**Fato:** `avisos` é uma lista de mensagens (`tests/...:260`), e `.count` faz a igualdade exata do elemento (`:758`). Por isso a premissa do plano em `:165`, "continuam valendo porque o texto continua contido na linha", está **errada**. A saída fornecida confirma: `p3/pytest_antes_expectativa.txt:97-99` mostra `count(T) == 0` com a lista `[T + ' Canal: WEB']`, e os 5 K6-T4 falharam. A alteração era necessária. Fica registrada como divergência do plano, coberta pela autorização "pode aplicar" citada no pedido. Não verifiquei a autorização na fonte (L2).

Comparação, linha por linha:

- `_contagem_aviso_k6` (`:751-763`): para o aviso de habilitado, o log passa a casar `T + " Canal: " + _CANAL[entrada]`, com igualdade exata. A saída (stderr e tela) continua casando T. Para o aviso de descarte, nada muda.
- K6-T4 (`:800`, `(1, 1)`): antes era "exatamente uma linha == T", agora é "exatamente uma linha == T+canal certo". Tem a mesma forma e a mesma força, e passou a exigir também o canal certo. Os mutantes "canal trocado", "canal removido" e "sufixo duplicado" são pegos (§3).
- Rerun da Web (`:808`): `count(T + " Canal: WEB") == 1`. É a mesma transposição.
- K1-T11 (`:784` e `:789`, `(0, 0)`): antes "nenhuma linha == T", agora "nenhuma linha == T+canal certo". Nesses cenários o ramo não executa. A proteção real contra habilitar sem querer está no `ops_kill_pkg_versao` (`:782` e `:787`) e no `na_saida`, que não mudou. **Inferência:** as duas formas são cegas a variantes diferentes da que casam (a antiga não via T+canal; a nova não vê T puro nem o canal errado). Não ficou mais fraca para nenhum mutante realista, porque mover a linha para fora do `if` leva o canal junto.
- Os 2 K1-T11 passam no código antigo e no novo (`p3/controle_negativo.txt`: 7 falhas e 2 aprovados). Isso é o esperado: o teste não depende do AJ9.

**Teste novo** (`:813-828`): exige `variantes == [esperado]`, onde `variantes` são as linhas que começam com T. Isso pega o canal ausente, o trocado, o duplicado e a linha extra. Na CLI, exige `count(f"...{T}\n") == 1` (a linha exata) e nenhum `"Canal:"` no stderr. Na Web, exige 1 `st.warning` com T e nenhum `"Canal:"` na tela. Controle negativo fornecido: o `[cli]` e o `[web]` falham no código antigo (`p3/controle_negativo.txt`). O run atual dá 47 aprovados (`p3/pytest_carga_env.txt`).

## 3. Mutantes (não rodados; o "de" ocorre uma vez em cada alvo)

Sonda em memória (`python -I`, sem gravar no repositório): os 14 mutantes têm `ocorrencias=1`, compilam e preservam o CRLF (`app.py` 974/974 e `main.py` 527/527 CRLF/LF). Todo "de" ocupa uma linha só, sem `\n`. Os mutantes de linha extra usam `;` na mesma linha. Os resultados esperados são **inferência**, que o controle tem de confirmar.

### Alvo `app.py`

```json
[
 {"nome": "M_AJ9_APP_CANAL_TROCADO", "de": "_AVISO_KILL_HABILITADO + \" Canal: WEB\")", "para": "_AVISO_KILL_HABILITADO + \" Canal: CLI\")"},
 {"nome": "M_AJ9_APP_CANAL_REMOVIDO", "de": "_AVISO_KILL_HABILITADO + \" Canal: WEB\")", "para": "_AVISO_KILL_HABILITADO)"},
 {"nome": "M_AJ9_APP_CANAL_DUPLICADO", "de": "_AVISO_KILL_HABILITADO + \" Canal: WEB\")", "para": "_AVISO_KILL_HABILITADO + \" Canal: WEB Canal: WEB\")"},
 {"nome": "M_AJ9_APP_LOG_DUPLICADO_PURO", "de": "_AVISO_KILL_HABILITADO + \" Canal: WEB\")", "para": "_AVISO_KILL_HABILITADO + \" Canal: WEB\"); _log_carga.warning(_AVISO_KILL_HABILITADO)"},
 {"nome": "M_AJ9_APP_LOG_DOIS_CANAIS", "de": "_AVISO_KILL_HABILITADO + \" Canal: WEB\")", "para": "_AVISO_KILL_HABILITADO + \" Canal: WEB\"); _log_carga.warning(_AVISO_KILL_HABILITADO + \" Canal: CLI\")"},
 {"nome": "M_AJ9_APP_CANAL_NA_TELA", "de": "st.warning(_AVISO_KILL_HABILITADO)", "para": "st.warning(_AVISO_KILL_HABILITADO + \" Canal: WEB\")"},
 {"nome": "M_AJ9_APP_CONSTANTE", "de": "\"Windows). Confira se é intencional.\"", "para": "\"Windows). Confira se é intencional. Canal: WEB\""}
]
```

### Alvo `src/main.py`

```json
[
 {"nome": "M_AJ9_MAIN_CANAL_TROCADO", "de": "_AVISO_KILL_HABILITADO + \" Canal: CLI\")", "para": "_AVISO_KILL_HABILITADO + \" Canal: WEB\")"},
 {"nome": "M_AJ9_MAIN_CANAL_REMOVIDO", "de": "_AVISO_KILL_HABILITADO + \" Canal: CLI\")", "para": "_AVISO_KILL_HABILITADO)"},
 {"nome": "M_AJ9_MAIN_CANAL_DUPLICADO", "de": "_AVISO_KILL_HABILITADO + \" Canal: CLI\")", "para": "_AVISO_KILL_HABILITADO + \" Canal: CLI Canal: CLI\")"},
 {"nome": "M_AJ9_MAIN_LOG_DUPLICADO_PURO", "de": "_AVISO_KILL_HABILITADO + \" Canal: CLI\")", "para": "_AVISO_KILL_HABILITADO + \" Canal: CLI\"); _log_carga.warning(_AVISO_KILL_HABILITADO)"},
 {"nome": "M_AJ9_MAIN_LOG_DOIS_CANAIS", "de": "_AVISO_KILL_HABILITADO + \" Canal: CLI\")", "para": "_AVISO_KILL_HABILITADO + \" Canal: CLI\"); _log_carga.warning(_AVISO_KILL_HABILITADO + \" Canal: WEB\")"},
 {"nome": "M_AJ9_MAIN_CANAL_NO_STDERR", "de": "print(f\"[Sistema]: AVISO: {_AVISO_KILL_HABILITADO}\", file=sys.stderr)", "para": "print(f\"[Sistema]: AVISO: {_AVISO_KILL_HABILITADO} Canal: CLI\", file=sys.stderr)"},
 {"nome": "M_AJ9_MAIN_CONSTANTE", "de": "\"Windows). Confira se é intencional.\"", "para": "\"Windows). Confira se é intencional. Canal: CLI\""}
]
```

### Resultado esperado (inferência)

| Mutante (nos dois alvos) | K6-T4 (`:794` e `:804`) | AJ9 (`:815`) | T1 bloco (`:725`) | Esperado |
|---|---|---|---|---|
| CANAL_TROCADO, CANAL_REMOVIDO, CANAL_DUPLICADO | falha (contagem exata no log = 0) | falha | passa | DETECTADO |
| LOG_DUPLICADO_PURO, LOG_DOIS_CANAIS | **passa** (a linha com o canal certo continua 1) | falha (`variantes` com 2 itens) | passa | DETECTADO, só pelo AJ9 |
| APP_CANAL_NA_TELA | falha (`warning_tela.count(T)` = 0) | falha | passa | DETECTADO |
| MAIN_CANAL_NO_STDERR | **passa** (`:760` conta T por substring) | falha (`\n` e `"Canal:"`) | passa | DETECTADO, só pelo AJ9 |
| CONSTANTE | falha (no log) | falha | falha (constante dentro do bloco) | DETECTADO |

Se algum desses ficar SOBREVIVENTE, é achado: pare e reporte. Não ajuste o teste.

## 4. Sugestão opcional (não bloqueante; é decisão da sessão principal com o responsável)

Hoje o K6-T4 deixa sobreviver 4 dos 14 mutantes (linha extra no log e canal no stderr), e quem os pega é só o AJ9. Para que o helper fique estritamente mais estrito que a forma antiga e que a atual, troque em `_contagem_aviso_k6`:

```python
    if texto == TEXTO_KILL_HABILITADO:
        texto_log = texto + " Canal: " + _CANAL[entrada]
        variantes = [a for a in dados["avisos"] if a.startswith(texto)]
        no_log = len(variantes) if all(v == texto_log for v in variantes) else variantes
    else:
        no_log = dados["avisos"].count(texto)
    ...
        na_saida = dados["stderr"].count(f"[Sistema]: AVISO: {texto}\n")
```

Com isso, o `(0, 0)` do K1-T11 recusa qualquer variante de T no log, e o `(1, 1)` exige uma só. Controle negativo: com a mudança, `M_AJ9_*_LOG_DUPLICADO_PURO`, `*_LOG_DOIS_CANAIS` e `M_AJ9_MAIN_CANAL_NO_STDERR` passam a falhar também no K6-T4; no código atual sem a mudança, eles passam no K6-T4. O `\n` vale também para o aviso de descarte. A sessão principal tem de confirmar que o `print` dele termina em `\n` (`main.py:154`, `print` padrão) e que o modo texto do `subprocess` converte CRLF (`:317`, `text=True`). Ainda é alteração de expectativa, embora para mais estrita: registre na lista de alterações.

## 5. Residuais e pendências

- **Divergência do plano:** a premissa em `:165` está errada (§2). Registre no GOVERNANCA_LOG do passo, junto com a autorização citada.
- **Bloqueio do guarda (R2) duas vezes**, nos Grep com glob negado (`!docs/entregas/**` na raiz e `!entregas/**` em `docs/`), lidos pelo guarda como busca sobre o `.env`. Não contornei. Por isso **não verifiquei** se algum roteiro ou documento (o roteiro do R4, passos 5 e 8) busca a linha exata do aviso de habilitado no `auditoria_oracle.log` com âncora no fim. A sessão principal deve conferir com `Grep "HABILITADO nesta subida"` em `docs/` sem glob negado. Uma busca ancorada no ponto final deixaria de achar a linha nova.
- O canal é um literal fixo por arquivo de entrada. Outro lançador que importe `app.py` ou `main.py` herda o canal do arquivo. Residual aceitável, já que o plano só quer distinguir CLI e Web.
- Não há item de privilégio, pacote, `registry/` ou lista de protegidos neste passo.
