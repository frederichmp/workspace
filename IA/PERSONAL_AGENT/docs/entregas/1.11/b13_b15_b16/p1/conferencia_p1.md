# Conferência C7 do P1 (B15), plano `1.11-b13-b15-b16`

- Conferente: `seguranca`, modelo claude-opus-5-5. Leitura e sonda no scratchpad; não conectou ao Oracle e não usou `ORACLE_SANDBOX`.
- Base: `main` em `34dac19`. O `1534405..34dac19` só toca o plano e o GOVERNANCA_LOG (`git diff --stat`).

**Veredito: NÃO CONFORME**, com R1 e R2. São dois ajustes de texto no §3 do PROCESSO, cada um com o teste dele. Os critérios (a), (c) e (d) estão conformes. O (b) bate com o P1 literal, mas não fecha o objetivo do A2.

## Fatos verificados agora

- O `diff_fiacao.diff` entregue é igual ao `git diff` atual de `mecanico.md` e `PROCESSO.md` (`diff` sem saída).
- No `git status` da fiação aparecem só ` M .claude/agents/mecanico.md`, ` M docs/PROCESSO.md` e `?? tests/test_fiacao_b15.py`.
- O `sha256sum` atual é igual ao `hash_fiacao_depois_edicao.txt`. Do antes para o depois, só mudaram `mecanico.md` e `PROCESSO.md`. O `seguranca.md`, o `verificador.md`, o `settings.json` e o `guarda_agentes.py` estão com o mesmo hash.
- `env -u ORACLE_SANDBOX ... pytest -q tests/test_fiacao_b15.py`: 8 passed.
- Sonda no scratchpad (`sonda_rc/`): com um `pytest_p1.rc` antigo valendo `0` e um processo novo que termina com 1, o `.rc` lido durante a execução foi `0`, e depois dela foi `1`. É a semântica do `cmd > txt; echo $? > rc`.

## Critérios

**(a) Só restringe: CONFORME.**
- `mecanico.md:55-57`: o agente perde a suíte, e o `tests/<arquivo>` passa a ser obrigatório (antes ficava entre colchetes). O "nunca em segundo plano, Monitor ou `sleep`" continua.
- `PROCESSO.md:159`: sai um requisito de execução que não cabia mais (foreground com 600 s). Isso não mexe em permissão, modo nem hook.
- O frontmatter dos três agentes e o hook seguem iguais (veja os hashes acima).

**(b) Bate com o P1: CONFORME no texto, falha no objetivo do A2.**
- Estes pontos batem com o plano (`plans:91-103`):
  - `PROCESSO.md:130-133`: sentinela gravado só depois do pytest (o `;` vem depois do redirecionamento), espera pelo `.rc` e nunca pelo `.txt`, teto de 20 min, PARE e leitura só com o sentinela presente;
  - `mecanico.md:55-56` (a regra nova do mecanico);
  - `PROCESSO.md:159` (o §5 sem primeiro plano).
- Os ajustes R1 e R2 vêm a seguir.

**(c) Frontmatter igual: CONFORME.**
- No `mecanico.md`, o hunk começa na linha 52, fora do frontmatter.
- O `seguranca.md` e o `verificador.md` não mudaram.
- O teste `test_b15_frontmatter_...` passa agora, e o m8 cai.

**(d) Testes: CONFORME para o que o plano pede.**
- O controle negativo dá 7 failed e 1 passed. O teste que passa é o do frontmatter, uma invariante que já valia em `1534405`; o controle dele é o m8.
- Os mutantes m1 a m7 cobrem os sete que o plano lista em `plans:113-119`, e o m8 vem a mais. São 8 DETECTADAS de 8.
- Observação: o `test_fiacao_b15.py:113` confere a ordem na constante `COMANDO_SUITE`, não no documento, então é tautológico. Quem detecta é o `COMANDO_SUITE in s` da `:110`. Não pede correção.

## R1: o §3 contradiz o C8 do §5

- O `PROCESSO.md:130` diz que "só a sessão principal a roda" e que "Subagente roda só arquivos de teste explícitos".
- Mas, no C8, quem dispara o script que roda a suíte completa é o `verificador`, um subagente (`PROCESSO.md:174`). O plano confirma: "A suíte do verificador só roda dentro do script" (`plans:175`).
- O P1 do plano não generaliza o "só a sessão principal": ele a fixa só para o caso do mecanico (`plans:92`).
- Mudança mínima, em `PROCESSO.md:130`:
  - "Fora do script do §5, só a sessão principal a roda...";
  - "Subagente roda só arquivos de teste explícitos [...]; a exceção é o `verificador` no disparo do C8, pelo script (§5)."
- Teste: em `test_b15_processo_3_...`, um `assert` com a frase da exceção. Controle negativo: cai no texto atual. Mutante m9 (sem a exceção): DETECTADA.

## R2: um sentinela velho falha aberto

- O fato está na sonda acima. Se já existe um `pytest_<passo>.rc` de um disparo anterior, a espera o vê na hora.
- Isso acontece em três casos:
  - um novo disparo depois de uma correção;
  - um PARE no teto com o processo antigo ainda vivo, que grava o `.rc` mais tarde;
  - o mesmo `<passo>` usado de novo.
- O `.rc` velho pode trazer `0` enquanto o `.txt` está truncado ou parcial. É o mesmo defeito que o A2 tira do `.txt`.
- O §5 já resolve o caso do C8 com o "Rótulo livre" (`PROCESSO.md:173`) e com o mtime posterior ao disparo (`:176`). O §3 não tem nada equivalente.
- Mudança mínima, no §3, "Suíte completa":
  - **Disparo:** antes de disparar, a sessão confere que não há `pytest_<passo>.txt` nem `.rc` na pasta. Se houver, usa outro `<passo>`, sem apagar. A sessão anota a hora do disparo.
  - **Leitura:** um `.rc` com mtime anterior ao disparo, vazio ou sem linha de resumo no `.txt` é NÃO VERIFICADO.
- Teste: dois `assert`s, um no trecho do Disparo e outro no da Leitura. Controle negativo: os dois caem no texto atual. Mutantes:
  - m10, sem o "sentinela livre";
  - m11, sem o "mtime anterior ao disparo".

  As duas têm de dar DETECTADA.
- Por que não proponho checar dentro do próprio comando: um `[ -e rc ] && exit` deixa o `.rc` velho visível para a espera. A conferência tem de ser da sessão, antes do disparo.

## Residuais e decisões do responsável

1. **Inferência:** a proibição da suíte para o `mecanico` é só texto. O guarda não olha pytest (`plans:40`), e o P3 mantém "o `mecanico` com pytest passa" (`plans:206`).
   - **PENDENTE APROVAÇÃO:** estender o R6b ao `mecanico` no P3 ou aceitar o risco.
2. O `.rc` vazio no instante do `echo` é uma janela desprezível, e o "vazio" do R2 a cobre.
3. O plano está inconsistente: `plans:258` diz "5 mutantes", enquanto o P1 lista 7. A entrega tem 8. Fica registrado para o P5.
4. A Leitura não repete a conferência do baseline de skipped. Ela já vale pelo CLAUDE.md e pelo §3 "Conferência do retorno", então não peço mudança.
