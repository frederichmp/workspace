# Provisório do P1 do plano 1.11-b7 (prova do lançador e da ExecutionPolicy). Não é o lançador de produção:
# o definitivo é tools/preparar_entrada_web.ps1, escrito no P2. Uso: dot-source no mesmo pwsh, antes do streamlit run.
# API comum ao pwsh 7 e ao Windows PowerShell 5.1 (C006, X1): RandomNumberGenerator::Create().GetBytes($buf).
$ErrorActionPreference = 'Stop'
$buf = New-Object byte[] 32
$rng = [Security.Cryptography.RandomNumberGenerator]::Create()
try { $rng.GetBytes($buf) } finally { $rng.Dispose() }
$tokenB7 = [Convert]::ToBase64String($buf).TrimEnd('=').Replace('+', '-').Replace('/', '_')
$dirB7 = Join-Path $env:LOCALAPPDATA 'AgentDBA\run'
New-Item -ItemType Directory -Force -Path $dirB7 | Out-Null
$arqB7 = Join-Path $dirB7 'web_entrada.url'
Set-Content -LiteralPath $arqB7 -Value @('[InternetShortcut]', "URL=http://127.0.0.1:8501/?k=$tokenB7") -Encoding ascii
$env:AGENTDBA_WEB_TOKEN = $tokenB7
Remove-Variable tokenB7, buf
Write-Output "Entrada da Web: $arqB7"
