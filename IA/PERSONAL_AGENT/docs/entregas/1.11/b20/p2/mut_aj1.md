# Controle de mutação `mut_aj1`

Alvo `tools/guarda_agentes.py`; testes `tests/test_fiacao_b20.py`; cópia `git archive HEAD` + `tests/test_fiacao_b20.py`, `.claude/agents/verificador_leitura.md`, `.claude/agents/verificador.md`, `docs/PROCESSO.md`.

Coletados (selecionados, deselecionados): projeto (24, 0), cópia (24, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 24 passed, 13 warnings in 1.22s | OK |
| M_SEM_HEAD | "gc", "head", "tail" -> "gc", "tail" | 1 substituição | 2 failed, 22 passed, 13 warnings in 0.67s \| caíram: tests/test_fiaca… | DETECTADA |
| M_SEM_STAT | "dir", "stat", "get-item" -> "dir", "get-item" | 1 substituição | 1 failed, 23 passed, 13 warnings in 0.73s \| caíram: tests/test_fiaca… | DETECTADA |
| M_SEM_LS | "git", "ls", "dir" -> "git", "dir" | 1 substituição | 1 failed, 23 passed, 13 warnings in 0.66s \| caíram: tests/test_fiaca… | DETECTADA |
| M_COM_DATE | "sha256sum", "md5sum")) -> "sha256sum", "md5sum", "date")) | 1 substituição | 1 failed, 23 passed, 13 warnings in 0.64s \| caíram: tests/test_fiaca… | DETECTADA |
| M_COM_SED | "sha256sum", "md5sum")) -> "sha256sum", "md5sum", "sed")) | 1 substituição | 1 failed, 23 passed, 13 warnings in 0.68s \| caíram: tests/test_fiaca… | DETECTADA |
| M_COM_CD | "sha256sum", "md5sum")) -> "sha256sum", "md5sum", "cd")) | 1 substituição | 1 failed, 23 passed, 13 warnings in 0.65s \| caíram: tests/test_fiaca… | DETECTADA |

Mutações: DETECTADAS 6, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
