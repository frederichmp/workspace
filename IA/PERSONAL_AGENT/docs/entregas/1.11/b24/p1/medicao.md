# Medição do P1 (plano 1.11-b24): o que o `git archive` põe no tar

Sessão principal claude-opus-5-5, 2026-12-12, git 2.55.0.windows.5. Repositório de rascunho no scratchpad, com nome único (`iso_b24_<hhmmss>`), fora do OneDrive e do repositório, removido ao fim. `.env` fictício só com o nome-sentinela `SENTINELA_B24=` (sem valor) e `segredo.txt` ignorados pelo `.gitignore` do rascunho; `solto.txt` não rastreado; `fora.txt` fora do repositório. Só a lista do tar (`tar --force-local -t`) e, no complemento, o tamanho (`-tv`); nunca o conteúdo. Sem rede. Saída bruta: `medicao_bruta.txt` (caminho local redigido).

| Forma | rc | Entra no tar |
|---|---|---|
| `git archive HEAD` | 0 | só os rastreados |
| `--add-file=segredo.txt` (ignorado) | 0 | **`segredo.txt`** |
| `--add-file segredo.txt` (forma separada) | 0 | **`segredo.txt`** |
| `--add-file=solto.txt` (não rastreado) | 0 | **`solto.txt`** |
| `--add-file=.en?` (glob colado; o Bash não expande) | 128 | nada: `fatal: File not found: .en?` (o git não expande glob) |
| `--add-file .en?` (glob separado; o Bash expande) | 0 | **`.env`**, sem o nome no texto do comando |
| `--add-file ../fora.txt` (fora do repositório) | 0 | **`fora.txt`** |
| `git -C sub archive --add-file=../segredo.txt` | 0 | **`segredo.txt`** (caminho relativo ao `-C`) |
| `--prefix=p/ --add-file=segredo.txt` | 0 | **`p/segredo.txt`** |
| `--add-f=segredo.txt`, `--add-fil=segredo.txt` (abreviação) | 0 | **`segredo.txt`**: o git aceita |
| `--add=…`, `--add-=…` | 129 | nada: "ambiguous option (could be --add-file or --add-virtual-file)" |
| `--add-virtual-file=v.txt:oi` | 0 | `v.txt` |
| `--add-virtual-file=segredo.txt:oi` (nome de arquivo existente) | 0 | `segredo.txt` com **2 bytes** (o `oi` da linha de comando), não os 31 do disco: não lê arquivo |
| `--worktree-attributes`, com `.gitattributes` não rastreado (`a.txt export-ignore`) | 0 | só tira o `a.txt`; nada não rastreado entra |

## Conclusões

- **B24 confirmado:** o `--add-file` põe no tar arquivo ignorado, não rastreado e de fora do repositório, nas formas `=` e separada, com `-C` e `--prefix`. O glob separado leva o `.env` sem citar o nome, e por isso o R2 não o vê.
- **Prefixo:** o git aceita `--add-f` (7 caracteres) e acima; `--add` e `--add-` são ambíguos e recusados. A regra de 6+ caracteres da `OPCOES_PERIGOSAS` cobre `--add-f` e barra o `--add-` por falha fechada (nota (a) do C061).
- **DEC2 OPC_A confirmada:** `--add-virtual-file` não lê arquivo; `--worktree-attributes` só muda atributos do que vem do índice.
- **Varredura L141/L142 (nota (b) do C061):** opções do `git-archive.html`: `--format`, `-l`/`--list`, `-v`, `--prefix`, `-o`/`--output` (B22), `--add-file`, `--add-virtual-file`, `--worktree-attributes`, `--mtime`, `--remote`/`--exec` (B21). Nenhuma outra lê arquivo fora do índice. `--format` com `tar.<formato>.command` executa programa, mas não há configuração `tar.*` em nenhum escopo (`git config --show-scope --get-regexp '^tar\.'` vazio; formatos `tar tgz tar.gz zip`, internos), e a via de injeção já é barrada pelo R1 (`-c` fora da lista, `--config-env`, `GIT_CONFIG_*`, `git config` que grava). Sem achado novo.
- **Primeira rodada:** saiu com as listas vazias porque o `tar` foi chamado sem `--force-local` (o `tar` do Git Bash lê `C:` como host remoto; PROCESSO §5 item 4). Os rc e as mensagens de erro não mudaram na segunda.
