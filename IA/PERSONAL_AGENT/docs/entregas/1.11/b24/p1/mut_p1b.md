# Controle de mutação `mut_p1b`

Alvo `tools/guarda_agentes.py`; testes `tests/test_guarda_git_archive_add_file.py`; cópia `git archive HEAD` + `tools/guarda_agentes.py`, `tests/test_guarda_git_archive_add_file.py`.

Coletados (selecionados, deselecionados): projeto (175, 0), cópia (175, 0), esperado 175.

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 175 passed, 13 warnings in 1.01s | OK |
| M_SEM_ADD_FILE | "--exec",\n                    "--add-file") -> "--exec") | 1 substituição | 67 failed, 108 passed, 13 warnings in 1.88s \| caíram: tests/test_gua… | DETECTADA |
| M_ADD_VIRTUAL_NO_LUGAR | "--exec",\n                    "--add-file") -> "--exec",\n          … | 1 substituição | 71 failed, 104 passed, 13 warnings in 1.39s \| caíram: tests/test_gua… | DETECTADA |
| M_ADD_FILE_LIVRE_NO_ARCHIVE | not (sub == "archive" and p == "--output") -> not (sub == "archive" a… | 1 substituição | 66 failed, 109 passed, 13 warnings in 1.33s \| caíram: tests/test_gua… | DETECTADA |
| M_PREFIXO_7 | if len(nome) >= 6 and any(p.startswith(nome) for p in perigosas): -> … | 1 substituição | 5 failed, 170 passed, 13 warnings in 1.11s \| caíram: tests/test_guar… | DETECTADA |
| M_SO_NOME_EXATO | if len(nome) >= 6 and any(p.startswith(nome) for p in perigosas): -> … | 1 substituição | 14 failed, 161 passed, 13 warnings in 1.36s \| caíram: tests/test_gua… | DETECTADA |
| M_BLAME_DE_VOLTA | "rev-parse", "rev-list", "archive",\n -> "rev-parse", "rev-list", "ar… | 1 substituição | 34 failed, 141 passed, 13 warnings in 1.24s \| caíram: tests/test_gua… | DETECTADA |

Mutações: DETECTADAS 6, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
