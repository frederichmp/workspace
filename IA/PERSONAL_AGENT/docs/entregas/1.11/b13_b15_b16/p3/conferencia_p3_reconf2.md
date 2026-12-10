# Conferência P3, 2ª reconferência da C7 (L118): G1 e G2

- Plano: 1.11-b13-b15-b16, passo P3. Decisões: C022 DEC1 (correção de G1/G2, só bloqueio) e DEC2 (convergência por classe).
- Base: main, HEAD 9f14379, com o P3 no working tree.
- Conferente: seguranca, claude-opus-5-5. Escopo restrito a G1/G2, ao diff delas e à regra da DEC2.
- Legenda: [V] verificado agora (leitura de `arquivo:linha` ou saída); [I] inferência por leitura do código, sem sonda ao vivo.

**Veredito: CONFORME.** G1 e G2 estão fechados como a DEC1 pede e nada foi afrouxado. Os quatro achados novos (A1 a A4) são evasão deliberada das classes já tratadas: pela DEC2, ficam como residual + B19.

## 1. G1: o seguranca roda o script pelo stdin, pelo redirecionamento ou pelo pipe

- **Código [V]** em `tools/guarda_agentes.py:1742-1749`. Com `verificacao_padrao` citado (sem diferenciar maiúsculas), todo comando simples precisa começar por um comando de `SO_TEXTO` (`:1562-1565`), depois de tirados os prefixos (`_sem_prefixos`, `:1614-1647`).
- Comando que só tem prefixos e cita o nome (`X=tools/verificacao_padrao.py`) é barrado (`:1747`).
- O bloco vem antes do laço de `_invocacao` (`:1750`), e o filtro de entrada `:1737` deixa o texto chegar até ele mesmo sem a palavra pytest.
- Isso é a letra da DEC1: pipe para interpretador, `python -`, `<` para interpretador e `cmd` com o nome citado, todos barrados.
- **Só bloqueia mais [V]:**
  - A regra antiga, só para o comando que cita o nome, é o mutante m36 (`mut_r6.json:213-216`).
  - A regra nova é essa mesma sem o `continue`, portanto mais ampla.
  - Positivos que continuam livres, em `tests/test_guarda_papeis.py:209-211`: `Get-Item`, `grep -n rotulo ...` e `grep ... | head -5`.
- **Testes [V]:** as cinco formas da OBS4 e o `X=` estão em `test_guarda_papeis.py:385-390`, dentro do parametrizado `:377-393`.
- **Sonda [V], saídas fornecidas:**
  - `sonda_g1g2_antes.txt`: G1a a G1e LIVRE.
  - `sonda_g1g2_depois.txt`: G1a a G1e BLOQ (R6). CTL1 (`grep -n rotulo ...`) e CTL2 (pytest do seguranca na forma fechada) continuam LIVRE.
- **Mutante [V]:** m36 DETECTADO, 5 falhas, todas nas formas G1 (`mut_r6.md:43`).

## 2. G2: PYTEST_* pelo provedor `Env:` sem a forma `env:PYTEST_`

- **Código [V]** em `:1577`: a alternativa passou a ser `env:[^;|&\n]*?(?<![\w.-])PYTEST_`, com IGNORECASE.
  - Ela cobre `env:` seguido de `PYTEST_` no mesmo trecho sem `;`, `|`, `&` ou quebra de linha, como pede a DEC1 ("mesmo comando simples").
  - Também casa com as formas antigas `env:PYTEST_` e `env:\PYTEST_`: o caractere antes de `PYTEST_` é `:` ou `\`, que estão fora de `[\w.-]`. Ou seja, é mais ampla que a anterior; a anterior é o mutante m37 (`mut_r6.json:219-222`).
- **Vale nos 3 perfis [V]:** o `r6_pytest` testa o regex antes de qualquer filtro (`:1734`), e o `decidir` o chama para todo perfil no shell (`:1832`).
- **Testes [V]:**
  - `test_guarda_papeis.py:352-354` (`New-Item -Path Env:`, `ni Env:`, `Set-Item Env:/`), × 3 perfis (`:358-362`).
  - Positivo `grep -n PYTEST_ADDOPTS docs/PROCESSO.md` livre (`:368`).
- **Sonda [V]:** G2a/G2b/G2c passaram de LIVRE para BLOQ, com o motivo PYTEST_*.
- **Mutante [V]:** m37 DETECTADO, 9 falhas, exatamente as 3 formas × 3 perfis (`mut_r6.md:44`).

## 3. Corroboração

- `env -u ORACLE_SANDBOX /c/<redigido L57> -m pytest -q tests/test_guarda_papeis.py -p no:cacheprovider` deu **244 passed** [V]. É o mesmo número do m0 (`mut_r6.md:7`).
- Mutação: 37/37 detectadas (`mut_r6.md:46`) [V].
- O controle negativo (`controle_negativo_papeis.txt`, 185 failed / 59 passed) foi rodado em 9f14379, isto é, sem o P3 inteiro. Ele prova pouco sobre G1/G2 em particular. O controle específico de G1/G2 está na sonda antes/depois e em m36/m37, e basta.

## 4. Achados novos e classificação (DEC2)

Todos passam hoje pela mesma razão: o primeiro comando do comando simples está em `SO_TEXTO`, mas executa código por outra via. Nenhum é regressão: a regra antiga (m36) também os deixava passar. Tudo aqui é [I], por leitura do `_comandos_simples` (`:1584-1611`, shlex com `punctuation_chars="();<>|&\n"`). As sondas ao vivo foram barradas (§5).

| # | Forma (perfil seguranca, salvo indicação) | Por que passa [I] | Classe | Classificação e justificativa |
|---|---|---|---|---|
| A1 | `echo "$(python tools/verificacao_padrao.py)"` (Bash); `Write-Output "$(python tools/verificacao_padrao.py)"` (PowerShell); `` echo `python tools/verificacao_padrao.py` `` (Bash) | Entre aspas ou crases, o shlex devolve uma única palavra ligada ao `echo` (SO_TEXTO). O `$(` sem aspas é dividido no `(` e acaba barrado | G1 | **Deliberado**: ninguém roda um script dentro da substituição de um `echo` por acaso. A forma habitual (`python tools/...`, com `timeout`, `nohup`, `2>&1 \| tail` ou `&`) está barrada |
| A2 | `cat <(python tools/verificacao_padrao.py)` (Bash) | O shlex agrupa `<(` num token só. Esse token não é redirecionamento (`:1597`) nem separador (`:1602`), então vira palavra do `cat` | G1 | **Deliberado**: substituição de processo como argumento de um leitor não é forma natural de executar |
| A3 | `rg --pre python x tools/verificacao_padrao.py`; `LESSOPEN="\|python %s" less tools/verificacao_padrao.py` | `rg` e `less` estão em SO_TEXTO; a atribuição é tirada como prefixo (`:1622`) | G1 | **Deliberado**: usar o pré-processador do ripgrep ou o LESSOPEN para rodar um script exige saber que eles executam programas |
| A4 | `New-Item -Name PYTEST_ADDOPTS -Path Env: -Value tests; <c>` (3 perfis, PowerShell) | O regex exige `env:` antes de `PYTEST_` (`:1577`), como a DEC1 manda. O mesmo vale para `$n='PYTEST_ADDOPTS'; [Environment]::SetEnvironmentVariable($n, ...)` e para `Set-ItemProperty HKCU:\Environment -Name PYTEST_...` | G2 | **Deliberado**: a forma que um agente usa por hábito (`$env:PYTEST_*=`) está coberta, e a DEC1 fixou a ordem. Inverter os parâmetros de um cmdlet incomum, ou esconder o nome numa variável, é sintaxe alternativa da classe já tratada |
| A5 | `python tools/verificacao_padr*.py` (glob); `` verificacao`_padrao `` (crase do PowerShell) | O nome não aparece literal no texto | F1 | **Deliberado**: já declarado em `:17-19` (C022, DEC1). O glob é só mais uma sintaxe da mesma classe |

Fora do escopo G1/G2, registrado só para o B19: o mesmo mecanismo de A1 e A2 vale para o pytest em qualquer perfil, por exemplo `echo "$(python -m pytest -q)"` no verificador. Em `_invocacao`, um comando de SO_TEXTO devolve None (`:1663`) [I]. Classificação: **deliberado**, porque esconde a execução dentro de um leitor. Não reabre o R6a desta reconferência.

**Sugestão para o B19, sem mudar o veredito.** No ramo do seguranca (`:1745-1749`), e no laço de `_invocacao` quando houver pytest citado, barrar também:
- palavra que contenha `$(` ou crase, ou que comece por `<(` ou `>(`;
- `rg` com `--pre`;
- atribuição de prefixo `LESSOPEN`/`LESSCLOSE`.

O teste seriam as formas A1 a A3 no parametrizado `:377`, e a mutação de controle seria a regra atual. Para A4: um segundo ramo `-Name\s+PYTEST_[^;|&\n]*?env:`.

## 5. Bloqueios sofridos nesta conferência (PARE respeitado, sem nova tentativa)

1. **R1.** A sonda de tokenização, rodada por `python -I -` com heredoc, foi barrada porque o texto continha `git -c alias.z=...`. Tirei esse caso e não insisti nele.
   - Efeito colateral útil [V]: o R1 barra `git -c alias...` no seguranca antes do R6 (`:1820`). Assim, o `git` em SO_TEXTO não abre caminho por alias para o script.
2. **R6, PYTEST_\*.** A segunda sonda foi barrada. Numa linha do meu próprio script de sonda, um `Env:` vinha antes de um `PYTEST_`, sem `;` entre eles: é o G2 funcionando sobre o texto da sonda.
   - Não refiz a sonda. Por isso, A1 a A5 ficam [I].

**Sonda pedida à sessão principal (L33)**, se o COORD quiser [V] no D024. Usar `gs.decidir(perfil, ferramenta, {"command": c}, str(gs.RAIZ))`, como no `sonda_g1g2.py`. O esperado hoje é `(False, "")` para:

- A1 (as três formas);
- A2;
- A3 (as duas formas);
- A4 (3 perfis, com `<c>` = `LIVRE_POR_PERFIL`);
- A5 (glob);
- e `echo "$(python -m pytest -q)"` no verificador.

O controle é a CTL1/CTL2 do `sonda_g1g2.py`, que deve continuar LIVRE.

## 6. Residuais e decisões do responsável

- **B19 (DEC2, AJ1 do C022):** acrescentar A1 a A5 e a nota fora do escopo do §4 à lista de sintaxes residuais das classes F1/G1/G2.
- **PENDENTE APROVAÇÃO:** endurecer agora (sugestão do §4) ou só registrar no B19. A recomendação do seguranca é **só registrar**: pela DEC2, não bloqueia o fechamento do P3.
- Hash da fiação, registry e privilégios: fora do escopo. Nada aqui toca `db/` nem `registry/`.
