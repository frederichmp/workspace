# Controle de mutação `mut_p3_a5`

Alvo `docs/entregas/1.11/sqlv2/roteiro_janela.md`; testes `tests/test_roteiros_janela.py`; cópia `git archive HEAD` + `docs/entregas/1.11/sqlv2/roteiro_janela.md`, `tests/test_roteiros_janela.py`.

Coletados (selecionados, deselecionados): projeto (147, 0), cópia (147, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 147 passed, 13 warnings in 7.85s | OK |
| M_A5_QUALQUER_PYTHON | **primeiro o `python.exe` do `app.py`** que é dono do listener da 850… | 1 substituição | 1 failed, 146 passed, 13 warnings in 7.91s \| caíram: tests/test_rote… | DETECTADA |
| M_A5_OUTRA_PORTA | que é dono do listener da 8501 -> que é dono do listener da 8502 | 1 substituição | 1 failed, 146 passed, 13 warnings in 7.83s \| caíram: tests/test_rote… | DETECTADA |
| M_A5_STDOUT_SEM_PASTA | , gravado na pasta da janela, `docs/entregas/1.11/sqlv2/janela/` da l… | 1 substituição | 1 failed, 146 passed, 13 warnings in 8.67s \| caíram: tests/test_rote… | DETECTADA |
| M_A5_STDOUT_ONEDRIVE | gravado na pasta da janela, `docs/entregas/1.11/sqlv2/janela/` da lin… | 1 substituição | 1 failed, 146 passed, 13 warnings in 7.94s \| caíram: tests/test_rote… | DETECTADA |
| M_A5_SEM_L57 |  e redigido pela L57 antes de qualquer commit) -> ) | 1 substituição | 1 failed, 146 passed, 13 warnings in 8.03s \| caíram: tests/test_rote… | DETECTADA |

Mutações: DETECTADAS 5, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
