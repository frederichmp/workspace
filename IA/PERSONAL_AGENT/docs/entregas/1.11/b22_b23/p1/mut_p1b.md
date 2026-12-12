# Controle de mutação `mut_p1b`

Alvo `tools/guarda_agentes.py`; testes `tests/test_guarda_git_archive_help.py`; cópia `git archive HEAD` + `tools/guarda_agentes.py`, `tests/test_guarda_git_archive_help.py`.

Coletados (selecionados, deselecionados): projeto (259, 0), cópia (259, 0), esperado 259.

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 259 passed, 13 warnings in 3.04s | OK |
| M_HELP_NA_LEITURA | "rev-list", "archive", "blame", -> "rev-list", "archive", "help", "bl… | 1 substituição | 25 failed, 234 passed, 13 warnings in 4.29s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_HELP_GLOBAL |             elif _e_help(t): ->             elif False: | 1 substituição | 17 failed, 242 passed, 13 warnings in 3.90s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_HELP_SUB |         achado = next((a for a in opcoes if _e_help(a)), None) ->    … | 1 substituição | 22 failed, 237 passed, 13 warnings in 3.85s \| caíram: tests/test_gua… | DETECTADA |
| M_HELP_DEPOIS_DO_DD |         opcoes = args[:args.index("--")] if "--" in args else args ->… | 1 substituição | 4 failed, 255 passed, 13 warnings in 3.47s \| caíram: tests/test_guar… | DETECTADA |
| M_E_HELP_2 |     return len(nome) >= 3 and "--help".startswith(nome) ->     return… | 1 substituição | 1 failed, 258 passed, 13 warnings in 3.04s \| caíram: tests/test_guar… | DETECTADA |
| M_E_HELP_4 |     return len(nome) >= 3 and "--help".startswith(nome) ->     return… | 1 substituição | 5 failed, 254 passed, 13 warnings in 3.38s \| caíram: tests/test_guar… | DETECTADA |
| M_E_HELP_SEM_IGUAL |     nome = token.split("=", 1)[0]\n    return len(nome) >= 3 ->     n… | 1 substituição | 1 failed, 258 passed, 13 warnings in 3.32s \| caíram: tests/test_guar… | DETECTADA |
| M_HELP_LISTAS_ANY | all(a in HELP_LISTAS for a in args) -> any(a in HELP_LISTAS for a in … | 1 substituição | 4 failed, 255 passed, 13 warnings in 3.38s \| caíram: tests/test_guar… | DETECTADA |
| M_HELP_SEM_ARGS | if sub == "help" and args and all( -> if sub == "help" and all( | 1 substituição | 4 failed, 255 passed, 13 warnings in 2.62s \| caíram: tests/test_guar… | DETECTADA |
| M_HELP_LISTAS_VAZIA | HELP_LISTAS = frozenset(("-a", "--all", "-g", "--guides")) -> HELP_LI… | 1 substituição | 21 failed, 238 passed, 13 warnings in 2.50s \| caíram: tests/test_gua… | DETECTADA |
| M_OUTPUT_BARRADO_NO_ARCHIVE | perigosas = tuple(p for p in OPCOES_PERIGOSAS if not (sub == "archive… | 1 substituição | 25 failed, 234 passed, 13 warnings in 1.96s \| caíram: tests/test_gua… | DETECTADA |
| M_OUTPUT_LIVRE_EM_TODOS | perigosas = tuple(p for p in OPCOES_PERIGOSAS if not (sub == "archive… | 1 substituição | 1 failed, 258 passed, 13 warnings in 2.35s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_SUB_NA_CHAMADA |             achado = _opcao_perigosa(args, sub) ->             achado… | 1 substituição | 24 failed, 235 passed, 13 warnings in 2.12s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_DESPACHO_GIT |         return _git_grava(resto, base, resolver) ->         return Fa… | 1 substituição | 71 failed, 188 passed, 13 warnings in 2.00s \| caíram: tests/test_gua… | DETECTADA |
| M_C_LITERAL_IGNORADO |                 base = {_abs(alvo, b) for b in base} ->              … | 1 substituição | 5 failed, 254 passed, 13 warnings in 2.28s \| caíram: tests/test_guar… | DETECTADA |
| M_C_NAO_LITERAL_IGNORADO |                 base = {DESCONHECIDO}\n            else: ->          … | 1 substituição | 5 failed, 254 passed, 13 warnings in 1.91s \| caíram: tests/test_guar… | DETECTADA |
| M_C_SEM_TIL | DESCONHECIDO in base or alvo.startswith("~"): -> DESCONHECIDO in base: | 1 substituição | 259 passed, 13 warnings in 2.12s | PASSOU |
| M_GLOBAL_SEM_VALOR |             k += 2 if v in OPCOES_COM_VALOR else 1\n    if k >= len(r… | 1 substituição | 3 failed, 256 passed, 13 warnings in 2.08s \| caíram: tests/test_guar… | DETECTADA |
| M_QUALQUER_SUB | resto[k][1] != "archive": -> resto[k][1] == "nenhum": | 1 substituição | 9 failed, 250 passed, 13 warnings in 2.07s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_DD_NO_ARCHIVE |         if v == "--":\n            break\n        if v in ("-o", "--o… | 1 substituição | 3 failed, 256 passed, 13 warnings in 1.92s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_O_SEPARADO | if v in ("-o", "--output"): -> if v in ("--output",): | 1 substituição | 52 failed, 207 passed, 13 warnings in 2.18s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_OUTPUT_SEPARADO | if v in ("-o", "--output"): -> if v in ("-o",): | 1 substituição | 3 failed, 256 passed, 13 warnings in 2.37s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_BRUTO_OUTPUT |             if b.startswith("--output="): ->             if False: | 1 substituição | 3 failed, 256 passed, 13 warnings in 2.40s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_BRUTO_O |             elif b.startswith("-o") and not b.startswith("--"): ->   … | 1 substituição | 3 failed, 256 passed, 13 warnings in 2.16s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_OUTPUT_IGUAL |         if v.startswith("--output="): ->         if False: | 1 substituição | 7 failed, 252 passed, 13 warnings in 2.49s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_O_COLADO |         elif v.startswith("-o") and len(v) > 2: ->         elif False: | 1 substituição | 3 failed, 256 passed, 13 warnings in 2.05s \| caíram: tests/test_guar… | DETECTADA |

Mutações: DETECTADAS 25, PASSOU 1, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: alguma PASSOU (teste cego ou controle mal desenhado: L14, L18).
