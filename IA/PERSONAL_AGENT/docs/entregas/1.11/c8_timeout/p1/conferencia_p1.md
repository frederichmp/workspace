# Conferência C7 restrita, P1 do plano 1.11-c8-timeout

- Agente: `seguranca`, modelo claude-opus-5-5. Data 2026-12-06. Base `main`, HEAD 666b0fb.
- Escopo: diff não commitado de `tools/verificacao_padrao.py` e `tests/test_verificacao_padrao.py` (P1). Só leitura; sem Oracle, sem pytest.

**Veredito: CONFORME.**

## 1. Fato verificado

| # | Ponto | Evidência | Status |
|---|---|---|---|
| 1 | O diff salvo é o diff real do working tree | `git diff HEAD -- <2 arquivos>` comparado com `p1/diff_p1.diff`: idênticos. `--stat`: +15 no teste, +3/-1 na ferramenta | OK |
| 2 | Produção: só a constante muda | `tools/verificacao_padrao.py:39-41`: 2 linhas de comentário e `TIMEOUT_PYTEST = 900`. Nenhum outro hunk | OK |
| 3 | `_executar` intacto | `:279-293`: `Popen` + `communicate(timeout=timeout)`; no `TimeoutExpired`, `_matar_arvore(p.pid)` e retorno `(None, parcial)` | OK |
| 4 | `_matar_arvore` intacto | `:267-276`: `taskkill /F /T /PID` no Windows; `killpg` fora dele | OK |
| 5 | O teto chega ao `_executar` | `:296-299`: `_rodar_pytest` passa `TIMEOUT_PYTEST`; também tira `ORACLE_SANDBOX` do env (`:297`), sem mudança | OK |
| 6 | Tempo esgotado continua NÃO VERIFICADO | `:160-161`: `codigo is None` vira `NAO_VERIFICADO`, "pytest excedeu o tempo limite" | OK |
| 7 | Nenhuma expectativa antiga mudou | O hunk do teste só acrescenta linhas (`@@ -390,6 +390,21 @@`), nenhuma removida. O Grep de `560\|TIMEOUT_PYTEST` em `tests/` só acha o teste novo (`:394`, `:397`) | OK |
| 8 | O teste novo prova a constante e a fiação até o `_executar` | `tests/test_verificacao_padrao.py:393-406`: confere `== 900` e captura o `timeout` recebido pelo `_executar`, que está substituído por `monkeypatch`, sem subprocesso real e sem tocar no `ORACLE_SANDBOX` | OK |
| 9 | Controle negativo | `p1/controle_negativo.txt`: `assert 560 == 900` em `:397`, `1 failed, 84 passed` | OK |
| 10 | Mutantes | `mut_p1.md`: `M_C8_TETO_ANTIGO` DETECTADA. `M_C8_LITERAL_NO_EXECUTAR` (literal 560 no `_rodar_pytest`) também DETECTADA. m0 85 passed | OK |
| 11 | pytest do arquivo | `p1/pytest_arquivo.txt`: `85 passed` | OK |

## 2. O 900 s enfraquece alguma garantia do C8?

Não. As três garantias da L30 (`PROCESSO.md:275`) continuam no código:
- o estouro vira NÃO VERIFICADO (`:161`);
- a árvore é morta com `taskkill /F /T` (`:271`);
- o resultado parcial é devolvido, sem esperar os filhos (`:288-293`).

A única mudança é o pior caso de espera de uma suíte travada: passa de cerca de 620 s para cerca de 960 s (900 do teto, mais 30 do `taskkill` e mais 30 do segundo `communicate`). Esse valor fica abaixo do teto de 20 min da espera do P2 (plano `:68`). Com a suíte em 609,83 s, a folga é de cerca de 1,48 vez.

## 3. Ataque e residuais (inferência, marcada)

- **R1. Texto do `verificador` desatualizado [fato: `.claude/agents/verificador.md:28`].** O texto ainda diz "em primeiro plano, com timeout 600000 (a suíte leva cerca de 5 min)".
  - Com 560 s, o script terminava dentro da chamada de 600 s. Com 900 s, isso deixa de valer [inferência].
  - O plano (§1, `:21`) apoia a mudança no fato de que o harness manda o Bash para segundo plano aos 180 s, e diz que isso aconteceu duas vezes. Não conferi esse fato.
  - Se uma chamada em primeiro plano fosse cortada aos 600 s, o `c8_final.md` não sairia. A espera do P2 estoura e vira PARE, então o fluxo falha fechado. O que fica é um pytest órfão consumindo CPU até terminar, sem gravar resultado [inferência].
  - A fiação é do responsável. **PENDENTE APROVAÇÃO:** alinhar o `verificador.md:28` ao P2 ou registrar a divergência como aceita. O P1 não precisa disso para fechar.
- **R2. O comentário cita a L114, que ainda não existe.** O Grep de `L114\.` no `docs/PROCESSO.md` não acha nada: a lição nasce no P2 (plano `:79`). É uma referência adiantada, resolvida pelo P2. Não é defeito do P1, mas o P2 precisa criá-la com esse número.
- **R3. O teste fixa o número exato (900).** Uma revisão futura do teto exigirá mudar o teste, e isso é intencional: a mudança fica visível na lista de alterações.
- **Não conferido aqui:** o hash da fiação antes e depois (plano `:53`) e o `git status` completo. Os dois ficam com a sessão principal.

## 4. Mudança mínima

Nenhuma para o P1.
