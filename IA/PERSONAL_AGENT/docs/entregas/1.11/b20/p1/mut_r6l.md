# Controle de mutação `mut_r6l`

Alvo `tools/guarda_agentes.py`; testes `tests/test_guarda_leitura.py`; cópia `git archive HEAD` + `tools/guarda_agentes.py`, `tests/test_guarda_leitura.py`.

Coletados (selecionados, deselecionados): projeto (220, 0), cópia (220, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 220 passed, 13 warnings in 1.63s | OK |
| M_SEM_CHAMADA_R6L |         if perfil == "verificador_leitura":\n            achado = r6l… | 1 substituição | 38 failed, 182 passed, 13 warnings in 1.18s \| caíram: tests/test_gua… | DETECTADA |
| M_SEM_PARTE_A |         if nome not in SO_TEXTO:\n            return f"comando fora d… | 1 substituição | 8 failed, 212 passed, 13 warnings in 1.30s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_PARTE_B |         if RE_TEXTO_INTERPRETADOR.search(texto) or RE_PALAVRA_PYTEST.… | 1 substituição | 4 failed, 216 passed, 13 warnings in 1.06s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_PY_NO_TEXTO | (?:python\|pythonw\|py\|pyw)(?:\d[\d.]*)?w?(?:\.exe)? -> (?:python\|p… | 1 substituição | 1 failed, 219 passed, 13 warnings in 1.15s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_PYTEST_NO_TEXTO | RE_TEXTO_INTERPRETADOR.search(texto) or RE_PALAVRA_PYTEST.search(text… | 1 substituição | 1 failed, 219 passed, 13 warnings in 1.05s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_NOME_SCRIPT |         if NOME_VERIFICACAO in texto.lower():\n            return "o … | 1 substituição | 3 failed, 217 passed, 13 warnings in 1.06s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_ASPAS_TIRADAS |     for texto in (limpo, sem_aspas): ->     for texto in (limpo,): | 1 substituição | 1 failed, 219 passed, 13 warnings in 1.06s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_SUBSTITUICAO |     if RE_SUBSTITUICAO.search(limpo): ->     if False: | 1 substituição | 3 failed, 217 passed, 13 warnings in 1.05s \| caíram: tests/test_guar… | DETECTADA |
| M_SEM_POWERSHELL |     if ferramenta != "Bash":\n        return f"o verificador_leitura … | 1 substituição | 1 failed, 219 passed, 13 warnings in 1.06s \| caíram: tests/test_guar… | DETECTADA |
| M_PREFIXO_SOZINHO |             if any(not re.match(r"^[A-Za-z_]\w*=", p) for p in palavr… | 1 substituição | 1 failed, 219 passed, 13 warnings in 1.06s \| caíram: tests/test_guar… | DETECTADA |
| M_R4_COMO_MECANICO | PERFIS_R4 = ("verificador", "seguranca", "verificador_leitura") -> PE… | 1 substituição | 5 failed, 215 passed, 13 warnings in 1.04s \| caíram: tests/test_guar… | DETECTADA |
| M_PERFIL_FORA | PERFIS = ("mecanico", "seguranca", "verificador", "verificador_leitur… | 1 substituição | 2 failed, 218 passed, 13 warnings in 1.05s \| caíram: tests/test_guar… | DETECTADA |

Mutações: DETECTADAS 12, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
