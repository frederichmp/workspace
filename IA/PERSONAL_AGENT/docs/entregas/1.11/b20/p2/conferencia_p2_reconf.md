# Reconferência da C7 do P2, plano `1.11-b20` (AJ1, AJ2, S1, S2)

- Modelo: claude-opus-5-5 (subagente `seguranca`). Data: 2026-12-11. Base: HEAD `bd72646` mais o working tree.
- Status: **CONFORME**. Os critérios (a), (b) e (c) estão atendidos. O AJ3 é só de redação e não bloqueia.

## Estado conferido agora [C]

- Hash: o `tools/guarda_agentes.py` continua `cdca1d73…` e é igual ao de `hash_fiacao_antes_reconf.txt`, então o guarda não mudou. O `verificador_leitura.md` é `2dd45ca2…` e o `verificador.md` é `5293b861…`, os mesmos valores do arquivo de hash.
- `git diff --stat` dos rastreados não mudou desde a 1ª C7 (`verificador.md`, `PROCESSO.md` e `test_fiacao_b7.py`).
- Corroboração: `env -u ORACLE_SANDBOX PYTHONDONTWRITEBYTECODE=1 <pythoncore-3.15>/python.exe -m pytest -q -p no:cacheprovider tests/test_fiacao_b20.py tests/test_fiacao_b7.py` deu 34 passed.
- Saídas fornecidas:
  - `subconjunto_p2b.txt`: 526 passed, com o comando na 1ª linha (fecha a E4);
  - `pytest_p2.txt`: 2766 passed, 32 skipped, rc 0;
  - `sonda_s1.txt`: 29 casos, 0 divergências.

## (a) O texto da seção confere com o guarda e com a S2

- `verificador_leitura.md:37`: "Uma parte barrada barra o comando inteiro". Confere com `guarda_agentes.py:1819-1832`, que devolve o bloqueio no primeiro comando fora da lista.
- As formas recomendadas em `:38-40` são LIVRE:
  - `;`, `&&`, `>` e `>>` com `O=` literal;
  - `ls -l --time-style=full-iso` com glob em argumento (o H1 só olha o nome do comando, `:1824`);
  - `stat -c '%y %n'`;
  - `head` e `tail`.

  Isso está provado por `test_fiacao_b20.py:144-151` e `:178-180` (6 casos) e por `sonda_s1.txt` (14 casos Bash LIVRE).
- `:41`: o script se lê pela ferramenta Grep. Read e Grep do script dão LIVRE na S1.
- `:43`: `sed`, `date`, `for`, `{ ...; }`, `cd`, `diff`, `sort`, `find` e `test` não passam. Confere com o `SO_TEXTO` (`guarda_agentes.py:1569-1572`), com a S1 (8 deles dão R6L) e com `test_fiacao_b20.py:153-161` (`cd` incluído). A palavra pytest em `echo` de rótulo também barra (`:1807-1809`, teste `:157`).
- `:26` (AJ2) está alinhada com `:48`: as duas dizem NÃO VERIFICADO, e o teste `:112-113` cobre.
- **AJ3 (redação, opcional):** `:43` diz que todos "já pararam leituras reais do C8". Na S2 (`sonda_s2_c8_leitura.txt:6-11`) o motivo do bloqueio foi `sed`, `date` e `for`. `{ ...; }` e `cd` aparecem em comandos reais barrados (`:21-24`), mas não foram o 1º motivo. `diff`, `sort`, `find` e `test` não aparecem na S2, só na S1. Sugestão de texto: "Não passam (`sed`, `date` e `for` já pararam leituras reais do C8): …", ajustando a asserção de `test_fiacao_b20.py:173-174`. Não muda o comportamento: os 9 são de fato barrados.

## (b) Todo bloqueio real da S2 tem alternativa no corpo

| Bloqueio real (S2) | Qtd | Alternativa no corpo |
|---|---|---|
| nome do script citado (`grep TIMEOUT_PYTEST tools/verificacao_padrao.py`) | 3 | ferramenta Grep, `:31` e `:41` |
| pytest em `echo` de rótulo | 2 | `echo "--- resumo"`, `:43` |
| `sed -n a,bp` | 2 | Read com `offset`/`limit`, ou `head`/`tail`, `:40` |
| `date -d` (conversão da hora do disparo) | 1 | comparar pela leitura, sem converter, `:39` |
| `for` sobre os arquivos para `stat` | 1 | um `stat -c '%y %n'` com todos os arquivos, `:39` |
| formas secundárias nos mesmos comandos: `$(...)`, `cd`, `{ ...; } > f` | - | `:34` (substituição), `:32` (sem `cd`), `:38` (`;` e `>>`) |

Nenhum bloqueio real fica sem alternativa. O R2 da S2 (1 caso) já era barrado no `verificador`.

## (c) As asserções novas não enfraquecem nada

- `test_fiacao_b20.py`: só acréscimos, que são a seção, 6 casos LIVRE e 7 casos R6L, com o rótulo do bloqueio exigido em `:186`. A única troca, `:112-113` (AJ2), é numa asserção nova deste mesmo P2, ainda não commitada, e acompanha a mudança de texto pedida pela C7.
- `test_fiacao_b7.py`: sem mudança desde a 1ª C7, e a análise da DEC2 em `conferencia_p2.md` §4 continua valendo.
- Controle negativo v2 [saída fornecida]:
  - em `255c70b`: 19 failed, 15 passed. Bate com 8 do b7 sem mudança, mais o teste de consistência de perfis, mais as 6 formas LIVRE (o R6L não existe ali);
  - em `bd72646`: 13 failed, 21 passed. As 13 formas de guarda passam porque o R6L já está no P1, e a prova delas é a mutação.
- Mutação (`mut_aj1.md`): 6/6 DETECTADA. Tirar `head`, `stat` ou `ls` do `SO_TEXTO` é detectado, e pôr `date`, `sed` ou `cd` nele também. As formas do corpo ficam presas ao guarda nos dois sentidos (L23 e L43).

## Residuais

- O AJ3 acima, só de redação.
- Seguem valendo os registros E1 a E3 de `conferencia_p2.md` para o §9 do plano. Para eles não decido.
