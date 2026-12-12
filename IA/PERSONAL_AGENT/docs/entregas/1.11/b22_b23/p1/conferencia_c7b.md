# Conferência C7b do P1 (1.11-b22-b23): reconferência do `-h` global

Seguranca, modelo claude-opus-5-5, 2026-12-11. Base main cd5a06b + working tree do P1. Modelo de ameaça: acidente (não sandbox).

**Veredito: CONFORME.** A correção fecha o achado da C7 (§2.5): `git -h <cmd>` global, também depois de outras opções
globais, passa a R1 nos 4 perfis; `git -h` sozinho e `git -h` seguido só de listas seguem livres.

## 1. Fatos verificados agora
- `tools/guarda_agentes.py:252-254`: no laço das opções globais, `elif t == "-h" and not all(x in HELP_LISTAS for x in
  tokens[i + 1:])` retorna o motivo "vira git help: abre a ajuda". É a forma proposta na C7 (`conferencia_c7.md:84`),
  em ramo separado depois do `_e_help(t)` (`:250`). `HELP_LISTAS` = `-a`, `--all`, `-g`, `--guides` (`:60`).
- Percurso: `-C` está em `OPCOES_COM_VALOR` (`:85`), não em `OPCOES_GLOBAIS_REDIRECIONAM` (`:83`), e pula 2 (`:255`);
  `--no-pager` pula 1. Assim `git -C docs -h log` e `git --no-pager -h log` chegam ao ramo do `-h` e barram.
  `git -h`: `all([])` é verdadeiro, não barra, sai em `:256-260` (livre). `git -h -a`: `-a` não casa nenhum ramo, sai
  livre. `git -h -a log`: `log` fora das listas, barra.
- Testes (`tests/test_guarda_git_archive_help.py`): AJUDA_BARRADA `:107-110` (`git -h log`, `git -C docs -h log`,
  `git --no-pager -h log`, `git -h -a log`), parametrizada em `gs.PERFIS` com R1 e PARE (`:183-188`); AJUDA_LIVRE
  `:115-118` (`git -h`, `git --no-pager -h`, `git -h -a`, `git -h --guides`), nos 4 perfis com `(False, "")` (`:191-194`).
- Corroboração (não é o [C]): `pytest -q tests/test_guarda_git_archive_help.py -k ajuda` = 134 passed (4 x 33 + 2).
- Medição da sessão principal (fornecida, não refeita): `git -h -a`, `git -C docs -h -a`, `git --no-pager -h -a`
  listam como `git help -a`; `git -h` sozinho só imprime o uso. Confirma a premissa da C7 (`-h` global = `help`).

## 2. Mutação e controle negativo (arquivos fornecidos)
- `mut_p1d.md:20-22`: M_SEM_H_GLOBAL (ramo desligado, 16 caem), M_H_GLOBAL_SEMPRE (sem a exceção das listas, 16 caem
  pelos livres), M_H_GLOBAL_ANY (`all`→`any`, 12 caem por `git -h -a log`). Total 29/29 DETECTADAS, m0 296 passed.
  O mutante `tokens[i + 1:]`→`[]` que sugeri equivale a M_SEM_H_GLOBAL (`all([])` verdadeiro): coberto.
- `controle_negativo.txt:3-4`: na cópia do guarda anterior, 181 falham, 76 em `test_ajuda_barrada`.
- `l43_velho_novo_v2.txt:2`: transcrições, 1450 decisões, 0 mudanças (nenhum `git -h <cmd>` real). Nos textos de teste,
  as mudanças do `-h` são só as 4 formas novas (`:35-36`, `:49-50`, `:57-60`), todas LIB→BLOQ esperadas.

## 3. Casos de borda (inferência pelo código, não medidos)
- Falha fechada aceitável: `git -h 2>/dev/null` e `git -h -a > lista.txt` barram (o redirecionamento vira token fora
  das listas); `git -h -ag` barra (grupo curto não está em HELP_LISTAS).
- `git -C -h log`: o `-h` é consumido como valor do `-C` pelos dois (git e guarda); o git falha no chdir. Coerente.
- O git para de ler opções globais no `-h`; o guarda continua o laço, mas o ramo já barra qualquer token que não seja
  lista. Coerente.
- Cosmético, sem efeito na decisão: em `git -h -a log` o motivo mostra `git -h -a` (`:254` usa só o token seguinte).
  Opcional: mostrar o primeiro token fora das listas. Não bloqueia o aceite.
- O comentário de `:57-59` não cita o `-h` global; o comentário de `:253` cita. Suficiente.

## 4. Residuais e decisões do responsável
- Nenhuma decisão nova. A DEC2 OPC_A segue como aprovada; o `-h` depois do subcomando (`git log -h`) segue livre.
- Sem mudança em `db/`, `registry/` ou lista de usuários protegidos.
