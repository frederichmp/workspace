# R3 do re-ensaio (plano 1.11-ensaio-geral-ajustes, passo 8): passos 6, 7, 7c e 8 do roteiro, num unico pwsh filho.
# As variaveis existem so neste processo (autorizacao escrita do responsavel, 12:04:45). Para no primeiro criterio que falhar.
$ErrorActionPreference = 'Stop'
$P = 'C:\AgentDBA\ensaio_geral_ajustes\1158_r2_janela'
$RAIZ = '<perfil>\<onedrive>\Workspace\IA\PERSONAL_AGENT'
$T0 = '2026-12-04 11:58:20.684183'
function Parar($m) { Write-Host ('PARAR: ' + $m); exit 1 }

$env:ORACLE_SANDBOX = '1'
$env:OPS_KILL_PKG_VERSAO = '2'
$env:PYTHONDONTWRITEBYTECODE = '1'
Set-Location $RAIZ

# Passo 6
$o6 = @('== passo 6 ' + (Get-Date -Format o))
$u = [Environment]::GetEnvironmentVariable('OPS_KILL_PKG_VERSAO', 'User')
$m = [Environment]::GetEnvironmentVariable('OPS_KILL_PKG_VERSAO', 'Machine')
$o6 += "perfil User=[$u] Machine=[$m]"
$procs = @(Get-CimInstance Win32_Process -Filter "Name = 'python.exe' OR Name = 'streamlit.exe'" | Where-Object { $_.CommandLine -match 'main\.py|src\.main|app\.py' })
foreach ($p in $procs) { $o6 += ('processo ' + $p.ProcessId + ' ' + $p.Name + ' ' + $p.CreationDate) }
$o6 += ('processos da CLI ou da Web: ' + $procs.Count + ' (o re-ensaio nao subiu o passo 3; esperado 0)')
$caminhos = @("$env:APPDATA\Code\User\settings.json", '.vscode\settings.json', '..\..\.vscode\settings.json')
for ($i = 0; $i -lt 3; $i++) { $o6 += ("Test-Path settings.json [$i]: " + (Test-Path -LiteralPath $caminhos[$i])) }
$sel = @(Select-String -Path $caminhos -Pattern 'OPS_KILL_PKG_VERSAO' -ErrorAction Stop)
$o6 += ('Select-String: ' + $sel.Count + ' ocorrencias')
$o6 | Set-Content -Encoding utf8 "$P\r3_6_janela_pytest.txt"; $o6 | Write-Host
if ($u -or $m -or $procs.Count -ne 0 -or $sel.Count -ne 0) { Parar 'passo 6 nao conferiu' }

# Passo 7
Write-Host ('== passo 7 ' + (Get-Date -Format o))
python -m pytest -q -rs -p no:cacheprovider tests/test_oracle_kill.py::test_sandbox_kill_sessao_valida_encerrada *> "$P\r3_7_primeiro_kill.txt"
$rc7 = $LASTEXITCODE
Add-Content "$P\r3_7_primeiro_kill.txt" "rc=$rc7"
Get-Content "$P\r3_7_primeiro_kill.txt" -Tail 3 | Write-Host
Write-Host ('fim passo 7 ' + (Get-Date -Format o))
if ($rc7 -ne 0 -or -not (Select-String -Path "$P\r3_7_primeiro_kill.txt" -Pattern '^1 passed' -Quiet)) { Parar 'passo 7 sem 1 passed' }

# Passo 7c (sessao SQL*Plus propria, STARTUPADMIN, na pasta da rodada com o t0.sql)
Write-Host ('== passo 7c ' + (Get-Date -Format o))
Set-Location $P
& 'C:\app\oracle\client\instantclient_23_26\sqlplus.exe' -S -L /nolog '@r3_7c_driver.sql' *> "$P\r3_7c_stdout.txt"
$rc7c = $LASTEXITCODE
Set-Location $RAIZ
Write-Host "rc 7c=$rc7c"
if ($rc7c -ne 0) { Parar '7c com erro' }
$conf = Get-Content "$P\r3_7_conferencia_janela.txt"
$ref = @($conf | Where-Object { $_ -match ('^T0 \(t0\.sql\)\s+' + [regex]::Escape($T0)) })
$tent = @($conf | Where-Object { $_ -match ('^' + [regex]::Escape($T0) + ' ') })
$tent | ForEach-Object { Write-Host ($_ -replace '\s+', ' ') }
if ($ref.Count -ne 1) { Parar '7c sem referencia T0 (t0.sql) e o t0 anotado' }
if ($tent.Count -ne 1 -or $tent[0] -notmatch ' STARTUP_KILL ' -or ([regex]::Matches($tent[0], 'ENCERRADA')).Count -ne 2) { Parar '7c: a tentativa do passo 7 nao e a unica ou nao esta ENCERRADA' }
Write-Host 'OK 7c: referencia T0 (t0.sql), uma tentativa, ENCERRADA'
Write-Host ('fim 7c / ■ ' + (Get-Date -Format o))

# Passo 8
Write-Host ('== passo 8 ' + (Get-Date -Format o))
python -m pytest -q -rs -p no:cacheprovider -m sandbox_only tests/test_oracle_kill.py *> "$P\r3_8_demais.txt"
$rc8 = $LASTEXITCODE
Add-Content "$P\r3_8_demais.txt" "rc=$rc8"
Get-Content "$P\r3_8_demais.txt" -Tail 4 | Write-Host
Write-Host ('fim passo 8 ' + (Get-Date -Format o))
if ($rc8 -ne 0) { Parar 'passo 8 com falha' }
exit 0
