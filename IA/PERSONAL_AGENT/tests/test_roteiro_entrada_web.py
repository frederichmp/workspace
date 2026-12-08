"""Plano 1.11-b7, P4 (B7; C012, P4.1 e P4.2): a entrada da Web pelo arquivo do lançador no roteiro da janela e no
`docs/OPERACAO.md` §4.

- Roteiro: o parágrafo **Entrada da Web pelo arquivo do lançador** dá a ordem (1) lançador no mesmo `pwsh`, (2)
  subida, (3) abertura pelo arquivo, (4) linha do AJ13 antes de qualquer kill e (5) parada: parar a Web, conferir a
  8501 sem listener e só então apagar o arquivo e tirar a variável do `pwsh` (R2; X3 do C006). Toda linha do roteiro
  com o comando de subida aponta para esse parágrafo.
- OPERACAO §4: a mesma ordem, a recarga (D2), o token proibido no `.env` com o efeito da E2'' e o residual R1, o
  histórico do navegador (A7) e o traceback no stdout pelo `logger.enableRich` (OBS2 do C010).

Só asserções novas; os testes antigos do roteiro e do loopback seguem como estão.
"""
import re

from tests.test_roteiros_janela import _ler_roteiro, _p9b, _paragrafo_passos, _passos

CMD = "`streamlit run app.py --server.address 127.0.0.1 --server.port 8501`"
LANCADOR = r"`. .\tools\preparar_entrada_web.ps1`"
ARQUIVO = r"`%LOCALAPPDATA%\AgentDBA\run\web_entrada.url`"
APAGA = r"`Remove-Item -LiteralPath " + '"' + r"$env:LOCALAPPDATA\AgentDBA\run\web_entrada.url" + '"`'
TIRA_VAR = "`Remove-Item Env:AGENTDBA_WEB_TOKEN`"
TITULO = "**Entrada da Web pelo arquivo do lançador**"


def _par():
    return _paragrafo_passos(TITULO)


def _operacao_4():
    from tests.test_web_loopback import OPERACAO
    texto = OPERACAO.read_bytes().decode("utf-8").replace("\r\n", "\n")
    ini = texto.index("## 4. Subida da Web")
    return texto[ini:texto.index("\n## 5.", ini)]


def _em_ordem(texto, trechos):
    posicoes = [texto.index(t) for t in trechos]
    assert posicoes == sorted(posicoes), list(zip(trechos, posicoes))


# ---- roteiro -----------------------------------------------------------------------------------------------------
def test_p4_paragrafo_da_entrada_na_ordem_lancador_subida_arquivo_aj13_parada():
    par = _par()
    _em_ordem(par, ["(1) **lançador**", LANCADOR, "(2) **subida**", CMD, "(3) **abertura** pelo arquivo", ARQUIVO,
                    "(4) **linha do AJ13 antes de qualquer kill:**", "(5) **parada**"])
    assert par.count(LANCADOR) == 1 and par.count(CMD) == 1, par
    assert "por dot-source **no mesmo `pwsh`** da subida" in par
    assert "nunca `pwsh -File`, `Start-Process` nem outra janela" in par
    assert "a Web subida noutro processo recusa toda sessão" in par
    # A subida da sessão principal redireciona a saída pelo parágrafo próprio, sem repetir o comando com o '>'.
    assert "seguido de `> j9_web_stdout.txt`: parágrafo **Saída da Web redirecionada a arquivo**" in par


def test_p4_abertura_so_pelo_arquivo_e_recarga_pede_o_arquivo():
    par = _par()
    abertura = par[par.index("(3) **abertura**"):par.index("(4) ")]
    assert ARQUIVO in abertura and "nunca digitando o endereço sem o token" in abertura
    assert "http://127.0.0.1:8501" not in abertura
    assert "uma recarga (F5) ou uma aba nova pelo endereço param a sessão, e o operador reabre pelo arquivo" in abertura


def test_p4_aj13_lido_antes_de_qualquer_kill_e_antes_da_parada():
    par = _par()
    aj13 = par[par.index("(4) "):par.index("(5) ")]
    for trecho in ["logo depois de abrir, e a cada nova subida", "`Log de aprovação de kill: <caminho>",
                   "(`docs/OPERACAO.md` §6)", "antes do pedido de kill do 9b e antes de qualquer parada",
                   "não seguir para o 9b e acionar o responsável"]:
        assert trecho in aj13, trecho


def test_p4_parada_para_a_web_confere_a_8501_e_so_entao_apaga_arquivo_e_variavel():
    par = _par()
    parada = par[par.index("(5) **parada**"):]
    _em_ordem(parada, ["parar primeiro a Web", "conferir que não há listener na 8501", "**só então** apagar o arquivo",
                       APAGA, TIRA_VAR])
    assert parada.count(APAGA) == 1 and parada.count(TIRA_VAR) == 1, parada
    assert "o `app.py` tira a variável só do próprio processo, não do `pwsh`" in parada
    for conferencia in [r"`Test-Path -LiteralPath " + '"' + r"$env:LOCALAPPDATA\AgentDBA\run\web_entrada.url" + '"`',
                        "`Test-Path Env:AGENTDBA_WEB_TOKEN`"]:
        assert parada.count(conferencia) == 1, conferencia
    assert "com `False`" in parada
    assert "a URL antiga não abre mais: a nova subida gera outro token, e a Web abre pelo arquivo novo" in parada
    for momento in ["aborto do 9b", "fim do 9b", "passo 1 da seção Rollback"]:
        assert momento in parada[:parada.index(":")], momento


def test_p4_roteiro_nunca_mostra_o_valor_do_token():
    texto = _ler_roteiro()
    assert "$env:AGENTDBA_WEB_TOKEN" not in texto
    assert not re.search(r"(Get-Content|\bgc\b|\bcat\b|\btype\b)[^`]*web_entrada\.url", texto, re.I)
    assert ("O token nunca vai para o `.env`, o perfil, o `setx`, a linha de comando nem a evidência, e nada aqui "
            "imprime a variável.") in _par()


def test_p4_toda_linha_com_o_comando_de_subida_aponta_para_a_entrada_pelo_arquivo():
    linhas = [l for l in _ler_roteiro().split("\n") if CMD in l]
    assert len(linhas) == 6, len(linhas)  # passos 3, 9 e 9b, critério 9b, passo 1 do Rollback e o parágrafo novo
    for linha in linhas:
        assert TITULO in linha, linha[:160]


def test_p4_passo_9_lancador_antes_da_subida_no_mesmo_pwsh_e_aj13_antes_do_9b():
    p9 = {c[0]: c for c in _passos()}["9"]
    o, conferir = p9[1], p9[2]
    _em_ordem(o, ["**termina**", "**no mesmo `pwsh`**", LANCADOR, CMD, ARQUIVO, "**antes de qualquer kill**"])
    assert TITULO in o
    for trecho in ['sem "Entrada da Web recusada"', "a linha do AJ13 na barra lateral traz o caminho e a origem esperados",
                   "anotados no `j9_gate_ligado.txt` **antes** do 9b"]:
        assert trecho in conferir, trecho


def test_p4_9b_retomada_pelo_lancador_e_aba_aberta_pelo_arquivo():
    o = _p9b()[1]
    pedido = o[o.index("**Pedido:**"):o.index("**limpa**")]
    _em_ordem(pedido, ["no mesmo shell do passo 9, pelo lançador e com", CMD, TITULO, "a linha do AJ13 é lida de novo",
                       "aberta pelo arquivo de entrada", "`http://127.0.0.1:8501`"])


def test_p4_rollback_e_retomada_sem_o_gate_sobem_com_o_lancador():
    texto = _ler_roteiro()
    rollback = texto[texto.index("## Rollback (implantacao.md §4)"):]
    passo1 = rollback[rollback.index("1. **Desligar o gate:**"):rollback.index("2. **Conferência da janela salva**")]
    trecho = f"(a Web com o lançador e {CMD} no mesmo `pwsh`, na ordem do parágrafo {TITULO} da seção Passos)"
    assert passo1.count(trecho) == 1
    criterios = texto[texto.index("## Critérios de rollback"):texto.index("## Rollback (implantacao.md §4)")]
    retomada = [l for l in criterios.split("\n") if "subir num shell novo sem ela" in l]
    assert len(retomada) == 1 and retomada[0].count(trecho) == 1


# ---- OPERACAO §4 --------------------------------------------------------------------------------------------------
def test_p4_operacao_ordem_lancador_comando_arquivo():
    s = _operacao_4()
    _em_ordem(s, ["  1. Lançador, por dot-source no mesmo `pwsh`: " + LANCADOR, "  2. Comando: " + CMD,
                  "  3. Abrir a Web pelo arquivo `web_entrada.url`"])
    assert "Nunca `pwsh -File`,\n     `Start-Process` nem outra janela" in s
    assert ARQUIVO in s and "Ele imprime só o caminho do arquivo." in s
    assert "Abrir `http://127.0.0.1:8501`" not in s


def test_p4_operacao_recarga_e_parada_na_ordem():
    s = _operacao_4()
    assert "Uma recarga (F5) ou uma aba nova pelo endereço\n  sem o token param a sessão: reabrir pelo arquivo." in s
    parada = s[s.index("- **Parada:**"):s.index("- **O token nunca vai para o `.env`**")]
    _em_ordem(parada, ["conferir que não há listener na 8501", "Só então apagar o arquivo", APAGA[:-1], TIRA_VAR])
    assert "A subida seguinte gera outro token, e a URL antiga não abre mais." in parada


def test_p4_operacao_token_fora_do_env_com_a_e2b_e_o_residual():
    s = _operacao_4()
    item = s[s.index("- **O token nunca vai para o `.env`**"):s.index("- **Histórico do navegador")]
    for trecho in ["o perfil nem o `setx`", "não troca o token\n  do lançador", "lê o token uma vez, antes da carga do "
                   "`.env`", "tira do ambiente o valor que a carga\n  puser", "Residual: se a carga do `.env` falhar "
                   "depois de escrever parte do ambiente", "sem autenticar nada, até reiniciar", "A CLI\n  também põe"]:
        assert trecho in item, trecho


def test_p4_operacao_historico_do_navegador_e_traceback_no_stdout():
    s = _operacao_4()
    assert "- **Histórico do navegador (risco aceito A7):** a URL com o token fica no histórico" in s
    tb = s[s.index("- **Traceback da Web:**"):]
    _em_ordem(tb, ["`logger.enableRich` está ativo", "no stdout do processo", "`j9_web_stdout.txt`",
                   "Se essa opção mudar, o traceback vai para o\n  stderr."])
