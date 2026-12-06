$ErrorActionPreference = 'Stop'
$log = Join-Path $(if ($env:AGENTDBA_LOG_DIR) { $env:AGENTDBA_LOG_DIR } else { 'C:\AgentDBA\logs' }) 'kill_approval.log'
$n = 0
Get-Content -LiteralPath $log -Encoding UTF8 | ForEach-Object { $n++; $bruta = $_; try { $r = $bruta | ConvertFrom-Json } catch { $r = $null; if ($bruta.Trim()) { Write-Warning -WarningAction Continue "Linha $n do log ignorada: JSON invalido ou truncado." } }; if ($r -and $r.fase -eq 'INTENCAO') { $ts = [regex]::Match($bruta, '"timestamp"\s*:\s*"([^"]+)"').Groups[1].Value; [pscustomobject]@{ hora_utc_gravada = $ts; hora_local = [DateTimeOffset]::Parse($ts, [Globalization.CultureInfo]::InvariantCulture).ToLocalTime().ToString('yyyy-MM-dd HH:mm:ss zzz'); ref = $r.id_intervencao; inst_id = $r.parametros.inst_id; sid = $r.parametros.sid; serial = $r.parametros.serial } } } | Select-Object -Last 1 | Format-List

