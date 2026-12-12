# Controle de mutação `mut_p1e`

Alvo `tools/guarda_agentes.py`; testes `tests/test_guarda_git_archive_help.py`; cópia `git archive HEAD` + `tools/guarda_agentes.py`, `tests/test_guarda_git_archive_help.py`.

Coletados (selecionados, deselecionados): projeto (297, 0), cópia (297, 0), esperado 297.

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 296 passed, 1 skipped, 13 warnings in 1.72s | OK |
| M_HELP_NA_LEITURA | "rev-list", "archive", "blame", -> "rev-list", "archive", "help", "bl… | 1 substituição | 25 failed, 271 passed, 1 skipped, 13 warnings in 2.15s \| caíram: tes… | DETECTADA |
| M_SEM_HELP_GLOBAL |             elif _e_help(t): ->             elif False: | 1 substituição | 17 failed, 279 passed, 1 skipped, 13 warnings in 2.69s \| caíram: tes… | DETECTADA |
| M_SEM_HELP_SUB |         achado = next((a for a in opcoes if _e_help(a)), None) ->    … | 1 substituição | 22 failed, 274 passed, 1 skipped, 13 warnings in 2.09s \| caíram: tes… | DETECTADA |
| M_HELP_DEPOIS_DO_DD |         opcoes = args[:args.index("--")] if "--" in args else args ->… | 1 substituição | 4 failed, 292 passed, 1 skipped, 13 warnings in 2.05s \| caíram: test… | DETECTADA |
| M_E_HELP_2 |     return len(nome) >= 3 and "--help".startswith(nome) ->     return… | 1 substituição | 1 failed, 295 passed, 1 skipped, 13 warnings in 2.11s \| caíram: test… | DETECTADA |
| M_E_HELP_4 |     return len(nome) >= 3 and "--help".startswith(nome) ->     return… | 1 substituição | 5 failed, 291 passed, 1 skipped, 13 warnings in 2.24s \| caíram: test… | DETECTADA |
| M_E_HELP_SEM_IGUAL |     nome = token.split("=", 1)[0]\n    return len(nome) >= 3 ->     n… | 1 substituição | 1 failed, 295 passed, 1 skipped, 13 warnings in 1.87s \| caíram: test… | DETECTADA |
| M_HELP_LISTAS_ANY | all(a in HELP_LISTAS for a in args) -> any(a in HELP_LISTAS for a in … | 1 substituição | 4 failed, 292 passed, 1 skipped, 13 warnings in 1.90s \| caíram: test… | DETECTADA |
| M_HELP_SEM_ARGS | if sub == "help" and args and all( -> if sub == "help" and all( | 1 substituição | 4 failed, 292 passed, 1 skipped, 13 warnings in 1.87s \| caíram: test… | DETECTADA |
| M_HELP_LISTAS_VAZIA | HELP_LISTAS = frozenset(("-a", "--all", "-g", "--guides")) -> HELP_LI… | 1 substituição | 29 failed, 267 passed, 1 skipped, 13 warnings in 2.08s \| caíram: tes… | DETECTADA |
| M_SEM_H_GLOBAL |             elif t == "-h" and not all( ->             elif False and… | 1 substituição | 16 failed, 280 passed, 1 skipped, 13 warnings in 1.98s \| caíram: tes… | DETECTADA |
| M_H_GLOBAL_SEMPRE |  and not all(x in HELP_LISTAS for x in tokens[i + 1:]): -> : | 1 substituição | 16 failed, 280 passed, 1 skipped, 13 warnings in 2.04s \| caíram: tes… | DETECTADA |
| M_H_GLOBAL_ANY | not all(x in HELP_LISTAS for x in tokens[i + 1:]) -> not any(x in HEL… | 1 substituição | 12 failed, 284 passed, 1 skipped, 13 warnings in 1.90s \| caíram: tes… | DETECTADA |
| M_OUTPUT_BARRADO_NO_ARCHIVE | perigosas = tuple(p for p in OPCOES_PERIGOSAS if not (sub == "archive… | 1 substituição | 25 failed, 271 passed, 1 skipped, 13 warnings in 2.04s \| caíram: tes… | DETECTADA |
| M_OUTPUT_LIVRE_EM_TODOS | perigosas = tuple(p for p in OPCOES_PERIGOSAS if not (sub == "archive… | 1 substituição | 1 failed, 295 passed, 1 skipped, 13 warnings in 1.94s \| caíram: test… | DETECTADA |
| M_SEM_SUB_NA_CHAMADA |             achado = _opcao_perigosa(args, sub) ->             achado… | 1 substituição | 24 failed, 272 passed, 1 skipped, 13 warnings in 1.96s \| caíram: tes… | DETECTADA |
| M_SEM_DESPACHO_GIT |         return _git_grava(resto, base, resolver) ->         return Fa… | 1 substituição | 78 failed, 218 passed, 1 skipped, 13 warnings in 2.52s \| caíram: tes… | DETECTADA |
| M_C_LITERAL_IGNORADO |                 base = {_abs(alvo, b) for b in base} ->              … | 1 substituição | 5 failed, 291 passed, 1 skipped, 13 warnings in 2.65s \| caíram: test… | DETECTADA |
| M_C_NAO_LITERAL_IGNORADO |                 base = {DESCONHECIDO}\n            else: ->          … | 1 substituição | 11 failed, 285 passed, 1 skipped, 13 warnings in 2.46s \| caíram: tes… | DETECTADA |
| M_C_SEM_TIL | DESCONHECIDO in base or alvo.startswith("~"): -> DESCONHECIDO in base: | 1 substituição | 6 failed, 290 passed, 1 skipped, 13 warnings in 2.23s \| caíram: test… | DETECTADA |
| M_GLOBAL_SEM_VALOR |             k += 2 if v in OPCOES_COM_VALOR else 1\n    if k >= len(r… | 1 substituição | 3 failed, 293 passed, 1 skipped, 13 warnings in 2.30s \| caíram: test… | DETECTADA |
| M_QUALQUER_SUB | resto[k][1] != "archive": -> resto[k][1] == "nenhum": | 1 substituição | 9 failed, 287 passed, 1 skipped, 13 warnings in 2.24s \| caíram: test… | DETECTADA |
| M_SEM_DD_NO_ARCHIVE |         if v == "--":\n            break\n        if v in ("-o", "--o… | 1 substituição | 3 failed, 293 passed, 1 skipped, 13 warnings in 2.12s \| caíram: test… | DETECTADA |
| M_SEM_O_SEPARADO | if v in ("-o", "--output"): -> if v in ("--output",): | 1 substituição | 59 failed, 237 passed, 1 skipped, 13 warnings in 2.32s \| caíram: tes… | DETECTADA |
| M_SEM_OUTPUT_SEPARADO | if v in ("-o", "--output"): -> if v in ("-o",): | 1 substituição | 3 failed, 293 passed, 1 skipped, 13 warnings in 2.13s \| caíram: test… | DETECTADA |
| M_SEM_BRUTO_OUTPUT |             if b.startswith("--output="): ->             if False: | 1 substituição | 3 failed, 293 passed, 1 skipped, 13 warnings in 2.01s \| caíram: test… | DETECTADA |
| M_SEM_BRUTO_O |             elif b.startswith("-o") and not b.startswith("--"): ->   … | 1 substituição | 3 failed, 293 passed, 1 skipped, 13 warnings in 2.06s \| caíram: test… | DETECTADA |
| M_SEM_OUTPUT_IGUAL |         if v.startswith("--output="): ->         if False: | 1 substituição | 7 failed, 289 passed, 1 skipped, 13 warnings in 1.99s \| caíram: test… | DETECTADA |
| M_SEM_O_COLADO |         elif v.startswith("-o") and len(v) > 2: ->         elif False: | 1 substituição | 3 failed, 293 passed, 1 skipped, 13 warnings in 2.03s \| caíram: test… | DETECTADA |

Mutações: DETECTADAS 29, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
