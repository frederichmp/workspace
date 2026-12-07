# Plano 1.11-b7, P2' (B7, opção a'): lançador da entrada da Web. Token por processo; autenticação por sessão no app.py.
#
# Uso, no mesmo pwsh e logo antes do comando de subida (docs/OPERACAO.md, seção 4):
#     . .\tools\preparar_entrada_web.ps1
#     streamlit run app.py --server.address 127.0.0.1 --server.port 8501
#
# - Gera 32 bytes do RandomNumberGenerator, em base64url (43 caracteres). Só API que existe no PowerShell 7 e no 5.1.
# - Grava %LOCALAPPDATA%\AgentDBA\run\web_entrada.url (atalho do Windows) com a URL de entrada, sobrescrevendo o
#   anterior, e só depois define $env:AGENTDBA_WEB_TOKEN no pwsh corrente. Sem icacls: vale a ACL herdada do perfil.
# - Imprime só o caminho do arquivo, nunca o token nem a URL.
# - O corpo roda num scriptblock: no dot-source, nenhuma variável e nenhuma preferência vazam para o pwsh do
#   operador; só a variável de ambiente fica.
# - Não toca o .env. O token nunca vai para o .env nem para o perfil.
& {
    $ErrorActionPreference = 'Stop'
    $env:AGENTDBA_WEB_TOKEN = $null
    if (-not $env:LOCALAPPDATA) { throw 'LOCALAPPDATA ausente: entrada da Web nao preparada.' }
    $buf = New-Object byte[] 32
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    try { $rng.GetBytes($buf) } finally { $rng.Dispose() }
    $token = [Convert]::ToBase64String($buf).TrimEnd('=').Replace('+', '-').Replace('/', '_')
    [Array]::Clear($buf, 0, $buf.Length)
    $dir = Join-Path $env:LOCALAPPDATA 'AgentDBA\run'
    New-Item -ItemType Directory -Force -Path $dir | Out-Null
    $arq = Join-Path $dir 'web_entrada.url'
    Set-Content -LiteralPath $arq -Value @('[InternetShortcut]', "URL=http://127.0.0.1:8501/?k=$token") -Encoding ascii
    $env:AGENTDBA_WEB_TOKEN = $token
    Write-Output "Entrada da Web: $arq"
}
