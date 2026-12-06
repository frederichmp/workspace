# J5 (9b): alvo dedicado. Abre o SQL*Plus como STARTUP_DIAG na pasta dada, roda o A_gera_defs.sql (chamado pelo caminho
# completo, a pasta fica so com o defs.sql) e mantem a sessao aberta. Depois repassa ao SQL*Plus cada linha nova de
# comandos.txt (o SELECT do ORA-03113 e o exit). A saida do SQL*Plus vai para o stdout deste processo (arquivo).
param([Parameter(Mandatory = $true)][string]$Pasta, [Parameter(Mandatory = $true)][string]$ScriptA)
$psi = [System.Diagnostics.ProcessStartInfo]::new('C:\app\oracle\client\instantclient_23_26\sqlplus.exe', '-S -L /nolog')
$psi.WorkingDirectory = $Pasta
$psi.UseShellExecute = $false
$psi.RedirectStandardInput = $true
$p = [System.Diagnostics.Process]::Start($psi)
$p.StandardInput.AutoFlush = $true
$p.StandardInput.WriteLine('SET ECHO OFF')
$p.StandardInput.WriteLine('@C:\app\oracle\conn_startup_diag.sql')
$p.StandardInput.WriteLine('@"' + $ScriptA + '"')
$cmd = Join-Path (Split-Path $Pasta) ((Split-Path $Pasta -Leaf) + '_comandos.txt')
$lidas = 0
while (-not $p.HasExited) {
    if (Test-Path -LiteralPath $cmd) {
        $linhas = @(Get-Content -LiteralPath $cmd)
        for ($i = $lidas; $i -lt $linhas.Count; $i++) { $p.StandardInput.WriteLine($linhas[$i]) }
        $lidas = $linhas.Count
    }
    Start-Sleep -Milliseconds 500
}
Write-Output ('controlador: sqlplus terminou, rc=' + $p.ExitCode + ' ' + (Get-Date -Format o))
