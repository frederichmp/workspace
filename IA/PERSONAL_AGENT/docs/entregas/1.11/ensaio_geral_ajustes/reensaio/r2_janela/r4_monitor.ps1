# Sobe o lancador indicado num pwsh filho e registra, a cada 200 ms, as conexoes TCP dos processos python da arvore dele.
# Classes: loopback, MODELO:1521 (o IP vem da memoria e nunca e impresso) e EXTERNO (IP e porta impressos).
param([Parameter(Mandatory = $true)][string]$Lancador, [Parameter(Mandatory = $true)][string]$Saida, [int]$LimiteSeg = 600)
$mem = Get-Content '<perfil>\.claude\projects\c--Users-<usuario>-OneDrive---Startup-Dados-e-Sistemas-Ltda---EPP-Workspace\memory\base-teste-modelo-vpn.md' -Raw
$ipModelo = [regex]::Match($mem, 'host (\d+\.\d+\.\d+\.\d+)').Groups[1].Value
Remove-Variable mem
$filho = Start-Process pwsh -ArgumentList @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', $Lancador) -PassThru -WindowStyle Hidden
$vistos = @{}
$linhas = @('inicio ' + (Get-Date -Format o) + ' pwsh ' + $filho.Id)
$limite = (Get-Date).AddSeconds($LimiteSeg)
function Descendentes($raiz) {
    $todos = @(Get-CimInstance Win32_Process | Select-Object ProcessId, ParentProcessId, Name)
    $ids = @($raiz); $novos = @($raiz)
    while ($novos.Count) {
        $novos = @($todos | Where-Object { $_.ParentProcessId -in $novos -and $_.ProcessId -notin $ids } | ForEach-Object { $_.ProcessId })
        $ids += $novos
    }
    return $ids
}
while (-not $filho.HasExited -and (Get-Date) -lt $limite) {
    $ids = Descendentes $filho.Id
    foreach ($c in @(Get-NetTCPConnection -ErrorAction SilentlyContinue | Where-Object { $_.OwningProcess -in $ids -and $_.RemoteAddress -notin '0.0.0.0', '::' })) {
        if ($c.RemoteAddress -in '127.0.0.1', '::1') { $classe = 'loopback:' + $c.RemotePort }
        elseif ($c.RemoteAddress -eq $ipModelo -and $c.RemotePort -eq 1521) { $classe = 'MODELO:1521' }
        else { $classe = 'EXTERNO ' + $c.RemoteAddress + ':' + $c.RemotePort }
        $chave = $classe + '|' + $c.LocalPort
        if (-not $vistos.ContainsKey($chave)) { $vistos[$chave] = 1; $linhas += ((Get-Date -Format 'HH:mm:ss.fff') + ' ' + $classe + ' ' + $c.State) }
    }
    Start-Sleep -Milliseconds 200
}
if (-not $filho.HasExited) { $linhas += 'LIMITE de tempo: processo encerrado'; Stop-Process -Id $filho.Id -Force }
$linhas += ('fim ' + (Get-Date -Format o) + ' rc=' + $filho.ExitCode)
$externos = @($linhas | Where-Object { $_ -match ' EXTERNO ' }).Count
$linhas += ('conexoes EXTERNO: ' + $externos)
$linhas | Set-Content -Encoding utf8 $Saida
$linhas | Write-Host
