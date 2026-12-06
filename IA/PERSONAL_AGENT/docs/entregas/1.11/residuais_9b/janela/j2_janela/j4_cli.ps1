# J4, parte CLI (passo 9 do roteiro): a CLI sobe com o gate, so neste processo, sem ORACLE_SANDBOX, e termina sozinha.
$env:OPS_KILL_PKG_VERSAO = '2'
Remove-Item Env:ORACLE_SANDBOX -ErrorAction SilentlyContinue
Set-Location 'C:\Users\<usuario>\OneDrive - <organizacao>\Workspace\IA\PERSONAL_AGENT'
python -m src.main *> 'C:\AgentDBA\residuais_9b\1052_j2_janela\j9_cli.txt'
Add-Content 'C:\AgentDBA\residuais_9b\1052_j2_janela\j9_cli.txt' ("rc=" + $LASTEXITCODE)
exit $LASTEXITCODE
