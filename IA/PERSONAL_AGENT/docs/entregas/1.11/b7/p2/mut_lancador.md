# Controle de mutação `mut_lancador`

Alvo `tools/preparar_entrada_web.ps1`; testes `tests/test_entrada_web.py::test_lancador_grava_o_arquivo_define_a_variavel_e_nao_imprime_o_token`, `tests/test_entrada_web.py::test_lancador_sem_localappdata_falha_e_tira_a_variavel_antiga`, `tests/test_entrada_web.py::test_lancador_so_usa_api_comum_aos_dois_motores`; cópia `git archive HEAD` + `app.py`, `tools/preparar_entrada_web.ps1`, `tests/_entrada_web.py`, `tests/test_entrada_web.py`, `tests/test_fluxo_web.py`, `tests/test_carga_env_entrada.py`, `tests/test_rag_offline.py`.

Coletados (selecionados, deselecionados): projeto (5, 0), cópia (5, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 5 passed, 13 warnings in 3.48s | OK |
| M_B7_LANCADOR_IMPRIME_URL |     Write-Output "Entrada da Web: $arq" ->     Write-Output "Entrada … | 1 substituição | 3 failed, 2 passed, 13 warnings in 2.83s \| caíram: tests/test_entrad… | DETECTADA |
| M_B7_LANCADOR_SEM_LIMPAR_VAR |     $env:AGENTDBA_WEB_TOKEN = $null\n ->  | 1 substituição | 2 failed, 3 passed, 13 warnings in 3.69s \| caíram: tests/test_entrad… | DETECTADA |
| M_B7_LANCADOR_VAZA_ESCOPO | \n& {\n -> \n. {\n | 1 substituição | 2 failed, 3 passed, 13 warnings in 2.94s \| caíram: tests/test_entrad… | DETECTADA |

Mutações: DETECTADAS 3, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
