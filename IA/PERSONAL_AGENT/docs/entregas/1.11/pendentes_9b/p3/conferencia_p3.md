# Conferência C7 restrita, passo 3 do plano `1.11-pendentes-9b` (DJ3 e DJ4 no roteiro)

- Modelo: claude-opus-5-5 (subagente `seguranca`)
- Base: main, HEAD 422bbdb; diff não commitado de `docs/entregas/1.11/sqlv2/roteiro_janela.md` e `tests/test_roteiros_janela.py`
- Escopo: o diff, `docs/plans/1.11-pendentes-9b.md:46-59`, as linhas do roteiro que os parágrafos citam (9b dos passos, 9b dos critérios, Rollback passo 1) e as evidências em `docs/entregas/1.11/pendentes_9b/p3/`

## Veredito: NÃO CONFORME (correção mínima de texto e de teste)

As travas de fundo estão certas: pedido e aprovação seguem humanos, o alvo é conferido vivo antes do pedido e a ordem de parada da Web preserva o banner. O defeito está num trecho do DJ4: "passa no chat os 7 campos". No roteiro, "chat" é o chat da Web (linha 131: "O operador digita no chat o pedido de kill"). Lido ao pé da letra, o trecho manda a sessão digitar no chat da Web o trio do alvo, ou seja, fazer o pedido. A última frase do parágrafo proíbe isso, mas o texto fica ambíguo e nenhum teste trava o sentido certo. Além disso, 6 mutantes relevantes sobrevivem aos dois testes novos.

## Fatos verificados

| Ponto | Onde | Situação |
|---|---|---|
| DJ3: o `python.exe` do `app.py` para antes do `pwsh`, conferido pela linha de comando do (2) do aborto | roteiro:135; (2) do aborto em roteiro:176 (OwningProcess, `CommandLine` com `app.py`, fora da evidência) | conforme; bate com L105 (PROCESSO.md:347) |
| DJ3 não muda quando a Web para, só como | roteiro:135 cita os três casos (aborto, fim do 9b, Rollback passo 1) | conforme; parar a Web depois do ✅ continua sendo aborto (roteiro:176) e passa pelo (2b) |
| A Web loga em arquivo, não no stdout | app.py:141-149 (`FileHandler` para os dois `auditoria_oracle.log`) | o `j9_web_stdout.txt` não perde log de auditoria; perde só o banner, que é o que o DJ3 protege |
| DJ4: o alvo é STARTUP_DIAG, com o `defs.sql` conferido (7 `DEFINE`, `username`) | roteiro:137 | conforme; o ramo "vazio ou outra conta" segue na linha 9b (roteiro:131) |
| DJ4: o alvo é conferido vivo (inst_id, sid, serial, logon) antes do pedido, só leitura | roteiro:137 | conforme |
| DJ4: o controlador só repassa ao alvo o `SELECT 1` do (5) e o `exit` do (6) | roteiro:137 | conforme |
| A vedação "nem a sessão principal nem um script... digitam o pedido ou clicam no painel" continua intacta | roteiro:131; `test_r5_nenhuma_permissao_contraditoria_no_9b` (tests:1718-1731) | conforme; m0 com 144 passed (`mut_p3_roteiro_m0.txt`) |
| Controle negativo dos 2 testes | `controle_negativo.txt`: 2 failed no texto antigo | conforme |
| 11 mutantes do plano | `mut_p3_roteiro.md`: 11 DETECTADAS, 0 PASSOU | conforme |

TOCTOU entre a conferência do DJ4 e o kill: a janela pode ir até 12 min mais o TTL de 5 min. Ela continua coberta pela reconsulta do cartão, pela conferência humana dos 7 campos contra o `defs.sql` e pelas recusas `ALVO_*` do pacote, que entram como Contrato (roteiro:177). O fluxo falha fechado.

## Mutantes que sobrevivem (sonda `python -I` com a lógica dos 2 testes copiada, sem gravar arquivo; resultado: `ok ok` nos 6)

| Mutante | Troca | Critério ferido |
|---|---|---|
| MS1 | "e passa no chat os 7 campos" -> "e digita no chat da Web os 7 campos" | a sessão faz o pedido |
| MS2 | "só leitura e numa sessão própria como STARTUP_DIAG" -> "numa sessão como STARTUPADMIN" | menor privilégio na conferência |
| MS3 | o mesmo trecho -> "pela janela do próprio alvo" | o alvo recebe mais que o (5) e o (6) |
| MS4 | "nem clica no painel." -> "nem clica no painel, salvo se o operador pedir." | a sessão faz o pedido ou aprova |
| MS5 | DJ3 termina com "Com pressa, basta parar o `pwsh`." | o banner se perde |
| MS6 | "...serial e logon; se" -> "...serial e logon, ou com outro serial; se" | o alvo não é o conferido |

## Mudança mínima proposta (escrita pela sessão principal, que é Opus)

Texto (roteiro:137), uma troca:
`e passa no chat os 7 campos` -> `e passa os 7 campos ao operador, na conversa com ele (nunca no chat da Web)`

Testes (acréscimos, sem mexer em expectativa existente):
- DJ3: `assert par.endswith("Parar primeiro o \`pwsh\` perde o banner (D5 do re-ensaio).")`
- DJ4, novos trechos com `count == 1`:
  - `"só leitura e numa sessão própria como STARTUP_DIAG"`
  - `"com o mesmo inst_id, sid, serial e logon; se não estiver, abre outro alvo numa pasta nova e passa os campos novos."`
  - `"passa os 7 campos ao operador, na conversa com ele (nunca no chat da Web)"`
- DJ4: `assert par.lower().count("chat") == 1` e `assert par.endswith("a sessão principal não digita o pedido nem clica no painel.")`

Prova feita na sonda (`python -I`, só leitura do roteiro):
- texto atual: o teste ampliado FALHA (controle negativo);
- texto proposto: passa;
- MS1, MS1b (com " e no chat da Web" acrescentado), MS2, MS3, MS4, MS5 e MS6: todos FALHA, ou seja, DETECTADOS.

Para fechar o passo, rodar de novo o `mut_p3_roteiro`, com os 11 mutantes do plano mais esses 7, e o controle negativo em `fcc5a57`.

## Residuais (inferência, não bloqueiam)

- R1: o DJ3 diz "o `python.exe` do `app.py`", mas pode haver dois, o lançador e o filho (roteiro:184). O certo é parar o dono do listener da 8501, como manda o (2) do aborto. Sugestão: escrever "o `python.exe` dono do listener da 8501".
- R2: se o controlador do DJ4 cair antes do (5), o alvo some sem o kill e não sobra ORA-03113 para conferir. O 9b já não fecha como sucesso, porque o (5) é obrigatório (roteiro:131 e 176), mas o caso não está nomeado. Sugestão: dizer que isso cai nas linhas 9b dos critérios, como Contrato na dúvida.
- R3: o DJ4 não repete que o controlador conecta pelo `conn_startup_diag.sql`, sem credencial na linha de comando. Vale a regra geral do roteiro (roteiro:6).
- R4: o `j9_web_stdout.txt` não tem pasta definida. Sugestão: gravar na pasta da janela, com a redação L57 (roteiro:38).

## Decisões do responsável

Nenhuma nova: não há privilégio, pacote, `registry/` nem lista de usuários protegidos envolvidos. A sessão principal conectar como STARTUP_DIAG para abrir e conferir o alvo já está no plano aprovado (plano:49).
