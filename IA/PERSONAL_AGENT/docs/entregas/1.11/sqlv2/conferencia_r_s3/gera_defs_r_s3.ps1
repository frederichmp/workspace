# Conferencia manual do R-S3 (plano 1.11-janela-lacunas, L2; P2-a), passo 1: gera r_s3_defs.sql a partir do
# kill_approval.log, sem digitacao. SO LEITURA do log; nao conecta a banco.
# Uso (na pasta onde o SQL*Plus vai rodar):
#   .\gera_defs_r_s3.ps1                       -> ultima RESULTADO com resultado_desconhecido = true
#   .\gera_defs_r_s3.ps1 -IdIntervencao <ref>  -> a intervencao indicada
#   .\gera_defs_r_s3.ps1 -Log <caminho>        -> outro log (padrao: $env:AGENTDBA_LOG_DIR ou C:\AgentDBA\logs)
param(
    [string]$Log = "",
    [string]$IdIntervencao = ""
)
$ErrorActionPreference = "Stop"
if (-not $Log) {
    $dir = if ($env:AGENTDBA_LOG_DIR) { $env:AGENTDBA_LOG_DIR } else { "C:\AgentDBA\logs" }
    $Log = Join-Path $dir "kill_approval.log"
}
if (-not (Test-Path -LiteralPath $Log)) { throw "Log nao encontrado: $Log" }
$registros = Get-Content -LiteralPath $Log -Encoding UTF8 | Where-Object { $_.Trim() } | ForEach-Object { $_ | ConvertFrom-Json }
$resultados = $registros | Where-Object { $_.fase -eq "RESULTADO" }
if ($IdIntervencao) {
    $alvo = $resultados | Where-Object { $_.id_intervencao -eq $IdIntervencao } | Select-Object -Last 1
} else {
    $alvo = $resultados | Where-Object { $_.resultado_desconhecido -eq $true } | Select-Object -Last 1
}
if (-not $alvo) { throw "Nenhuma linha RESULTADO encontrada para o criterio pedido." }
$ref = [string]$alvo.id_intervencao
$p = $alvo.parametros
if ($ref -notmatch '^[0-9a-f]{32}$') { throw "id_intervencao fora do formato (32 hexadecimais minusculos)." }
foreach ($v in @($p.inst_id, $p.sid, $p.serial)) {
    if ([string]$v -notmatch '^[0-9]+$') { throw "parametros (inst_id, sid, serial) ausentes ou nao numericos." }
}
$linhas = @(
    "DEFINE ref = $ref",
    "DEFINE inst_id = $($p.inst_id)",
    "DEFINE sid = $($p.sid)",
    "DEFINE serial = $($p.serial)"
)
[IO.File]::WriteAllText((Join-Path (Get-Location) "r_s3_defs.sql"), (($linhas -join "`n") + "`n"))
"r_s3_defs.sql gerado a partir de: fase=RESULTADO, timestamp=$($alvo.timestamp), resultado_banco=$($alvo.resultado_banco), resultado_desconhecido=$($alvo.resultado_desconhecido)"
$linhas
