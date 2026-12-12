# Medição do P1 (plano 1.11-b22-b23)

Sessão principal claude-opus-5-5, 2026-12-11. Repositório de rascunho no scratchpad, sem rede.

## B22: git archive -o (git 2.55.0.windows.5)

| Forma | rc | Efeito |
|---|---|---|
| `git archive -o X HEAD` | 0 | grava |
| `git archive -oX HEAD` | 0 | grava |
| `git archive --output=X HEAD` | 0 | grava |
| `git archive HEAD -o X` (depois do tree-ish) | 0 | grava |
| `git archive --format=tar -o X HEAD` | 0 | grava |
| `git archive -vo X HEAD` / `-lo X` (grupo curto) | 128 | "Unexpected option --output", não grava |
| `git archive --outp=X HEAD` (abreviação) | 128 | "Unexpected option --output", não grava |

Varredura L141 (documentação dos subcomandos da GIT_LEITURA): a única opção **curta** que grava arquivo é o `-o` do `archive`. As longas que gravam (`--output` de diff/log/show e família) já estão na OPCOES_PERIGOSAS; `git grep -o` é "só a parte que casa" (leitura) e `-O` (pager) já é barrado.

## A1 do C054: pasta temporária

`tempfile.gettempdir()` = `<home>/AppData/Local/Temp`: no OneDrive? **nao**. Dentro do repositório (Workspace)? **nao**. O scratchpad da sessão fica abaixo dela.

## A3 do C054: configuração sem variável

`git -c help.format=…`/`help.browser=…`/`core.pager=…`, `--config-env` e `GIT_CONFIG_COUNT`/`KEY_n`/`PARAMETERS`: já barrados pelo R1 (`tests/test_guarda_agentes.py:126-137`, que passam). Nenhuma forma livre achada.

## B23: git help (não medido no efeito)

No Git for Windows, `open_html` é ShellExecute (compat do mingw), não o `git web--browse`: `help.browser` e `browser.<x>.cmd` **não** interceptam, e qualquer `git help <cmd>`, `git <cmd> --help` ou `--hel` arriscaria abrir o navegador real. Nada foi rodado. A abreviação de `--help` não foi medida: a regra usa prefixo de 3+ caracteres (`--h`), por falha fechada (A2 do C054). Config real: `help.format`, `help.browser` e `web.browser` sem valor (levantamento.txt).

## Efeito nas chamadas reais (chamadas_14.txt, l43_velho_novo.txt)

As 14 chamadas reais de `archive -o`: nenhuma muda de decisão. As 9 dos perfis do R4 já eram barradas por outro motivo (R2, cita o .env; R1, GIT_CONFIG_* e variável do B21); as 5 do mecanico seguem livres. L43: 1442 chamadas, BLOQ->LIB 0, LIB->BLOQ 0.
