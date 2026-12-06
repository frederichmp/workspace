# Controle de mutação `mut_p2_a1b`

Alvo `docs/entregas/1.11/sqlv2/roteiro_janela.md`; testes `tests/test_roteiros_janela.py`; cópia `git archive HEAD` + `docs/entregas/1.11/sqlv2/roteiro_janela.md`, `tests/test_roteiros_janela.py`.

Coletados (selecionados, deselecionados): projeto (146, 0), cópia (146, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 146 passed, 13 warnings in 7.18s | OK |
| M_A1_SEM_RESTRICAO | **Só no MODELO** (plano `1.11-pos-revisao-9b`, A1): antes de abrir o … | 1 substituição | 1 failed, 145 passed, 13 warnings in 7.39s \| caíram: tests/test_rote… | DETECTADA |
| M_A1_PRODUCAO_PERMITIDA | **Só no MODELO** (plano -> **No MODELO e em produção** (plano | 1 substituição | 1 failed, 145 passed, 13 warnings in 7.29s \| caíram: tests/test_rote… | DETECTADA |
| M_A1_SESSAO_FORA_DO_MODELO | e a sessão principal não abre nem controla o alvo. -> e a sessão prin… | 1 substituição | 1 failed, 145 passed, 13 warnings in 7.91s \| caíram: tests/test_rote… | DETECTADA |
| M_A1_RESTRICAO_NO_FIM | **Alvo do 9b aberto pela sessão principal** (plano `1.11-pendentes-9b… | 1 substituição | 2 failed, 144 passed, 13 warnings in 7.18s \| caíram: tests/test_rote… | DETECTADA |
| M_A1_OPERADOR_OU_SESSAO | o alvo é aberto pelo operador, como -> o alvo é aberto pelo operador … | 1 substituição | 1 failed, 145 passed, 13 warnings in 7.05s \| caíram: tests/test_rote… | DETECTADA |
| M_A1_SEM_CONFERIR_SERVICE | antes de abrir o alvo, a sessão confere, sem conectar, que o service … | 1 substituição | 1 failed, 145 passed, 13 warnings in 7.15s \| caíram: tests/test_rote… | DETECTADA |
| M_A1_PRIMEIRO_ARROBA | depois do último `@` da única -> depois do `@` da única | 1 substituição | 1 failed, 145 passed, 13 warnings in 7.13s \| caíram: tests/test_rote… | DETECTADA |
| M_A1_SEM_CASAMENTO_MOSTRA |  o filtro mostra só o trecho casado, nunca o resto de uma substituiçã… | 1 substituição | 1 failed, 145 passed, 13 warnings in 6.98s \| caíram: tests/test_rote… | DETECTADA |
| M_A1_SEM_EXCECAO_UNICA |  (única exceção à regra da seção Contas e scripts de conexão) ->  | 1 substituição | 1 failed, 145 passed, 13 warnings in 7.00s \| caíram: tests/test_rote… | DETECTADA |
| M_A1_LINHA_9B_SEM_MODELO | abaixo da tabela) (só no MODELO) -> abaixo da tabela) | 1 substituição | 1 failed, 145 passed, 13 warnings in 7.04s \| caíram: tests/test_rote… | DETECTADA |

Mutações: DETECTADAS 10, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
