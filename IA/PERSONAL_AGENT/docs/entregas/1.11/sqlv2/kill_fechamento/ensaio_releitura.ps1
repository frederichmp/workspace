# Prova reproduzivel do ORA-20004 (plano 1.11-ensaio-geral-ajustes, passo 7, R4).
# Monta o bloco de releitura do ref.sql a partir do PROPRIO B_chama.sql, pelos marcadores que ja existem nele,
# sem copia manual e sem mudar o B. O bloco nao chama o pacote: so gera uma ref, rele o ref.sql da pasta e compara.
# Uso: powershell -NoProfile -File ensaio_releitura.ps1 -Pasta <pasta nova da rodada> [-BChama <B_chama.sql>]
# Depois, na pasta: um ref.sql antigo (de outra rodada) da ORA-20004; sem ref.sql, sai pelo OSERROR do cabecalho.
# So grava bloco_releitura.sql na pasta indicada (recusa sobrescrever). Nao conecta, nao le script de conexao.
# Codigo de saida: 0 bloco montado; 1 marcador ausente ou repetido, pasta ausente ou bloco ja existente.
param(
    [Parameter(Mandatory = $true)][string]$Pasta,
    [string]$BChama = ''
)

# Erro de .NET (leitura ou gravacao) encerra o script em vez de seguir e relatar OK (conferencia do passo 7, F1).
$ErrorActionPreference = 'Stop'

# Padrao resolvido fora do param(): no Windows PowerShell 5.1 o $PSScriptRoot vem vazio no valor padrao.
if (-not $BChama) { $BChama = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) 'B_chama.sql' }

function Parar($motivo) {
    Write-Host ('PARAR: ' + $motivo)
    exit 1
}

if (-not (Test-Path -LiteralPath $Pasta -PathType Container)) { Parar 'pasta da rodada ausente' }
# Caminhos resolvidos pelo provedor: o .NET grava e le no mesmo lugar que o Test-Path conferiu (F2).
$Pasta = (Resolve-Path -LiteralPath $Pasta).ProviderPath
$destino = Join-Path $Pasta 'bloco_releitura.sql'
if (Test-Path -LiteralPath $destino) { Parar 'bloco_releitura.sql ja existe na pasta' }
if (-not (Test-Path -LiteralPath $BChama -PathType Leaf)) { Parar 'B_chama.sql ausente' }
$BChama = (Resolve-Path -LiteralPath $BChama).ProviderPath

$linhas = @([System.IO.File]::ReadAllLines($BChama) | ForEach-Object { $_.TrimEnd() })

function Unico($texto) {
    # Indice da unica linha igual a $texto (sem espacos nas pontas); falha se faltar ou repetir.
    $achados = @(for ($i = 0; $i -lt $linhas.Count; $i++) { if ($linhas[$i].Trim() -eq $texto) { $i } })
    if ($achados.Count -ne 1) { Parar ('marcador "' + $texto + '" aparece ' + $achados.Count + ' vez(es); esperado 1') }
    return $achados[0]
}

function UnicoContendo($texto) {
    $achados = @(for ($i = 0; $i -lt $linhas.Count; $i++) { if ($linhas[$i].Contains($texto)) { $i } })
    if ($achados.Count -ne 1) { Parar ('marcador "' + $texto + '" aparece ' + $achados.Count + ' vez(es); esperado 1') }
    return $achados[0]
}

function Proxima($texto, $depoisDe) {
    for ($i = $depoisDe + 1; $i -lt $linhas.Count; $i++) { if ($linhas[$i].Trim() -eq $texto) { return $i } }
    Parar ('"' + $texto + '" ausente depois da linha ' + ($depoisDe + 1))
}

# Cabecalho: de WHENEVER OSERROR EXIT FAILURE ate a PRIMEIRA SET VERIFY OFF depois dele.
$cab0 = Unico 'WHENEVER OSERROR EXIT FAILURE'
$cab1 = Proxima 'SET VERIFY OFF' $cab0
# Sentinela da ref.
$sent = Unico 'DEFINE ref = NAO_DEFINIDO'
# Geracao: de VARIABLE v_ref ate a barra que fecha o bloco com :v_ref := LOWER(RAWTOHEX(SYS_GUID()));
$ger0 = Unico 'VARIABLE v_ref VARCHAR2(32)'
$gerX = UnicoContendo ':v_ref := LOWER(RAWTOHEX(SYS_GUID()));'
if ($gerX -le $ger0) { Parar 'geracao da ref fora de ordem' }
$ger1 = Proxima '/' $gerX
# Releitura: de @ref.sql ate a barra que fecha o bloco com RAISE_APPLICATION_ERROR(-20004
$rel0 = Unico '@ref.sql'
$relX = UnicoContendo 'RAISE_APPLICATION_ERROR(-20004'
if ($relX -le $rel0) { Parar 'releitura fora de ordem' }
$rel1 = Proxima '/' $relX
if (-not ($cab1 -lt $sent -and $sent -lt $ger0 -and $ger1 -lt $rel0)) { Parar 'trechos fora da ordem do B' }

# Conta STARTUP_DIAG (decisao do responsavel, passo 7): sem EXECUTE no pacote, nem um ref.sql adulterado o chama.
$bloco = @('SET ECHO OFF', '@C:\app\oracle\conn_startup_diag.sql')
$bloco += $linhas[$cab0..$cab1]
$bloco += $linhas[$sent]
$bloco += 'SELECT USER AS conta FROM dual;'
$bloco += $linhas[$ger0..$ger1]
$bloco += $linhas[$rel0..$rel1]
$bloco += @('PROMPT RELEITURA_OK', 'PROMPT FIM', 'EXIT')

[System.IO.File]::WriteAllLines($destino, [string[]]$bloco)
Write-Host ('OK bloco_releitura.sql montado do B (' + $bloco.Count + ' linhas)')
exit 0
