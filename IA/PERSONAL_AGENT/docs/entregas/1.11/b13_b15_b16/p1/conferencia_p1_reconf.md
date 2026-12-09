# Reconferência da C7 do P1 (B15), restrita ao R1 e ao R2, plano `1.11-b13-b15-b16`

- Conferente: `seguranca`, modelo claude-opus-5-5. Só leitura e `pytest` de um arquivo sem `ORACLE_SANDBOX`; não conectou ao Oracle.
- Base: `main` em `34dac19` (`git rev-parse` agora). Decisão do responsável: C018 DEC1 "OPC_A (Recomendado)", aplicar R1 e R2 no P1.

**Veredito: CONFORME.** R1 e R2 fechados como a C7 propôs; a mudança só restringe; o hash mudou só no `PROCESSO.md`.

## Fatos verificados agora

- `git status` da fiação: só ` M .claude/agents/mecanico.md`, ` M docs/PROCESSO.md` e `?? tests/test_fiacao_b15.py`.
- `git diff` de `mecanico.md` e `PROCESSO.md` é igual ao `diff_fiacao.diff` (`diff` sem saída).
- `sha256sum` atual é igual ao `hash_fiacao_depois_r1r2.txt`. Do `depois_c7` para o `depois_r1r2`, só o `PROCESSO.md` mudou (`ba07d48e...` para `21f364e4...`). `mecanico.md`, `seguranca.md`, `verificador.md`, `settings.json` e `guarda_agentes.py` estão iguais.
- `env -u ORACLE_SANDBOX ... pytest -q tests/test_fiacao_b15.py`: 11 passed.
- Cada `de` do `mut_b15.json` aparece uma vez no alvo (m1 a m11: contagem 1), então as mutações são válidas.
- Logs do m9, m10 e m11 no scratchpad: cada um com 1 failed, e cai só o teste do próprio Rn.
- Controle negativo (`git archive 1534405` + teste novo): 10 failed, 1 passed. O único que passa é o do frontmatter, como na C7. O "INVÁLIDA" do `b15_controle.md` é o rótulo da ferramenta para um m0 que não passa: é o resultado esperado de um controle negativo, não um defeito.

## R1: FECHADO

- `PROCESSO.md:130`: "fora do script do §5, só a sessão principal a roda", e "A exceção é o `verificador` no disparo do C8, que roda a suíte pelo script (§5)". É o texto proposto, com outras palavras e o mesmo alcance.
- A exceção vale só para o `verificador` e só no C8. O `mecanico` continua barrado pelo `mecanico.md:56` ("A suíte completa não é sua: não a rode"). Isso restringe.
- O teste é `test_fiacao_b15.py:127-131`. O controle negativo cai, e o m9 dá DETECTADA.

## R2: FECHADO

- `PROCESSO.md:131` (Disparo): a sessão confere o sentinela livre (sem `.txt` nem `.rc` do `<passo>`); se houver, usa outro `<passo>`, sem apagar; anota a hora do disparo. Tudo isso vem antes do comando.
- `PROCESSO.md:133` (Leitura): é NÃO VERIFICADO um `.rc` com mtime anterior ao disparo, um `.rc` vazio ou um `.txt` sem linha de resumo.
- Os testes são `:134-140` e `:143-147`. O `:140` também amarra a ordem: o sentinela livre vem antes do `COMANDO_SUITE`. O controle negativo cai; m10 e m11 dão DETECTADA. O m7 agora derruba também o `:134`, porque o comando muda.

## Asserts antigos

- **Verificado:** os 8 testes da C7 continuam com o mesmo nome. Os `:110` e `:113` que a C7 citou estão nas mesmas linhas e com o mesmo conteúdo. Os três testes novos ficam entre `:127` e `:147`, antes do teste do frontmatter. Os mutantes m1 a m8 continuam DETECTADA.
- **Inferência:** não houve troca de assert antigo. O arquivo não está no git, e não há cópia anterior ao R1/R2, então não dá para fazer um diff assert por assert. Os indícios acima são consistentes com testes só acrescentados. O assert do `:98` ("só a sessão principal a roda, sempre em segundo plano...") continua substring do texto novo, então não precisou mudar.

## Residuais (sem pedido de correção)

1. A docstring do teste (`:6`) ainda diz "só a sessão principal", sem a exceção. É cosmética.
2. **Inferência:** depois de um PARE no teto, o processo antigo pode continuar vivo enquanto um disparo novo roda com outro `<passo>`. O `.rc` novo reflete só o disparo novo, então a leitura não falha aberta. Mas duas suítes concorrentes podem interferir em recursos compartilhados. O PARE já leva o caso ao responsável.
3. Continua o residual 1 da C7, **PENDENTE APROVAÇÃO**: a proibição da suíte para o `mecanico` é só texto (estender o R6b no P3 ou aceitar o risco).
