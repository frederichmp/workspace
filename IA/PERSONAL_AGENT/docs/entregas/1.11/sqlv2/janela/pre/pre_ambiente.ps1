# Pre-checagem do ambiente da janela (plano 1.11-ensaio-geral-ajustes, passo 4: AJ3, AJ4, AJ8, AJ10, AJ11).
# SO LEITURA: nao grava arquivo, nao altera variavel, nao conecta ao banco, nao para processo.
# Saida: uma linha OK ou FALHA por item (nos scripts de conexao: OK ou AUSENTE), sem valores sensiveis.
# Os scripts de conexao so passam por Test-Path: o conteudo deles nunca e lido, e nenhum caminho de usuario e impresso.
# Uso, de qualquer pasta: powershell -File <este arquivo>. Codigo de saida: 0 se nenhum item falhou, 1 caso contrario.

$script:falhas = 0

function Item($rotulo, $ok, $rotuloFalha = 'FALHA') {
    if ($ok) {
        Write-Host ('OK     ' + $rotulo)
    } else {
        $script:falhas++
        Write-Host ($rotuloFalha + ' ' + $rotulo)
    }
}

# 1. Ollama instalado e com o modelo qwen2.5:7b
$ollama = Get-Command ollama -ErrorAction SilentlyContinue
Item 'ollama instalado' ($null -ne $ollama)
$lista = ''
if ($ollama) { $lista = (& ollama list 2>$null | Out-String) }
Item 'ollama list tem qwen2.5:7b' ($lista -match '(?m)^qwen2\.5:7b\s')

# 2. Porta 11434 escutando so em loopback (sem listener tambem e FALHA)
$escuta = @(Get-NetTCPConnection -State Listen -LocalPort 11434 -ErrorAction SilentlyContinue)
$foraDoLoopback = @($escuta | Where-Object { $_.LocalAddress -notin '127.0.0.1', '::1' })
Item 'porta 11434 escutando so em loopback' (($escuta.Count -ge 1) -and ($foraDoLoopback.Count -eq 0))

# 3. Scripts de conexao: so Test-Path, nome e OK ou AUSENTE (nunca o conteudo)
$dirConexao = 'C:\app\oracle\'
Item 'conn_startupadmin.sql' (Test-Path -LiteralPath ($dirConexao + 'conn_startupadmin.sql')) 'AUSENTE'
Item 'conn_startup_diag.sql' (Test-Path -LiteralPath ($dirConexao + 'conn_startup_diag.sql')) 'AUSENTE'
Item 'conn_startup_kill.sql' (Test-Path -LiteralPath ($dirConexao + 'conn_startup_kill.sql')) 'AUSENTE'

# 4. sqlplus.exe locais (AJ11): nenhum deve estar aberto; se houver, lista PID e data de inicio
$sqlplus = @(Get-Process -Name sqlplus -ErrorAction SilentlyContinue)
Item 'nenhum sqlplus.exe aberto' ($sqlplus.Count -eq 0)
foreach ($p in $sqlplus) {
    Write-Host ('       sqlplus.exe PID ' + $p.Id + ' iniciado em ' + $p.StartTime.ToString('yyyy-MM-dd HH:mm'))
}

# 5. Snapshot do modelo de embeddings na revisao fixa (AJ10), sob o HF_HOME, caminho montado na execucao
$revisao = '1110a243fdf4706b3f48f1d95db1a4f5529b4d41'
$hfHome = $env:HF_HOME
if (-not $hfHome) { $hfHome = Join-Path $env:USERPROFILE ('.' + 'cache\huggingface') }
$snapshot = Join-Path $hfHome ('hub\models--sentence-transformers--all-MiniLM-L6-v2\snapshots\' + $revisao)
Item 'snapshot do HF na revisao fixa' (Test-Path -LiteralPath $snapshot -PathType Container)

# 6. Streamlit so em loopback (AJ8): config.toml versionado e STREAMLIT_SERVER_ADDRESS ausente em shell, User e Machine
$raiz = Join-Path $PSScriptRoot '..\..\..\..\..\..'
$toml = ''
$arquivoToml = Join-Path $raiz '.streamlit\config.toml'
if (Test-Path -LiteralPath $arquivoToml) { $toml = [System.IO.File]::ReadAllText($arquivoToml) }
$servidor = ''
if ($toml -match '(?ms)^\[server\]\s*(.*?)(?=^\[|\z)') { $servidor = $Matches[1] }
$endereco = ''
if ($servidor -match '(?m)^\s*address\s*=\s*"([^"]*)"') { $endereco = $Matches[1] }
Item 'config.toml com server.address em loopback' ($endereco -in '127.0.0.1', '::1')
Item 'config.toml com server.port 8501' ($servidor -match '(?m)^\s*port\s*=\s*8501\s*$')
Item 'STREAMLIT_SERVER_ADDRESS ausente no shell' ([string]::IsNullOrEmpty([Environment]::GetEnvironmentVariable('STREAMLIT_SERVER_ADDRESS', 'Process')))
Item 'STREAMLIT_SERVER_ADDRESS ausente em User' ([string]::IsNullOrEmpty([Environment]::GetEnvironmentVariable('STREAMLIT_SERVER_ADDRESS', 'User')))
Item 'STREAMLIT_SERVER_ADDRESS ausente em Machine' ([string]::IsNullOrEmpty([Environment]::GetEnvironmentVariable('STREAMLIT_SERVER_ADDRESS', 'Machine')))
# 7. Nenhuma variavel STREAMLIT_* em shell, User e Machine (plano 1.11-residuais-9b, C3): qualquer uma sobrepoe o
# config.toml (allowedHosts, CORS, API de agente). So os nomes sao usados; nenhum valor e impresso.
$streamlitVars = @(foreach ($escopo in 'Process', 'User', 'Machine') { [Environment]::GetEnvironmentVariables($escopo).Keys | Where-Object { $_ -like 'STREAMLIT_*' } })
Item 'nenhuma variavel STREAMLIT_* em shell, User e Machine' ($streamlitVars.Count -eq 0)

if ($script:falhas -gt 0) {
    Write-Host ('Resultado: ' + $script:falhas + ' item(ns) com FALHA ou AUSENTE')
    exit 1
}
Write-Host 'Resultado: todos os itens OK'
exit 0
