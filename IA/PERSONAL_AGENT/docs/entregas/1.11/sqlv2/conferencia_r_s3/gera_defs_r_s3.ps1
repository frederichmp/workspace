# Conferencia manual do R-S3 (plano 1.11-janela-lacunas, L2; P2-a), passo 1: gera r_s3_defs.sql a partir do
# kill_approval.log, sem digitacao. SO LEITURA do log; nao conecta a banco.
# Uso (na pasta onde o SQL*Plus vai rodar):
#   .\gera_defs_r_s3.ps1                       -> ultima RESULTADO com resultado_desconhecido = true
#   .\gera_defs_r_s3.ps1 -IdIntervencao <ref>  -> a intervencao indicada: a ultima RESULTADO dela ou, sem RESULTADO
#                                                 no log (queda ou falha de registro), a INTENCAO dela
#   .\gera_defs_r_s3.ps1 -Log <caminho>        -> outro log (padrao: $env:AGENTDBA_LOG_DIR ou C:\AgentDBA\logs)
# G9 do plano 1.11-janela-gemini (J-07): linha JSON invalida (por exemplo truncada numa queda) e ignorada com aviso e
# numero da linha; o timestamp sai como gravado (UTC) e em hora local, calculada do texto bruto (igual no 5.1 e no 7).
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
$registros = @()
$ignoradas = @()
$n = 0
foreach ($texto in @(Get-Content -LiteralPath $Log -Encoding UTF8)) {
    $n++
    if (-not $texto.Trim()) { continue }
    try { $reg = $texto | ConvertFrom-Json } catch { $ignoradas += $n; continue }
    $reg | Add-Member -NotePropertyName _linha -NotePropertyValue $n -Force
    $reg | Add-Member -NotePropertyName _texto -NotePropertyValue $texto -Force
    $registros += $reg
}
foreach ($i in $ignoradas) {
    Write-Warning "Linha $i do log ignorada: JSON invalido ou truncado. Se for a intervencao procurada, rodar com -IdIntervencao <ref>."
}
$resultados = @($registros | Where-Object { $_.fase -eq "RESULTADO" })
if ($IdIntervencao) {
    $alvo = $resultados | Where-Object { $_.id_intervencao -eq $IdIntervencao } | Select-Object -Last 1
    if ($null -eq $alvo) {
        # Sem RESULTADO: so a INTENCAO da mesma ref (nunca outra fase, como a recusa antes do HITL, que tem id de evento).
        $alvo = $registros | Where-Object { $_.fase -eq "INTENCAO" -and $_.id_intervencao -eq $IdIntervencao } | Select-Object -Last 1
    }
} else {
    $alvo = $resultados | Where-Object { $_.resultado_desconhecido -eq $true } | Select-Object -Last 1
}
if (-not $alvo) { throw "Nenhuma linha RESULTADO (ou INTENCAO, com -IdIntervencao) encontrada para o criterio pedido." }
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
$bruto = ""
if ($alvo._texto -match '"timestamp"\s*:\s*"([^"]+)"') { $bruto = $Matches[1] }
$local = "(sem timestamp)"
if ($bruto) { $local = [DateTimeOffset]::Parse($bruto, [Globalization.CultureInfo]::InvariantCulture).ToLocalTime().ToString("yyyy-MM-dd HH:mm:ss zzz") }
"r_s3_defs.sql gerado a partir de: linha $($alvo._linha), fase=$($alvo.fase), timestamp (log, UTC)=$bruto, hora local=$local, resultado_banco=$($alvo.resultado_banco), resultado_desconhecido=$($alvo.resultado_desconhecido)"
if ($alvo.fase -eq "INTENCAO") {
    Write-Warning "Sem linha RESULTADO desta intervencao no log (queda ou falha de registro): o resultado so se sabe pela auditoria (conferencia_r_s3.sql)."
}
if ($ignoradas.Count -gt 0 -and -not $IdIntervencao) {
    Write-Warning "Com linha ignorada, a desconhecida mais recente pode ser ela: conferir a hora local contra a tela ou o e-mail e, se nao bater, usar -IdIntervencao."
}
$linhas
