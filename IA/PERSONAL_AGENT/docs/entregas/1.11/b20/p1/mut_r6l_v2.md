# Controle de mutação `mut_r6l_v2`

Alvo `tools/guarda_agentes.py`; testes `tests/test_guarda_leitura.py`; cópia `git archive HEAD` + `tools/guarda_agentes.py`, `tests/test_guarda_leitura.py`.

Coletados (selecionados, deselecionados): projeto (237, 0), cópia (237, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 237 passed, 15 warnings in 1.28s | OK |
| M_SEM_CHAMADA_R6L |         if perfil == "verificador_leitura":\n            achado = r6l… | 1 substituição | 55 failed, 182 passed, 15 warnings in 1.55s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_PARTE_A |         if nome not in SO_TEXTO: ->         if False: | 1 substituição | 8 failed, 229 passed, 15 warnings in 1.38s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_PYTEST_TEXTO |         if RE_PALAVRA_PYTEST.search(texto):\n            return "o ve… | 1 substituição | 4 failed, 233 passed, 15 warnings in 1.12s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_INTERPRETADOR_TEXTO |         if RE_TEXTO_INTERPRETADOR.search(texto): ->         if False: | 1 substituição | 3 failed, 234 passed, 15 warnings in 1.12s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_PY_NO_TEXTO | (?:python\|pythonw\|py\|pyw)(?:\d[\d.]*)?w?(?:\.exe)? -> (?:python\|p… | 1 substituição | 1 failed, 236 passed, 15 warnings in 1.09s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_NOME_SCRIPT |         if NOME_VERIFICACAO in texto.lower():\n            return "o … | 1 substituição | 3 failed, 234 passed, 15 warnings in 1.09s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_ASPAS_TIRADAS |     for texto in (limpo, sem_aspas): ->     for texto in (limpo,): | 1 substituição | 1 failed, 236 passed, 15 warnings in 1.10s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_SUBSTITUICAO |     if RE_SUBSTITUICAO.search(limpo): ->     if False: | 1 substituição | 3 failed, 234 passed, 15 warnings in 1.10s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_POWERSHELL |     if ferramenta != "Bash":\n        return f"o verificador_leitura … | 1 substituição | 1 failed, 236 passed, 15 warnings in 1.09s \| caíram: tests/test_guar… | DETECTADA |
| M_PREFIXO_SOZINHO |             if any(not re.match(r"^[A-Za-z_]\w*=", p) for p in palavr… | 1 substituição | 1 failed, 236 passed, 15 warnings in 1.11s \| caíram: tests/test_guar… | DETECTADA |
| M_R4_COMO_MECANICO | PERFIS_R4 = ("verificador", "seguranca", "verificador_leitura") -> PE… | 1 substituição | 5 failed, 232 passed, 15 warnings in 1.08s \| caíram: tests/test_guar… | DETECTADA |
| M_PERFIL_FORA | PERFIS = ("mecanico", "seguranca", "verificador", "verificador_leitur… | 1 substituição | 2 failed, 235 passed, 15 warnings in 1.11s \| caíram: tests/test_guar… | DETECTADA |
| M_A1_SEM_PULO_NO_R6 |     if perfil == "verificador_leitura":\n        return None  # plano… | 1 substituição | 5 failed, 232 passed, 15 warnings in 1.11s \| caíram: tests/test_guar… | DETECTADA |
| M_H1_SEM |         if resto and ("/" in resto[0] or "\\" in resto[0]): ->       … | 1 substituição | 6 failed, 231 passed, 15 warnings in 1.13s \| caíram: tests/test_guar… | DETECTADA |
| M_H1_SEM_BARRA_INVERTIDA | ("/" in resto[0] or "\\" in resto[0]) -> ("/" in resto[0]) | 1 substituição | 1 failed, 236 passed, 15 warnings in 1.10s \| caíram: tests/test_guar… | DETECTADA |
| M_H2_SEM |         if any(RE_ATRIBUI_PATH.match(p) for p in prefixos + resto[:1]… | 1 substituição | 6 failed, 231 passed, 15 warnings in 1.13s \| caíram: tests/test_guar… | DETECTADA |
| M_H2_SO_PREFIXOS | for p in prefixos + resto[:1]): -> for p in prefixos): | 1 substituição | 1 failed, 236 passed, 15 warnings in 1.10s \| caíram: tests/test_guar… | DETECTADA |
| M_H2_SEM_MAIS_IGUAL | RE_ATRIBUI_PATH = re.compile(r"^PATH\+?=", re.IGNORECASE) -> RE_ATRIB… | 1 substituição | 1 failed, 236 passed, 15 warnings in 1.12s \| caíram: tests/test_guar… | DETECTADA |
| M_H2_SEM_IGNORECASE | RE_ATRIBUI_PATH = re.compile(r"^PATH\+?=", re.IGNORECASE) -> RE_ATRIB… | 1 substituição | 1 failed, 236 passed, 15 warnings in 1.11s \| caíram: tests/test_guar… | DETECTADA |

Mutações: DETECTADAS 19, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
