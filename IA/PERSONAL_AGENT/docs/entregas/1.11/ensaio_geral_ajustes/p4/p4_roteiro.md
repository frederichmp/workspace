# Controle de mutação `p4_roteiro`

Alvo `docs/entregas/1.11/sqlv2/roteiro_janela.md`; testes `tests/test_roteiros_janela.py`; cópia `git archive HEAD` + `docs/entregas/1.11/sqlv2/janela/pre/pre_ambiente.ps1`, `docs/entregas/1.11/sqlv2/roteiro_janela.md`, `tests/test_roteiros_janela.py`.

Coletados (selecionados, deselecionados): projeto (105, 0), cópia (105, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 105 passed, 13 warnings in 0.93s | OK |
| M_P4_CLI_NAO_TERMINA | a CLI sobe, mostra o aviso e **termina** (`exit`) **antes** de a Web … | 1 substituição | 1 failed, 104 passed, 13 warnings in 1.04s \| caíram: tests/test_rote… | DETECTADA |
| M_P4_SEM_CANAL_WEB | traz o aviso com "Canal: WEB" -> traz o aviso | 1 substituição | 1 failed, 104 passed, 13 warnings in 1.02s \| caíram: tests/test_rote… | DETECTADA |
| M_P4_SEM_ACIMA_DO_TITULO | **acima do título** da página -> no topo da página | 1 substituição | 1 failed, 104 passed, 13 warnings in 1.03s \| caíram: tests/test_rote… | DETECTADA |
| M_P4_SEM_PRE_REQUISITO | 5. **Pré-checagem do ambiente** -> 5. **Conferência do ambiente** | 1 substituição | 1 failed, 104 passed, 13 warnings in 1.04s \| caíram: tests/test_rote… | DETECTADA |
| M_P4_STREAMLIT_SEM_PORTA | Só então a Web, com `streamlit run app.py --server.address 127.0.0.1 … | 1 substituição | 2 failed, 103 passed, 13 warnings in 1.11s \| caíram: tests/test_rote… | DETECTADA |
| M_P4_FALHA_PASSA | **nenhuma linha pode ser `FALHA` ou `AUSENTE`** -> linhas `FALHA` pod… | 1 substituição | 1 failed, 104 passed, 13 warnings in 1.02s \| caíram: tests/test_rote… | DETECTADA |

Mutações: DETECTADAS 6, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
