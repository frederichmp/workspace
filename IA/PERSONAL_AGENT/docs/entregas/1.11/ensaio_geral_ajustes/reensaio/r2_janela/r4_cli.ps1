# R4, parte CLI (passo 9 do roteiro): a CLI sobe com o gate, so neste processo, sem ORACLE_SANDBOX, e termina sozinha.
$env:OPS_KILL_PKG_VERSAO = '2'
Remove-Item Env:ORACLE_SANDBOX -ErrorAction SilentlyContinue
Set-Location '<perfil>\<onedrive>\Workspace\IA\PERSONAL_AGENT'
python -m src.main *> 'C:\AgentDBA\ensaio_geral_ajustes\1158_r2_janela\r4_cli.txt'
Add-Content 'C:\AgentDBA\ensaio_geral_ajustes\1158_r2_janela\r4_cli.txt' ("rc=" + $LASTEXITCODE)
exit $LASTEXITCODE
