# J4: sonda do C3. Handshake WebSocket em /_stcore/stream da Web em 127.0.0.1:8501, variando so o cabecalho Host
# (e a Origin coerente com ele). Esperado: Host de loopback aceito (101); Host estranho recusado (sem 101).
param([Parameter(Mandatory = $true)][string]$Saida)
function Handshake([string]$hostHdr, [string]$origem) {
    $cli = [System.Net.Sockets.TcpClient]::new('127.0.0.1', 8501)
    try {
        $s = $cli.GetStream(); $s.ReadTimeout = 5000
        $chave = [Convert]::ToBase64String([byte[]](1..16 | ForEach-Object { Get-Random -Maximum 256 }))
        $req = "GET /_stcore/stream HTTP/1.1`r`nHost: $hostHdr`r`nOrigin: $origem`r`nUpgrade: websocket`r`nConnection: Upgrade`r`nSec-WebSocket-Key: $chave`r`nSec-WebSocket-Version: 13`r`nSec-WebSocket-Protocol: streamlit`r`n`r`n"
        $b = [Text.Encoding]::ASCII.GetBytes($req); $s.Write($b, 0, $b.Length)
        $buf = New-Object byte[] 4096; $n = 0
        try { $n = $s.Read($buf, 0, $buf.Length) } catch { return 'sem resposta: ' + $_.Exception.InnerException.Message }
        if ($n -le 0) { return 'conexao fechada sem resposta' }
        return ([Text.Encoding]::ASCII.GetString($buf, 0, $n) -split "`r`n")[0]
    } finally { $cli.Dispose() }
}
$linhas = @('== ' + (Get-Date -Format o) + ' sonda C3 em 127.0.0.1:8501/_stcore/stream')
foreach ($caso in @(
        @('127.0.0.1:8501', 'http://127.0.0.1:8501'),
        @('localhost:8501', 'http://localhost:8501'),
        @('evil.example:8501', 'http://evil.example:8501'),
        @('127.0.0.1.evil.example:8501', 'http://127.0.0.1.evil.example:8501'))) {
    $linhas += ('Host ' + $caso[0] + ' -> ' + (Handshake $caso[0] $caso[1]))
}
$linhas | Set-Content -Encoding utf8 $Saida
$linhas
