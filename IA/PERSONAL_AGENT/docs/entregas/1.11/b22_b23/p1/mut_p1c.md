# Controle de mutação `mut_p1c`

Alvo `tools/guarda_agentes.py`; testes `tests/test_guarda_git_archive_help.py`; cópia `git archive HEAD` + `tools/guarda_agentes.py`, `tests/test_guarda_git_archive_help.py`.

Coletados (selecionados, deselecionados): projeto (268, 0), cópia (268, 0), esperado 268.

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 268 passed, 13 warnings in 1.79s | OK |
| M_HELP_NA_LEITURA | "rev-list", "archive", "blame", -> "rev-list", "archive", "help", "bl… | 1 substituição | 25 failed, 243 passed, 13 warnings in 2.39s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_HELP_GLOBAL |             elif _e_help(t): ->             elif False: | 1 substituição | 17 failed, 251 passed, 13 warnings in 2.32s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_HELP_SUB |         achado = next((a for a in opcoes if _e_help(a)), None) ->    … | 1 substituição | 22 failed, 246 passed, 13 warnings in 2.00s \| caíram: tests/test_gua… | DETECTADA |
| M_HELP_DEPOIS_DO_DD |         opcoes = args[:args.index("--")] if "--" in args else args ->… | 1 substituição | 4 failed, 264 passed, 13 warnings in 2.02s \| caíram: tests/test_guar… | DETECTADA |
| M_E_HELP_2 |     return len(nome) >= 3 and "--help".startswith(nome) ->     return… | 1 substituição | 1 failed, 267 passed, 13 warnings in 1.91s \| caíram: tests/test_guar… | DETECTADA |
| M_E_HELP_4 |     return len(nome) >= 3 and "--help".startswith(nome) ->     return… | 1 substituição | 5 failed, 263 passed, 13 warnings in 1.98s \| caíram: tests/test_guar… | DETECTADA |
| M_E_HELP_SEM_IGUAL |     nome = token.split("=", 1)[0]\n    return len(nome) >= 3 ->     n… | 1 substituição | 1 failed, 267 passed, 13 warnings in 2.03s \| caíram: tests/test_guar… | DETECTADA |
| M_HELP_LISTAS_ANY | all(a in HELP_LISTAS for a in args) -> any(a in HELP_LISTAS for a in … | 1 substituição | 4 failed, 264 passed, 13 warnings in 2.24s \| caíram: tests/test_guar… | DETECTADA |
| M_HELP_SEM_ARGS | if sub == "help" and args and all( -> if sub == "help" and all( | 1 substituição | 4 failed, 264 passed, 13 warnings in 2.50s \| caíram: tests/test_guar… | DETECTADA |
| M_HELP_LISTAS_VAZIA | HELP_LISTAS = frozenset(("-a", "--all", "-g", "--guides")) -> HELP_LI… | 1 substituição | 21 failed, 247 passed, 13 warnings in 2.05s \| caíram: tests/test_gua… | DETECTADA |
| M_OUTPUT_BARRADO_NO_ARCHIVE | perigosas = tuple(p for p in OPCOES_PERIGOSAS if not (sub == "archive… | 1 substituição | 25 failed, 243 passed, 13 warnings in 3.26s \| caíram: tests/test_gua… | DETECTADA |
| M_OUTPUT_LIVRE_EM_TODOS | perigosas = tuple(p for p in OPCOES_PERIGOSAS if not (sub == "archive… | 1 substituição | 1 failed, 267 passed, 13 warnings in 4.32s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_SUB_NA_CHAMADA |             achado = _opcao_perigosa(args, sub) ->             achado… | 1 substituição | 24 failed, 244 passed, 13 warnings in 2.00s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_DESPACHO_GIT |         return _git_grava(resto, base, resolver) ->         return Fa… | 1 substituição | 78 failed, 190 passed, 13 warnings in 2.76s \| caíram: tests/test_gua… | DETECTADA |
| M_C_LITERAL_IGNORADO |                 base = {_abs(alvo, b) for b in base} ->              … | 1 substituição | 5 failed, 263 passed, 13 warnings in 2.58s \| caíram: tests/test_guar… | DETECTADA |
| M_C_NAO_LITERAL_IGNORADO |                 base = {DESCONHECIDO}\n            else: ->          … | 1 substituição | 11 failed, 257 passed, 13 warnings in 3.70s \| caíram: tests/test_gua… | DETECTADA |
| M_C_SEM_TIL | DESCONHECIDO in base or alvo.startswith("~"): -> DESCONHECIDO in base: | 1 substituição | 6 failed, 262 passed, 13 warnings in 3.55s \| caíram: tests/test_guar… | DETECTADA |
| M_GLOBAL_SEM_VALOR |             k += 2 if v in OPCOES_COM_VALOR else 1\n    if k >= len(r… | 1 substituição | 3 failed, 265 passed, 13 warnings in 1.92s \| caíram: tests/test_guar… | DETECTADA |
| M_QUALQUER_SUB | resto[k][1] != "archive": -> resto[k][1] == "nenhum": | 1 substituição | 9 failed, 259 passed, 13 warnings in 2.65s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_DD_NO_ARCHIVE |         if v == "--":\n            break\n        if v in ("-o", "--o… | 1 substituição | 3 failed, 265 passed, 13 warnings in 2.02s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_O_SEPARADO | if v in ("-o", "--output"): -> if v in ("--output",): | 1 substituição | 59 failed, 209 passed, 13 warnings in 3.05s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_OUTPUT_SEPARADO | if v in ("-o", "--output"): -> if v in ("-o",): | 1 substituição | 3 failed, 265 passed, 13 warnings in 3.31s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_BRUTO_OUTPUT |             if b.startswith("--output="): ->             if False: | 1 substituição | 3 failed, 265 passed, 13 warnings in 3.29s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_BRUTO_O |             elif b.startswith("-o") and not b.startswith("--"): ->   … | 1 substituição | 3 failed, 265 passed, 13 warnings in 3.74s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_OUTPUT_IGUAL |         if v.startswith("--output="): ->         if False: | 1 substituição | 7 failed, 261 passed, 13 warnings in 3.70s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_O_COLADO |         elif v.startswith("-o") and len(v) > 2: ->         elif False: | 1 substituição | 3 failed, 265 passed, 13 warnings in 3.99s \| caíram: tests/test_guar… | DETECTADA |

Mutações: DETECTADAS 26, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
