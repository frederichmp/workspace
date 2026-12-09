# Conferência C7 do P5 (1.11-b7), fiação e mapa do §2

- Quem confere: `seguranca`, modelo claude-opus-5-5. Só leitura, sem Oracle e sem pytest.
- Base: `main`, HEAD `2cb6f9a`. Pedido: C013 (P5.1 a P5.3), plano §3 "P5" (`docs/plans/1.11-b7.md:251-262`) e §9.2.
- Objeto: `git diff -- .claude/agents docs/PROCESSO.md` (3 arquivos, +10/-6), `tests/test_fiacao_b7.py` (novo, 116 linhas) e as provas em `p5/`.

## Veredito: NÃO CONFORME, só no teste (item 5)

A mudança da fiação está conforme nos itens 1 a 4. O que falta é o teste do frontmatter do `mecanico.md`, que este passo edita (R1). Com o R1 feito, a sessão principal fecha sem outra C7. O R2 é recomendado e fica para o coordenador decidir.

## Fatos verificados agora

| # | Ponto | Prova | Veredito |
|---|---|---|---|
| 1 | Frontmatter igual | Os hunks começam em `verificador.md:25` e `mecanico.md:23`, depois do `---` de fechamento. O `seguranca.md`, o `settings.json` e o `guarda_agentes.py` têm hash igual antes e depois (`hash_fiacao_antes.txt` = `hash_fiacao_depois_edicao.txt` = sha256 de agora). | CONFORME |
| 1a | "Antes" = HEAD | O sha256 do blob de `2cb6f9a` com CRLF dá `37afcf…` (mecanico) e `3d10c6…` (PROCESSO). O blob LF dá `b3a965…` (verificador). `git ls-files --eol`: mecanico `w/crlf`, verificador `w/lf`. Fim de linha sem mudança. | CONFORME |
| 2 | Papéis x §5 | Disparo (`verificador.md:29-31`) = §5 item 2 (`PROCESSO.md:170`). Leitura com mtime e HEAD (`:33`) = item 4 (`:172`). Duração, razão e 75% (`:34`) = item 5 (`:173`). Itens 1 (rótulo), 3 (espera) e 6 (quem fecha) são da sessão e não entram no agente, o que está correto. Sem espera no disparo: "sem esperar, sem ler as saídas, sem Monitor e sem `sleep`" e "O disparo não roda de novo" (`:31`). Sem execução do script na leitura: "nunca roda o script" (`:32`). Ver o R2. | CONFORME |
| 3 | Escopo | Mudou só o texto pedido em `1.11-b7.md:253-257`. Nenhuma ferramenta, allowlist ou permissão. | CONFORME |
| 4 | Lançador | `PROCESSO.md:40` ("Pontos de entrada") e `mecanico.md:26`. O arquivo `tools/preparar_entrada_web.ps1` existe. | CONFORME |
| 5 | Testes e mutantes | Controle negativo em `2cb6f9a`: 7 failed, 1 passed. O que passa é o invariante do frontmatter, como esperado. Mutantes: 11/11, 1/1 e 1/1 DETECTADA, m0 OK. Falta o frontmatter do `mecanico.md`: `Grep` de `maxTurns\|onFailure\|mecanico\.md` em `tests/` não acha asserção sobre ele. | **NÃO CONFORME (R1)** |

**Sonda do guarda** (`gs.decidir`, perfil `verificador`, só texto): `git rev-parse HEAD`, `stat -c %Y`, `Get-Item … LastWriteTime`, `head -3` e o próprio `verificacao_padrao.py` dão `(False, '')`, ou seja, nenhum é bloqueado. A leitura consegue conferir HEAD e mtime. Em compensação, o "nunca roda o script" da leitura é só texto: o guarda não o impõe.

## As duas regras declaradas como "só restritivas"

- **"Pedido sem o papel: PARE e peça." (`verificador.md:28`):** restritiva, confirmado. Fecha o modo de falha original, em que uma delegação só fazia disparo e leitura e estourava o teto. O efeito é recusa. O mutante `M_P5_SEM_PAPEL_SEGUE` é DETECTADA.
- **"Pare e informe" (`verificador.md:41`):** misto, e a declaração é inexata. O trecho "ou o `<rotulo>.md` da leitura trouxer PARE ou NÃO VERIFICADO" é restritivo. O "salvo o segundo plano do disparo" é exceção, mas equivale ao `PROCESSO.md:170` e não abre nada: o disparo não espera nem roda de novo de qualquer forma. Aceito como está. Este ponto não tem mutante próprio, mas a asserção da frase inteira (`test_fiacao_b7.py:99-103`) cai no controle negativo.

## Ataque (falha fechada?)

- **Saída velha ou de outro commit (TOCTOU da leitura):** são três barreiras. O rótulo livre (`PROCESSO.md:169`), a recusa do script em sobrescrever (`:162`) e o mtime mais o HEAD (`verificador.md:33`). Falha fechada.
- **Script morto ou interrompido** (teto de 600 s da ferramenta < `TIMEOUT_PYTEST` = 900, em `tools/verificacao_padrao.py:41`): o `.md` é o último arquivo gravado (`PROCESSO.md:171`, que cita `verificacao_padrao.py:429-447`; não reconferido aqui, porque está fora da lista). Sem `.md` novo, a leitura dá NÃO VERIFICADO. Falha fechada.
- **Leitura que roda o script de novo:** o texto proíbe e o guarda não barra. Com o mesmo rótulo, o script recusa e sai com código 2, o que é falha fechada. Com rótulo novo, roda. Residual R3.
- **Hora do disparo em minutos:** se a sessão citar só hora e minuto, a checagem do mtime fica mais frouxa. Hoje é compensada pelo rótulo livre. Recomendo citar com segundos (inferência).

## Mudança mínima

- **R1 (obrigatório):** em `tests/test_fiacao_b7.py`, criar `FRONTMATTER_MECANICO`, copiado literal de `git show 2cb6f9a:IA/PERSONAL_AGENT/.claude/agents/mecanico.md` (do 1º `---` ao 2º), e o teste `assert _ler(".claude","agents","mecanico.md").startswith(FRONTMATTER_MECANICO)`.
  - O `_ler` já normaliza CRLF.
  - Mutantes: `M_P5_MECANICO_FERRAMENTA_A_MAIS` (`tools: Read, Edit, Write, Grep, Glob, Bash, PowerShell` mais `, NotebookEdit`) e `M_P5_MECANICO_MAXTURNS_MAIOR` (`maxTurns: 45` para `90`). Os dois devem dar DETECTADA.
  - É um invariante: passa em `2cb6f9a`, e quem prova o teste são os mutantes.
- **R2 (recomendado; PENDENTE decisão do coordenador por causa do P5.1, porque é regra de agente, embora restritiva):** em `verificador.md:35`, as "checagens próprias do plano" da leitura usam só leitura (Read, Grep, git da lista de leitura), nunca pytest nem o script.
  - Hoje o `:32` diz "só lê" e o `:35` manda executar "num só comando". Um Haiku pode ler o "0 failed" da tabela do plano (`1.11-b7.md:284`) e rodar o pytest na leitura.
  - Teste: asserção da frase e um mutante que a remove.

## Residuais e decisões

- **R3:** a proibição de execução na leitura é só textual. O guarda não distingue os papéis. Residual aceito, ou item de backlog junto com a allowlist do OBS3 do C012.
- **Plano ambíguo:** o `1.11-b7.md:261` e o `:284` dizem "muda só `verificador.md` e `mecanico.md`", mas o `:257` manda mudar o `PROCESSO.md` §2 e o P5.2 inclui o PROCESSO no hash. A mudança no PROCESSO está prevista e não é falha.
- **Commit:** a mensagem do plano (`:262`, `chore(agentes): …`) difere da do C013 P5.4 (`docs(processo): …`). Fica com o coordenador.
- **Descrição do `verificador.md` (`:3`):** continua dizendo "roda tools/verificacao_padrao.py". Fica igual de propósito, porque o frontmatter precisa ficar igual.
- **Lista do `mecanico`:** a proteção dos arquivos do §2 é textual. A sonda `gs.decidir('mecanico','Write',…)` não bloqueia o lançador nem o `app.py`. Essa condição já existia antes e o P5 não a muda.
