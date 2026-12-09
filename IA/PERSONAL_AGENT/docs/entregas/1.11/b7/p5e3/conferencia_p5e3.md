# C7 restrita do P5' (emenda E3) do 1.11-b7

- Conferente: `seguranca`, modelo claude-opus-5-5. Só leitura.
- Pedido: C014 (ACH1, DEC1, E3.1 a E3.3). Base: HEAD 1efac87, working tree com `verificador.md` e `tests/test_fiacao_b7.py` alterados.

## Veredito: CONFORME, nas duas partes, sem R novo

| # | Ponto | Evidência (conferida agora) | Veredito |
|---|---|---|---|
| a | Item 5 da C7 do P5 (frontmatter do `mecanico.md`) | `tests/test_fiacao_b7.py:43-59` (`FRONTMATTER_MECANICO`) e `:147-148` (`startswith`) estão no HEAD 1efac87, porque o diff do working tree só acrescenta `:116-123`. É cópia literal: o sha256 das 17 primeiras linhas, sem CR, é igual em `2cb6f9a` e no working tree (`3f946ec3…`). Os mutantes `M_P5_MECANICO_FERRAMENTA_A_MAIS` (`NotebookEdit`) e `M_P5_MECANICO_MAXTURNS_MAIOR` (45→90) dão DETECTADA, os dois por `test_p5_frontmatter_do_mecanico_igual_sem_permissao_a_mais`, e o m0 está OK (`p5/mut_mecanico.md`). No controle negativo em 2cb6f9a, `p5/controle_negativo.txt` dá 7 failed e 2 passed. Os 2 que passam são os invariantes de frontmatter, que por desenho passam na base; quem prova que o teste não é cego são os mutantes. O `startswith` cobre a chave nova, porque o `---` de fechamento faz parte da constante. | CONFORME (o R1 fecha o item 5) |
| b1 | E3.1: uma frase, só no papel de leitura | O `git diff` tem 1 linha (`verificador.md:35`), e a frase foi acrescentada no fim do item "Faz as checagens próprias do plano", dentro de "2. **Leitura:**" (`:32`). O frontmatter (`:1-15`) e o resto do arquivo não mudam. | CONFORME |
| b2 | Teste novo | `test_fiacao_b7.py:116-123`: o teste recorta a Leitura e, dentro dela, o item das checagens, e exige a frase literal e `count == 1` no arquivo. A carga é por `spec_from_file_location` (`:20-22`), conforme a lição do OBS6. Rodei agora, sem `ORACLE_SANDBOX`, só este arquivo: 10 passed. | CONFORME |
| b3 | Controle negativo em 1efac87 | `p5e3/controle_negativo.txt`: rc=1, com 1 failed (o teste E3) e 9 passed. | CONFORME (fornecido) |
| b4 | 2 mutantes | `p5e3/mut_e3.md`: `M_E3_FRASE_REMOVIDA` e `M_E3_LEITURA_PODE_RODAR_PYTEST` dão DETECTADA, e o m0 está OK. Cada `de` ocorre 1 vez no arquivo. | CONFORME (fornecido) |
| b5 | Hash da fiação | Recalculei agora os 8 arquivos e todos batem com `hash_fiacao_antes_c7.txt` e com `hash_fiacao_depois_edicao.txt`. Entre `antes` e `depois` só muda o `verificador.md` (`e632f99c…` → `e7606013…`). O blob do HEAD, sem CR, dá `e632f99c…`. | CONFORME |

## Ataques considerados

- **Frase movida para o Disparo:** o recorte pelo item das checagens a pega (inferência, pela leitura de `:118-122`).
- **Exceção aditiva** (ex.: "nunca o script. Se o plano pedir, roda o pytest."): o teste passa. Esse é o limite de todo teste de texto, e o guarda não distingue os papéis (R3 da C7 do P5, que já está no BKL2). É OBS, não R. Um reforço opcional seria exigir que a Leitura só cite `pytest` nas 3 ocorrências de hoje.
- **Ambiguidade:** "juntas num só comando" (shell) convive com "Read, Grep e git". Um `grep` de shell é leitura e cabe no espírito da regra, mas o texto não o nomeia. É OBS para o B16.
- **Guarda (fato, agora):** tentei uma sonda em memória cujo texto continha a frase "git da lista de leitura". O guarda a bloqueou como `git da` fora da lista (R1, perfil seguranca). Parei e não reescrevi a sonda, por isso os mutantes extras acima são inferência. Consequência: um agente cujo comando de shell cite a frase nova é barrado. A falha é fechada, mas pode atrapalhar checagens por grep dessa frase. É OBS para o B16 (allowlist).

## Processo (ACH1)

Fato: `p5/conferencia_p5.md:9`, texto da própria C7 do P5, dizia "Com o R1 feito, a sessão principal fecha sem outra C7". Isso contraria `PROCESSO.md:27` e a L112. O desvio do ACH1 partiu, portanto, de uma instrução do conferente. Sugestão para a lição do P6.3: a C7 que dá NÃO CONFORME não dispensa a reconferência no próprio texto. Esta reconferência fecha o item 5.

## Residuais e decisões do responsável

Não há PENDENTE APROVAÇÃO novo: não houve mudança em `registry/`, em `db/` nem em privilégios. Ficam a exceção aditiva e o "nunca o script" só em texto (R3, BKL2), além do falso positivo do guarda com "git da" (B16).
