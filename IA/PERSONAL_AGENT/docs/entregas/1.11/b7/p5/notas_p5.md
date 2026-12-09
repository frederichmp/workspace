# P5 do plano 1.11-b7: verificador no C8 em duas delegações e o lançador no mapa do §2

Feito pela sessão principal (claude-opus-5-5) em 2026-12-09, sobre `2cb6f9a`. Liberado pelo C013 (ACAO1, P5.1 a P5.4). Nenhum subagente gravou na fiação (R5); a C7 é do `seguranca`, só leitura.

## O que mudou

- **`.claude/agents/verificador.md`**, só a Sequência e uma linha do "Pare e informe". O frontmatter (modelo, ferramentas, `maxTurns`, hook) ficou igual.
  - **Papéis:** a Sequência ganha os dois papéis do `docs/PROCESSO.md` §5, e o pedido diz qual é o desta chamada.
  - **Disparo:** um comando, com timeout 600000. O segundo plano é o esperado. O agente devolve o status e a hora do disparo sem esperar, sem ler, sem Monitor e sem `sleep`, e não roda de novo.
  - **Leitura:** só lê, nunca roda o script. Confere o mtime contra o disparo e o HEAD da 3ª linha do `<rotulo>.md`. Reporta a duração e a razão com o `TIMEOUT_PYTEST`, com alerta acima de 75% (L114). As checagens do plano passam para esse papel.
  - **Saíram** "em primeiro plano", "nunca em segundo plano" e "cerca de 5 min" (R1 da C7 do P1 do `1.11-c8-timeout`).
  - **Regras novas, só restritivas e declaradas:** "Pedido sem o papel: PARE e peça." Na linha do código 2, o segundo plano do disparo deixa de ser PARE, e o status do `<rotulo>.md` da leitura passa a ser.
- **`docs/PROCESSO.md` §2, "Pontos de entrada":** o lançador da entrada da Web, `tools/preparar_entrada_web.ps1`.
- **`.claude/agents/mecanico.md`:** o mesmo lançador na lista do §2.
- **`tests/test_fiacao_b7.py` (novo):** 9 testes, só com asserções novas. O 9º, do frontmatter do `mecanico.md`, entrou pelo R1 da C7. Os testes antigos da guarda, da verificação e do controle de mutação passam sem mudança: 1022 passed com os 8 primeiros, antes do R1 (o 9º entra na suíte).

## Provas

| Item | Resultado | Arquivo |
|---|---|---|
| Controle negativo (`2cb6f9a`) | 7 failed, 2 passed. Os que passam são os dois de frontmatter igual, como devem | `controle_negativo.txt` |
| Mutantes do `verificador.md` | m0 OK; 11 de 11 DETECTADA: modelo, ferramenta a mais, `maxTurns`, hook sem bloqueio, disparo que espera, volta do primeiro plano, leitura sem HEAD, sem mtime, rodando o script, sem a razão do teto, sem papel e segue | `mut_verificador.md` |
| Mutantes do mapa e do `mecanico.md` | 1 de 1 e 3 de 3 DETECTADA (lançador, ferramenta a mais `NotebookEdit`, `maxTurns` 45→90) | `mut_processo.md`, `mut_mecanico.md` |
| C7 do `seguranca` (claude-opus-5-5) | NÃO CONFORME só no item 5, por faltar o teste do frontmatter do `mecanico.md`. O R1 foi aplicado: teste, controle negativo e os três grupos de mutantes refeitos. Com o R1 feito, fecha sem outra C7 | `conferencia_p5.md` |
| Hash da fiação antes e depois da C7 | igual | `hash_fiacao_antes_c7.txt`, `hash_fiacao_depois_c7.txt` |
| Suíte inteira (texto final) | 2157 passed (2148 + 9), 32 skipped, 0 failed, 358,15 s (39,8% do teto de 900 s) | `pytest_p5.txt` |
| Greps do PROCESSO §5 | iguais aos do P4; teste novo sem achado | `greps.txt` |
| Hash da fiação e do PROCESSO antes e depois da edição | mudam só `verificador.md`, `mecanico.md` e `PROCESSO.md` | `hash_fiacao_antes.txt`, `hash_fiacao_depois_edicao.txt`, `diff_fiacao.diff` |

## Incidente da 1ª suíte [C], corrigido

A 1ª suíte do P5 (12:01:42 a 12:07:33, 347,91 s) deu 68 failed e 28 errors, todos por `ModuleNotFoundError` de `tools.oracle_dba` e `tools.os_tools`.

- **Causa:** o teste novo fazia `import tools.verificacao_padrao`. Isso registrava o pacote `tools/` da raiz no `sys.modules` e escondia o `src/tools` de todos os testes que rodavam depois dele.
- **Por que não apareceu antes:** as rodadas dirigidas e os mutantes não tinham nenhum teste de app depois do arquivo novo.
- **Correção:** carregar o script por `importlib.util.spec_from_file_location`, como faz o `tests/test_verificacao_padrao.py`. A asserção não mudou.
- **Prova da correção:** rodar o teste novo seguido de um teste da Web dá 10 passed. O controle negativo e os mutantes foram refeitos depois da correção, com os mesmos resultados. A saída da rodada com falha ficou no bruto (`suite_p5.txt`).
- **Lição para o fechamento:** teste novo não importa `tools.*` da raiz; carrega pelo caminho. Antes da suíte, rodar o arquivo novo junto de um teste que use o `src/tools`.

## Fora do P5 (P5.1)

- A allowlist de grep do `seguranca` e do `verificador` (OBS3 do C012) segue no backlog.
- **[I]:** o `mecanico.md` ainda diz "a suíte leva cerca de 5 min" e "Sempre em primeiro plano, com timeout 600000". A suíte leva hoje de 7 a 15 min. Fica fora do escopo aprovado; vai como item de backlog.

## Da C7 para o coordenador

- **R2 (recomendado; PENDENTE com o coordenador, pelo P5.1):** as checagens do plano no papel de leitura só com leitura (Read, Grep e git da lista de leitura), nunca pytest nem o script. É uma regra de agente além do plano, embora restritiva, e por isso não foi aplicada.
- **R3, residual:** o "nunca roda o script" da leitura é só texto, porque o guarda não distingue os papéis. Com o mesmo rótulo, o script recusa e falha fechado. Pode ir ao backlog com a allowlist do OBS3 do C012.
- **Plano ambíguo, sem falha:** o `1.11-b7.md` §3 P5 e a tabela do §4 dizem que mudam só o `verificador.md` e o `mecanico.md`, mas o mesmo P5 manda mudar o mapa do `PROCESSO.md` §2.
- **Mensagem do commit:** vale a do C013 (P5.4), `docs(processo): agentes e mapa do B7 (B7, P5)`, que é posterior à do plano (`chore(agentes): ...`).
- **Incidente sem efeito:** um heredoc do Bash transformou a barra invertida seguida de "n" do gerador de mutantes em quebra de linha, como a lição sobre JSON com Write já avisava (o mesmo aconteceu nesta nota, corrigida pelo Edit). Nenhum arquivo do projeto foi tocado. O gerador foi corrigido pelo Edit, e o controle e os mutantes rodaram de novo.
