# Controle de mutação `p4_ps1`

Alvo `docs/entregas/1.11/sqlv2/janela/pre/pre_ambiente.ps1`; testes `tests/test_roteiros_janela.py`; cópia `git archive HEAD` + `docs/entregas/1.11/sqlv2/janela/pre/pre_ambiente.ps1`, `docs/entregas/1.11/sqlv2/roteiro_janela.md`, `tests/test_roteiros_janela.py`.

Coletados (selecionados, deselecionados): projeto (105, 0), cópia (105, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 105 passed, 13 warnings in 1.00s | OK |
| M_P4_CONN_GET_CONTENT | (Test-Path -LiteralPath ($dirConexao + 'conn_startup_kill.sql')) -> (… | 1 substituição | 6 failed, 99 passed, 13 warnings in 1.09s \| caíram: tests/test_rotei… | DETECTADA |
| M_P4_SEM_ITEM_USER | GetEnvironmentVariable('STREAMLIT_SERVER_ADDRESS', 'User') -> GetEnvi… | 1 substituição | 1 failed, 104 passed, 13 warnings in 1.03s \| caíram: tests/test_rote… | DETECTADA |
| M_P4_SEM_LISTENER_PASSA | ($escuta.Count -ge 1) -> ($escuta.Count -ge 0) | 1 substituição | 1 failed, 104 passed, 13 warnings in 0.99s \| caíram: tests/test_rote… | DETECTADA |
| M_P4_REVISAO_ERRADA | $revisao = '1110a243fdf4706b3f48f1d95db1a4f5529b4d41' -> $revisao = '… | 1 substituição | 1 failed, 104 passed, 13 warnings in 1.04s \| caíram: tests/test_rote… | DETECTADA |
| M_P4_USUARIO_FIXO | if (-not $hfHome) { $hfHome = Join-Path $env:USERPROFILE ('.' + 'cach… | 1 substituição | 1 failed, 104 passed, 13 warnings in 1.03s \| caíram: tests/test_rote… | DETECTADA |
| M_P4_SQLPLUS_INICIA | $sqlplus = @(Get-Process -Name sqlplus -ErrorAction SilentlyContinue)… | 1 substituição | 1 failed, 104 passed, 13 warnings in 1.03s \| caíram: tests/test_rote… | DETECTADA |
| M_P4_LOOPBACK_QUALQUER | $endereco -in '127.0.0.1', '::1' -> $endereco -in '127.0.0.1', '::1',… | 1 substituição | 105 passed, 13 warnings in 0.86s | PASSOU |

Mutações: DETECTADAS 6, PASSOU 1, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: alguma PASSOU (teste cego ou controle mal desenhado: L14, L18).
