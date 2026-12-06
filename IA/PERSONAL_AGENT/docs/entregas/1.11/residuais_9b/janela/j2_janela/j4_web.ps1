# J4, parte Web (passo 9 do roteiro): gate ligado e PYTHONUNBUFFERED=1 so neste processo, sem ORACLE_SANDBOX, na raiz do projeto.
$env:OPS_KILL_PKG_VERSAO = '2'
$env:PYTHONUNBUFFERED = '1'
Remove-Item Env:ORACLE_SANDBOX -ErrorAction SilentlyContinue
Set-Location 'C:\Users\<usuario>\OneDrive - <organizacao>\Workspace\IA\PERSONAL_AGENT'
streamlit run app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true > 'C:\AgentDBA\residuais_9b\1052_j2_janela\j9_web_stdout.txt' 2> 'C:\AgentDBA\residuais_9b\1052_j2_janela\j9_web_stderr.txt'
