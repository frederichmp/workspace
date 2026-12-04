# R4, parte Web (passo 9 do roteiro, decisao (a) do responsavel): gate ligado e STREAMLIT_SERVER_ADDRESS=::1 so neste
# processo, sem ORACLE_SANDBOX, a partir de uma pasta que nao e a raiz do projeto. Listener em 127.0.0.1 prova que a
# opcao da linha de comando venceu a variavel; em ::1, que nao venceu.
$env:OPS_KILL_PKG_VERSAO = '2'
$env:STREAMLIT_SERVER_ADDRESS = '::1'
Remove-Item Env:ORACLE_SANDBOX -ErrorAction SilentlyContinue
Set-Location 'C:\AgentDBA\ensaio_geral_ajustes\1158_r2_janela'
streamlit run '<perfil>\<onedrive>\Workspace\IA\PERSONAL_AGENT\app.py' --server.address 127.0.0.1 --server.port 8501 > 'C:\AgentDBA\ensaio_geral_ajustes\1158_r2_janela\r4_web_stdout.txt' 2> 'C:\AgentDBA\ensaio_geral_ajustes\1158_r2_janela\r4_web_stderr.txt'
