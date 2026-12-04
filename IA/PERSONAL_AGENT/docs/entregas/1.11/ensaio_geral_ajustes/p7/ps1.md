# Controle de mutação `ps1`

Alvo `docs/entregas/1.11/sqlv2/kill_fechamento/ensaio_releitura.ps1`; testes `tests/test_ensaio_releitura.py`; cópia `git archive HEAD` + `docs/entregas/1.11/sqlv2/kill_fechamento/ensaio_releitura.ps1`, `tests/test_ensaio_releitura.py`.

Coletados (selecionados, deselecionados): projeto (28, 0), cópia (28, 0).

| Mutação | Troca | Contagem | Resultado | Status |
|---|---|---|---|---|
| m0 | sem mutação | - | 28 passed, 13 warnings in 10.34s | OK |
| M_P7_SEM_ORDEM_GERAL | if (-not ($cab1 -lt $sent -and $sent -lt $ger0 -and $ger1 -lt $rel0))… | 1 substituição | 2 failed, 26 passed, 13 warnings in 11.29s \| caíram: tests/test_ensa… | DETECTADA |
| M_P7_SEM_ORDEM_RELEITURA | if ($relX -le $rel0) { Parar 'releitura fora de ordem' } ->  | 1 substituição | 2 failed, 26 passed, 13 warnings in 10.86s \| caíram: tests/test_ensa… | DETECTADA |
| M_P7_SEM_ORDEM_GERACAO | if ($gerX -le $ger0) { Parar 'geracao da ref fora de ordem' } ->  | 1 substituição | 2 failed, 26 passed, 13 warnings in 10.72s \| caíram: tests/test_ensa… | DETECTADA |
| M_P7_CONTENDO_SEM_UNICIDADE | if ($linhas[$i].Contains($texto)) { $i } }) -> if ($linhas[$i].Contai… | 1 substituição | 2 failed, 26 passed, 13 warnings in 12.06s \| caíram: tests/test_ensa… | DETECTADA |
| M_P7_UNICO_SEM_UNICIDADE | if ($linhas[$i].Trim() -eq $texto) { $i } }) -> if ($linhas[$i].Trim(… | 1 substituição | 4 failed, 24 passed, 13 warnings in 10.84s \| caíram: tests/test_ensa… | DETECTADA |
| M_P7_SEGUNDA_SET_VERIFY | $cab1 = Proxima 'SET VERIFY OFF' $cab0 -> $cab1 = Proxima 'SET VERIFY… | 1 substituição | 6 failed, 22 passed, 13 warnings in 10.36s \| caíram: tests/test_ensa… | DETECTADA |
| M_P7_SEM_SENTINELA | $bloco += $linhas[$sent] ->  | 1 substituição | 2 failed, 26 passed, 13 warnings in 10.55s \| caíram: tests/test_ensa… | DETECTADA |
| M_P7_TRECHO_A_MAIS | $bloco += $linhas[$rel0..$rel1] -> $bloco += $linhas[$rel0..($rel1 + … | 1 substituição | 2 failed, 26 passed, 13 warnings in 10.37s \| caíram: tests/test_ensa… | DETECTADA |
| M_P7_SOBRESCREVE | if (Test-Path -LiteralPath $destino) { Parar 'bloco_releitura.sql ja … | 1 substituição | 2 failed, 26 passed, 13 warnings in 10.41s \| caíram: tests/test_ensa… | DETECTADA |
| M_P7_SEM_SELECT_USER | $bloco += 'SELECT USER AS conta FROM dual;' ->  | 1 substituição | 2 failed, 26 passed, 13 warnings in 10.55s \| caíram: tests/test_ensa… | DETECTADA |
| M_P7_LEITURA_NET_A_MAIS | [System.IO.File]::WriteAllLines($destino, [string[]]$bloco) -> $null … | 1 substituição | 1 failed, 27 passed, 13 warnings in 10.44s \| caíram: tests/test_ensa… | DETECTADA |

Mutações: DETECTADAS 11, PASSOU 0, INVÁLIDAS 0, ERRO 0 (INVÁLIDA e ERRO nunca contam como mortas).
Resultado: todas DETECTADAS.
