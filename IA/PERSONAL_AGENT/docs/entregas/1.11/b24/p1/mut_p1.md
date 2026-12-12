# Controle de mutação `mut_p1`

Alvo `tools/guarda_agentes.py`; testes `tests/test_guarda_git_archive_add_file.py`; cópia `git archive HEAD` + `tools/guarda_agentes.py`, `tests/test_guarda_git_archive_add_file.py`.

Coletados (selecionados, deselecionados): projeto (118, 0), cópia (118, 0), esperado 118.

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 118 passed, 13 warnings in 1.07s | OK |
| M_SEM_ADD_FILE | "--exec",\n                    "--add-file") -> "--exec") | 1 substituição | 67 failed, 51 passed, 13 warnings in 1.99s \| caíram: tests/test_guar… | DETECTADA |
| M_ADD_VIRTUAL_NO_LUGAR | "--exec",\n                    "--add-file") -> "--exec",\n          … | 1 substituição | 71 failed, 47 passed, 13 warnings in 1.66s \| caíram: tests/test_guar… | DETECTADA |
| M_ADD_FILE_LIVRE_NO_ARCHIVE | not (sub == "archive" and p == "--output") -> not (sub == "archive" a… | 1 substituição | 66 failed, 52 passed, 13 warnings in 1.61s \| caíram: tests/test_guar… | DETECTADA |
| M_PREFIXO_7 | if len(nome) >= 6 and any(p.startswith(nome) for p in perigosas): -> … | 1 substituição | 5 failed, 113 passed, 13 warnings in 1.28s \| caíram: tests/test_guar… | DETECTADA |
| M_SO_NOME_EXATO | if len(nome) >= 6 and any(p.startswith(nome) for p in perigosas): -> … | 1 substituição | 14 failed, 104 passed, 13 warnings in 1.35s \| caíram: tests/test_gua… | DETECTADA |

Mutações: DETECTADAS 5, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
