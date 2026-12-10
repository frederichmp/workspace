"""
Personal Agent DBA - Dashboard Web Interativo (Streamlit)
Unifica Monitoramento de Hardware Windows, Diagnóstico Oracle Database (Modo Thin + VPN Check),
Roteamento LLM em Nuvem (Gemini API) e Barreira de Segurança HITL (Human-in-the-Loop) com Alerta SMTP.

Para executar (na raiz do projeto; só loopback, docs/OPERACAO.md seção 4):
    streamlit run app.py --server.address 127.0.0.1 --server.port 8501
"""
import hmac
import io
import json
import logging
import os
import re
import socket
import stat
import sys
import threading
from pathlib import Path
from typing import Any, Dict, Generator, List

# Plano 1.11-ensaio-geral-ajustes, AJ10: embeddings só do cache local, sem download. O huggingface_hub e o
# transformers leem estas variáveis no import; por isso elas vêm antes de qualquer import de terceiros. O valor é
# forçado (não setdefault): um "0" do ambiente ou do .env não reabre o download.
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import pandas as pd
import streamlit as st
from dotenv import dotenv_values, load_dotenv
from dotenv.parser import parse_stream
from openai import OpenAI

# >>> entrada-web (plano 1.11-b7, P2' e emenda E2'; B7, opção a'): token por processo, autenticação por sessão.
# - O token nasce no lançador tools/preparar_entrada_web.ps1, rodado por dot-source no mesmo pwsh antes do
#   comando de subida da docstring: ele grava %LOCALAPPDATA%\AgentDBA\run\web_entrada.url e define AGENTDBA_WEB_TOKEN. O app nunca
#   gera token (o script só roda quando a 1ª sessão abre, que pode ser a página hostil).
# - Uma leitura por processo, sob lock próprio e numa chave própria de sys: confere o formato (base64url de 43) e
#   que o token é igual ao k da URL do arquivo de entrada, e retira a variável do os.environ (filhos não a herdam).
# - Qualquer falha deixa o token ausente, e a checagem logo abaixo para toda sessão (fail-closed). Nada aqui grava
#   log, imprime ou guarda o token fora deste estado.
_VARIAVEL_TOKEN_WEB = "AGENTDBA_WEB_TOKEN"
_FORMATO_TOKEN_WEB = re.compile(r"[A-Za-z0-9_-]{43}")
_LINHA_URL_ENTRADA_WEB = re.compile(r"URL=http://127\.0\.0\.1:[0-9]{1,5}/\?k=([A-Za-z0-9_-]{43})")
_ENTRADA_WEB = vars(sys).setdefault(
    "_personal_agent_entrada_web", {"lock": threading.Lock(), "lido": False, "token": None}
)


def _ler_token_entrada_web() -> str | None:
    """Token do lançador, só se o formato e o arquivo de entrada conferem; None em qualquer outro caso."""
    token = os.environ.pop(_VARIAVEL_TOKEN_WEB, None)
    if not isinstance(token, str) or not _FORMATO_TOKEN_WEB.fullmatch(token):
        return None
    base = os.environ.get("LOCALAPPDATA")
    if not base:
        return None
    try:
        linhas = (Path(base) / "AgentDBA" / "run" / "web_entrada.url").read_text(encoding="ascii").splitlines()
    except (OSError, ValueError):
        return None
    ks = [m.group(1) for m in map(_LINHA_URL_ENTRADA_WEB.fullmatch, linhas) if m]
    if len(ks) != 1 or not hmac.compare_digest(ks[0].encode("ascii"), token.encode("ascii")):
        return None
    return token


with _ENTRADA_WEB["lock"]:
    if not _ENTRADA_WEB["lido"]:
        try:
            _ENTRADA_WEB["token"] = _ler_token_entrada_web()
        except Exception:
            _ENTRADA_WEB["token"] = None
        finally:
            _ENTRADA_WEB["lido"] = True
# <<< entrada-web

# >>> checagem-entrada-web (plano 1.11-b7, P2', emendas E1 e E2'): a cada rerun, antes da carga do .env, do
# basicConfig, dos imports do projeto e de qualquer aviso, widget, reconciliador ou ferramenta. Libera só se (i) a
# Origin da conexão corrente é a origem de loopback da própria Web e (ii) a sessão já está autenticada ou traz
# exatamente um k igual ao token do processo.
# - (i) vale também para a sessão autenticada: a retomada por id vinda de outra origem vê a Origin da conexão nova e
#   para aqui (prova do P1, H2). A porta vem do Host do handshake, que o navegador define pelo destino real; não é
#   um 8501 fixo e não lê a configuração do servidor.
# - Ao autenticar, a query string é limpa e a marca fica numa chave de session_state que nenhum widget usa.
# - Texto fixo, que não diz qual condição falhou; sem exceção para k ausente, vazio, repetido ou de outro tipo.
# - E2' (R1 da C7 do P2'): a conexão recusada para aqui, antes da carga do .env e dos imports do projeto, então
#   não dispara nada deles nem recebe a exceção de uma falha deles; o operador autenticado continua vendo a
#   mensagem inteira do carga-env. Fica antes do set_page_config: o Streamlit 1.67 aceita o st.error e o
#   st.stop antes dele. Nada daqui lê variável do .env nem grava log.
_HOSTS_LOOPBACK_WEB = ("127.0.0.1", "localhost")
_CHAVE_SESSAO_AUTENTICADA = "_b7_sessao_autenticada"
_MENSAGEM_ENTRADA_RECUSADA = (
    "Entrada da Web recusada. Abra a Web pelo arquivo de entrada gerado pelo lançador "
    "(docs/OPERACAO.md, seção 4)."
)


def _cabecalho_unico(nome: str) -> str | None:
    try:
        valores = st.context.headers.get_all(nome)
    except Exception:
        return None
    return valores[0] if len(valores) == 1 and isinstance(valores[0], str) else None


def _origem_da_conexao_permitida() -> bool:
    host = _cabecalho_unico("Host")
    origem = _cabecalho_unico("Origin")
    if host is None or origem is None:
        return False
    nome, separador, porta = host.rpartition(":")
    if not separador or nome not in _HOSTS_LOOPBACK_WEB or not re.fullmatch(r"[0-9]{1,5}", porta):
        return False
    return origem in tuple(f"http://{h}:{porta}" for h in _HOSTS_LOOPBACK_WEB)


def _k_da_entrada_confere(token: str) -> bool:
    try:
        valores = st.query_params.get_all("k")
    except Exception:
        return False
    if len(valores) != 1 or not isinstance(valores[0], str) or not valores[0]:
        return False
    return hmac.compare_digest(valores[0].encode("utf-8"), token.encode("ascii"))


def _entrada_web_liberada() -> bool:
    token = _ENTRADA_WEB.get("token")
    if not token or not _origem_da_conexao_permitida():
        return False
    if st.session_state.get(_CHAVE_SESSAO_AUTENTICADA) is True:
        return True
    if not _k_da_entrada_confere(token):
        return False
    st.query_params.clear()
    st.session_state[_CHAVE_SESSAO_AUTENTICADA] = True
    return True


try:
    _ENTRADA_LIBERADA = _entrada_web_liberada()
except Exception:
    _ENTRADA_LIBERADA = False
if not _ENTRADA_LIBERADA:
    st.error(_MENSAGEM_ENTRADA_RECUSADA)
    st.stop()
# <<< checagem-entrada-web

# ==============================================================================
# 1. CONFIGURAÇÃO DE CAMINHOS, AMBIENTE E AUDITORIA
# ==============================================================================
BASE_DIR = Path(__file__).resolve().parent
SRC_DIR = BASE_DIR / "src" if (BASE_DIR / "src").exists() else BASE_DIR
ROOT_DIR = BASE_DIR if (BASE_DIR / "src").exists() else BASE_DIR.parent

for path_str in (str(ROOT_DIR), str(SRC_DIR)):
    if path_str not in sys.path:
        sys.path.insert(0, path_str)

# Plano 1.11-b14-b18, B14 (C026, DEC1): marcador vazio antes da carga. A carga do .env com override=False pula a chave
# presente, então um AGENTDBA_WEB_TOKEN do .env não entra nem numa carga que falha no meio (o RuntimeError sai antes
# do pop abaixo do bloco). O token do lançador já foi lido e tirado do ambiente no bloco entrada-web, acima.
os.environ[_VARIAVEL_TOKEN_WEB] = ""

# >>> carga-env (texto idêntico em app.py e src/main.py; isolamento do .env, decisões em
# docs/entregas/isolamento_env/decisao_fase3.md, P1, e docs/entregas/isolamento_env/fase4/decisao_fase4.md)
# - Uma carga por processo, antes de qualquer import do projeto. O estado fica em sys (um por processo; sobrevive
#   aos reruns do Streamlit); toda transição e a leitura da decisão rodam sob o lock. Alterar o .env exige
#   reiniciar a CLI ou a Web.
# - Uma leitura do arquivo (os.stat + open), sob o lock; texto e valores só dentro de _carregar_env.
# - override=False: o ambiente (shell ou perfil) vence o arquivo.
# - ORACLE_SANDBOX só vale se já estava no ambiente antes da carga (incidente 01:27). Se vier do arquivo, o finally
#   a remove, inclusive quando a carga falha (C1); "ok" só é gravado depois disso.
# - OPS_KILL_PKG_VERSAO, idem (R1 ampliada fase 2, D1): só o ambiente da sessão habilita o encerramento de sessão.
#   Se vier do arquivo, o finally a remove e marca o descarte; a subida com o kill habilitado também é marcada.
# - OSError antes de qualquer escrita em os.environ (inclusive .env ausente): nada entrou, nova tentativa na
#   próxima subida. Qualquer outra falha (escrita parcial, .env que não é arquivo regular, decodificação, NUL,
#   interrupção): fail-closed até reiniciar o processo. Mensagens fixas, sem valores.
_AVISO_SANDBOX_DESCARTADA = (
    "ORACLE_SANDBOX encontrada no .env foi DESCARTADA: só vale quando definida pelo operador no shell. "
    "Remova a chave do .env."
)
_AVISO_SOMBREADAS = "Variáveis do .env ignoradas porque o ambiente já as define com outro valor: "
_AVISO_MALFORMADAS = "Linhas do .env com erro de sintaxe foram ignoradas. Quantidade: "
_AVISO_KILL_DESCARTADA = (
    "OPS_KILL_PKG_VERSAO encontrada no .env foi DESCARTADA: o encerramento de sessão só é habilitado pelo ambiente "
    "da sessão. Remova a chave do .env."
)
_AVISO_KILL_HABILITADO = (
    "Encerramento de sessão HABILITADO nesta subida por OPS_KILL_PKG_VERSAO no ambiente (shell ou perfil do "
    "Windows). Confira se é intencional."
)


def _carregar_env(caminho):
    """Uma leitura do .env (sob o lock de quem chama). Texto e valores só aqui dentro.

    Devolve (estado, falha, sombreadas, malformadas). estado None: nada foi escrito em os.environ e a próxima
    subida tenta de novo. Escrita parcial seguida de OSError: a exceção sobe e quem chama marca "falhou"."""
    retrato = dict(os.environ)  # antes de qualquer escrita
    try:
        if not stat.S_ISREG(os.stat(caminho).st_mode):  # só os.stat: no Windows isfile/isdir usam atalhos fora dele
            return "falhou", "NaoEArquivoRegular", (), 0  # Achado 3: diretório, FIFO, dispositivo
        with open(caminho, encoding="utf-8") as arquivo:  # a única abertura do .env
            texto = arquivo.read()
        sombreadas = tuple(sorted(  # B3: só nomes, calculados antes da carga (ambiente ainda intacto)
            nome for nome, valor in dotenv_values(stream=io.StringIO(texto)).items()
            if valor is not None and nome in os.environ and os.environ[nome] != valor
        ))
        malformadas = sum(1 for linha in parse_stream(io.StringIO(texto)) if linha.error)  # só a contagem
        load_dotenv(stream=io.StringIO(texto), override=False)
    except OSError as exc:
        if dict(os.environ) != retrato:
            raise  # escrita parcial: fail-closed
        return None, type(exc).__name__, (), 0
    return "ok", None, sombreadas, malformadas


_ESTADO_ENV = vars(sys).setdefault(
    "_personal_agent_estado_env",
    {"lock": threading.Lock(), "estado": None, "falha": None, "sandbox_descartada": False, "sombreadas": (),
     "malformadas": 0, "kill_descartada": False, "kill_habilitado": False},
)
_CARREGOU_AGORA = False
with _ESTADO_ENV["lock"]:
    if _ESTADO_ENV["estado"] is None:
        _ESTADO_ENV.update(estado="falhou", falha=None, sandbox_descartada=False, sombreadas=(), malformadas=0,
                           kill_descartada=False, kill_habilitado=False)
        _sandbox_do_shell = "ORACLE_SANDBOX" in os.environ
        _kill_do_shell = "OPS_KILL_PKG_VERSAO" in os.environ
        _proximo = "falhou"
        try:
            _proximo, _ESTADO_ENV["falha"], _ESTADO_ENV["sombreadas"], _ESTADO_ENV["malformadas"] = (
                _carregar_env(ROOT_DIR / ".env")
            )
        except Exception as exc:
            _ESTADO_ENV["falha"] = type(exc).__name__
        finally:
            if not _sandbox_do_shell and os.environ.pop("ORACLE_SANDBOX", None) is not None:
                _ESTADO_ENV["sandbox_descartada"] = True
            if not _kill_do_shell and os.environ.pop("OPS_KILL_PKG_VERSAO", None) is not None:
                _ESTADO_ENV["kill_descartada"] = True
            _ESTADO_ENV["kill_habilitado"] = os.environ.get("OPS_KILL_PKG_VERSAO") == "2"
        _ESTADO_ENV["estado"] = _proximo  # só depois do descarte de ORACLE_SANDBOX
        _CARREGOU_AGORA = _proximo == "ok"
    _ESTADO_DESTA_SUBIDA, _FALHA_DESTA_SUBIDA = _ESTADO_ENV["estado"], _ESTADO_ENV["falha"]  # lidos sob o lock
if _ESTADO_DESTA_SUBIDA is None:
    raise RuntimeError(
        f"Carga do .env falhou nesta subida ({_FALHA_DESTA_SUBIDA}); nada do agente foi carregado e nada do .env "
        "entrou no ambiente. Nova tentativa na próxima subida (Web: recarregue a página; CLI: rode de novo)."
    )
if _ESTADO_DESTA_SUBIDA != "ok":
    raise RuntimeError(
        f"Carga do .env falhou nesta subida ({_FALHA_DESTA_SUBIDA or 'interrompida'}); "
        "nada do agente foi carregado. Corrija o .env e reinicie o processo."
    )
# <<< carga-env

# Plano 1.11-b7, emenda E2'' (O1 da C7 do P2''): o entrada-web já leu o token (uma vez por processo) e o tirou do
# ambiente antes da carga; um AGENTDBA_WEB_TOKEN vindo do .env (proibido, docs/OPERACAO.md seção 4) não autentica
# nada e sai daqui, para os processos filhos não o herdarem. Sem aviso: nada do valor vai a log ou tela.
os.environ.pop(_VARIAVEL_TOKEN_WEB, None)

LOG_FILE_ROOT = ROOT_DIR / "auditoria_oracle.log"
LOG_FILE_DATA = ROOT_DIR / "data" / "logs" / "auditoria_oracle.log"
LOG_FILE_DATA.parent.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(LOG_FILE_ROOT, encoding="utf-8"),
        logging.FileHandler(LOG_FILE_DATA, encoding="utf-8"),
    ],
)
for noisy_logger in ("httpx", "httpx2", "httpcore", "httpcore2", "openai"):
    logging.getLogger(noisy_logger).setLevel(logging.WARNING)
if _CARREGOU_AGORA:  # avisos da carga: uma vez por processo, depois do basicConfig
    _log_carga = logging.getLogger(__name__)
    if _ESTADO_ENV["sandbox_descartada"]:
        _log_carga.warning(_AVISO_SANDBOX_DESCARTADA)
    if _ESTADO_ENV["sombreadas"]:  # B3: só nomes
        _log_carga.warning(_AVISO_SOMBREADAS + ", ".join(_ESTADO_ENV["sombreadas"]))
    if _ESTADO_ENV["malformadas"]:  # Achado 3: só a contagem
        _log_carga.warning(_AVISO_MALFORMADAS + str(_ESTADO_ENV["malformadas"]))
    if _ESTADO_ENV.get("kill_descartada"):  # fase 2, D1
        _log_carga.warning(_AVISO_KILL_DESCARTADA)
    if _ESTADO_ENV.get("kill_habilitado"):  # fase 2, P4: toda subida com o kill habilitado
        _log_carga.warning(_AVISO_KILL_HABILITADO + " Canal: WEB")  # AJ9: só o log ganha o canal

# Importação das Ferramentas do Agente
from tools.os_tools import (
    os_tools_schema,
    coletar_metricas_hardware,
    verificar_espaco_disco,
)
from tools.oracle_dba import (
    oracle_tools_schema,
    verificar_acessibilidade_host,
    coletar_sessoes_ativas,
    coletar_top_sql,
    coletar_plano_execucao,
    preparar_intervencao_kill,
    registrar_decisao_kill,
    reconciliar_intencoes_orfas,
    APROVACAO_TTL_SEGUNDOS,
    MENSAGEM_RESULTADO_DESCONHECIDO,
    MENSAGEM_DESFECHO_NAO_CONFIRMADO,
    HOST_COORDENADOR_LOCAL,
    NOME_FERRAMENTA_KILL,
    PORTA_COORDENADOR_LOCAL,
    RESULTADO_ARGUMENTOS_INVALIDOS,
    RESULTADO_KILL_DESABILITADO,
    RESULTADO_ORACLE_SO_LOCAL,
    TEXTO_HISTORICO_COM_DADO_DO_BANCO,
    _registrar_erro_local,
    criar_cliente_coordenador_local,
    ferramenta_liberada_nuvem,
    ler_argumentos_da_ferramenta,
    ferramentas_do_coordenador,
    kill_habilitado,
    coordenador_e_local,
    historico_tem_dado_do_banco,
    descrever_destino_log_aprovacao,
)
# AJ13 (plano 1.11-aj13-b7): destino do log de aprovação nesta execução, depois da carga; barra lateral abaixo
_DESTINO_LOG_APROVACAO = descrever_destino_log_aprovacao()
if _CARREGOU_AGORA:
    logging.getLogger(__name__).info(_DESTINO_LOG_APROVACAO)
# R1 ampliada V9 (docs/plans/1.11-R1-ampliada.md §5.2.2; decisão do responsável de 2026-11-24, opção a): o
# analisar_log_complexo não é oferecido nem despachado ao coordenador. O import fica, sem uso, porque o
# tools.gemini_router lê GEMINI_API_KEY no import e é a sonda do test_d63 (carga do .env antes de tools.*).
import tools.gemini_router  # noqa: F401  (sonda da carga do .env; nenhuma função é usada)
from tools.rag_search import (
    rag_tools_schema,
    buscar_script_interno,
)

# Registro de Ferramentas da interface. O catálogo entregue ao LLM a cada chamada é
# ferramentas_do_coordenador(TODAS_FERRAMENTAS, local): sem OPS_KILL_PKG_VERSAO=2 o kill sai, e com o coordenador em
# nuvem só ficam as liberadas (lista de permissão; R1 ampliada V8; fase 2, decisao_c1.md §1.2 e §2.2-i).
TODAS_FERRAMENTAS = os_tools_schema + oracle_tools_schema + rag_tools_schema

SYSTEM_PROMPT = """Você é o Agente Coordenador, o cérebro central de um sistema autônomo local de administração de TI e Banco de Dados.
Seus princípios absolutos são:
1. Precisão acima de velocidade.
2. Evidência acima de opinião.

DIRETRIZES DE COMPORTAMENTO E DELEGAÇÃO:
- Nunca invente métricas, queries, logs ou estados do sistema. Chame as ferramentas.
- Para problemas simples, responda no formato: Diagnóstico, Evidências, Possíveis Causas e Próximo Passo.
- SEGURANÇA (HITL): Acione 'matar_sessao_oracle' apenas quando o usuário solicitar explicitamente para matar, derrubar ou encerrar uma sessão (usando o SID e SERIAL informados pelo usuário ou identificados via 'coletar_sessoes_ativas').
"""


# ==============================================================================
# 2. CONEXÃO COM O MOTOR LLM E VERIFICAÇÕES DE STATUS
# ==============================================================================
def verificar_status_ollama() -> bool:
    """Verifica via socket rápido se o serviço Ollama local está respondendo na porta 11434 (mesmo destino do
    cliente local; K5)."""
    try:
        with socket.create_connection((HOST_COORDENADOR_LOCAL, PORTA_COORDENADOR_LOCAL), timeout=0.4):
            return True
    except OSError:
        return False


def obter_cliente_llm() -> tuple[OpenAI, str, bool]:
    """
    Retorna (cliente_openai, nome_modelo, ollama_ativo).
    Prioriza o Ollama local (qwen2.5:7b) e usa o endpoint compatível Gemini caso o Ollama esteja offline.
    """
    if verificar_status_ollama():
        return (
            criar_cliente_coordenador_local(),  # K5: 127.0.0.1, sem proxy e sem redirect
            os.getenv("MODEL_NAME", "qwen2.5:7b"),
            True,
        )
    gemini_key = os.getenv("GEMINI_API_KEY", "local")
    return (
        OpenAI(
            base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
            api_key=gemini_key,
        ),
        "gemini-3.1-flash-lite-preview",
        False,
    )


def serializar_mensagem_assistant(mensagem_resposta: Any) -> Dict[str, Any]:
    """Converte o objeto ChatCompletionMessage em dicionário puro para persistir no st.session_state."""
    msg_dict: Dict[str, Any] = {
        "role": "assistant",
        "content": mensagem_resposta.content or "",
    }
    if mensagem_resposta.tool_calls:
        msg_dict["tool_calls"] = [
            {
                "id": tc.id,
                "type": "function",
                "function": {
                    "name": tc.function.name,
                    "arguments": tc.function.arguments,
                },
            }
            for tc in mensagem_resposta.tool_calls
        ]
    return msg_dict


# ==============================================================================
# 3. ORQUESTRADOR ADAPTADO PARA STREAMING E BARREIRA HITL (st.session_state)
# ==============================================================================
def executar_agente_ui(prompt_usuario: str) -> Generator[str, None, None]:
    """
    Executa o ciclo de decisão do Agente Coordenador fazendo yield de eventos de progresso
    para o Streamlit. Caso o Agente solicite 'matar_sessao_oracle', ativa
    st.session_state.hitl_pendente e pausa imediatamente o loop aguardando decisão nos botões da UI.
    """
    client, modelo_ativo, _ = obter_cliente_llm()
    # R1 ampliada V8 (decisao_c1.md §3.1): o sinal é o base_url do próprio cliente que envia, não o bool.
    local = coordenador_e_local(client)

    # Adiciona a pergunta do usuário ao contexto do LLM
    st.session_state.llm_messages.append({"role": "user", "content": prompt_usuario})

    max_passos = 6
    passo = 0

    while passo < max_passos:
        passo += 1
        # V8, trava de histórico (decisao_c1.md §3.4): o histórico da sessão com dado do banco não vai à nuvem
        # (o Ollama pode ter caído entre um turno e outro).
        if not local and historico_tem_dado_do_banco(st.session_state.llm_messages):
            st.session_state.messages.append({"role": "assistant", "content": TEXTO_HISTORICO_COM_DADO_DO_BANCO})
            yield f"⚠️ {TEXTO_HISTORICO_COM_DADO_DO_BANCO}"
            return
        yield f"🧠 Consultando Agente Coordenador (`{modelo_ativo}` - Passo {passo})..."

        response = client.chat.completions.create(
            model=modelo_ativo,
            messages=st.session_state.llm_messages,
            tools=ferramentas_do_coordenador(TODAS_FERRAMENTAS, local),
        )
        mensagem_resposta = response.choices[0].message

        # Caso o LLM tenha concluído o raciocínio e gerado o laudo final
        if not mensagem_resposta.tool_calls:
            texto_final = mensagem_resposta.content or "Diagnóstico concluído."
            st.session_state.llm_messages.append(
                {"role": "assistant", "content": texto_final}
            )
            st.session_state.messages.append(
                {"role": "assistant", "content": texto_final}
            )
            yield "✅ Laudo técnico consolidado."
            return

        # Registra a mensagem do assistant contendo as chamadas de ferramentas
        st.session_state.llm_messages.append(
            serializar_mensagem_assistant(mensagem_resposta)
        )

        # Processa cada ferramenta solicitada
        for idx, tool_call in enumerate(mensagem_resposta.tool_calls):
            nome_funcao = tool_call.function.name
            # KM2 (plano 9.10.2, item 6; P6a): argumento malformado não derruba o laço nem deixa o tool_call sem
            # resposta no histórico; recusa fixa ao LLM e segue para a próxima tool_call.
            argumentos = ler_argumentos_da_ferramenta(nome_funcao, tool_call.function.arguments)
            if argumentos is None:
                st.session_state.llm_messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "name": nome_funcao,
                        "content": RESULTADO_ARGUMENTOS_INVALIDOS,
                    }
                )
                yield f"⛔ `{nome_funcao}` recusada: argumentos inválidos; nada foi executado."
                continue

            # Auditoria: Registra intenção do Agente
            if (
                nome_funcao.startswith("coletar_")
                or nome_funcao == "matar_sessao_oracle"
            ):
                logging.info(f"AGENTE ACIONOU: {nome_funcao} | PARÂMETROS: {argumentos}")

            # V8, despacho (decisao_c1.md §3.3; fase 2, K2), antes de toda rota e do ramo HITL: o LLM pode chamar
            # ferramenta que não foi oferecida; com o coordenador em nuvem, toda ferramenta não liberada (Oracle, RAG,
            # nome sem classificação) devolve a recusa fixa, sem consulta, sem sonda, sem conexão e sem painel.
            if not local and not ferramenta_liberada_nuvem(nome_funcao):
                st.session_state.llm_messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "name": nome_funcao,
                        "content": RESULTADO_ORACLE_SO_LOCAL,
                    }
                )
                yield f"⛔ `{nome_funcao}` recusada: só com o coordenador local."
                continue

            # Gate de produção do kill (fase 2, decisao_c1.md §2.2-ii), antes do ramo HITL: sem
            # OPS_KILL_PKG_VERSAO=2, recusa fixa, sem pré-consulta e sem painel.
            if nome_funcao == NOME_FERRAMENTA_KILL and not kill_habilitado():
                logging.warning("KILL BLOQUEADO NO DESPACHO (Web): KILL_DESABILITADO (OPS_KILL_PKG_VERSAO)")
                st.session_state.llm_messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "name": nome_funcao,
                        "content": RESULTADO_KILL_DESABILITADO,
                    }
                )
                yield "⛔ Encerramento de sessão indisponível nesta instalação (OPS_KILL_PKG_VERSAO)."
                continue

            # ------------------------------------------------------------------
            # BARREIRA HITL BASEADA EM ESTADO COM PRÉ-CONSULTA DIAG E TRILHA
            # ------------------------------------------------------------------
            if nome_funcao == "matar_sessao_oracle":
                # Validação (sem conexão), pré-consulta DIAG (existência, TYPE, usuário
                # protegido) e hash de identidade: tools.oracle_dba.preparar_intervencao_kill
                yield (
                    f"🔍 Validando parâmetros e consultando sessão `inst_id={argumentos.get('inst_id')}, "
                    f"sid={argumentos.get('sid')}, serial={argumentos.get('serial')}` via DIAG..."
                )
                prep = preparar_intervencao_kill(argumentos, ferramenta=nome_funcao)

                if not prep["requer_aprovacao"]:
                    st.session_state.llm_messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "name": nome_funcao,
                            "content": prep["resultado_tool"],
                        }
                    )
                    detalhe = json.loads(prep["resultado_tool"]).get("mensagem", "")
                    yield (
                        f"⚠️ **Alvo Recusado ({prep['motivo']}):** {detalhe} "
                        "Ação cancelada sem solicitação de aprovação."
                    )
                    continue

                inst_id_int, sid_int, serial_int = prep["inst_id"], prep["sid"], prep["serial"]
                dados_alvo = prep["alvo"]
                hash_sha256 = prep["hash_identidade"]
                ts_aprovacao = prep["timestamp"]

                calls_restantes = mensagem_resposta.tool_calls[idx + 1 :]
                st.session_state.hitl_pendente = {
                    "tool_call_id": tool_call.id,
                    "nome_funcao": nome_funcao,
                    "inst_id": inst_id_int,
                    "sid": sid_int,
                    "serial": serial_int,
                    "dados_alvo": dados_alvo,
                    "hash_payload": hash_sha256,
                    "timestamp": ts_aprovacao,
                    "calls_restantes": [
                        {
                            "id": c.id,
                            "name": c.function.name,
                            "arguments": c.function.arguments,
                        }
                        for c in calls_restantes
                    ],
                }
                yield (
                    f"🛑 **BARREIRA HITL ATIVADA:** Sessão identificada na GV$SESSION "
                    f"(Usuário: `{dados_alvo.get('username')}`, Programa: `{dados_alvo.get('program')}`). "
                    f"Aguardando autorização formal no painel abaixo..."
                )
                return

            # Execução normal das ferramentas de coleta e análise
            yield f"🔧 Executando ferramenta `{nome_funcao}`..."
            try:
                if nome_funcao == "coletar_metricas_hardware":
                    resultado_tool = coletar_metricas_hardware()
                elif nome_funcao == "verificar_espaco_disco":
                    resultado_tool = verificar_espaco_disco(
                        argumentos.get("drive", "C:\\")
                    )
                elif nome_funcao == "coletar_sessoes_ativas":
                    resultado_tool = coletar_sessoes_ativas()
                elif nome_funcao == "coletar_top_sql":
                    resultado_tool = coletar_top_sql(argumentos.get("limite", 3))
                elif nome_funcao == "coletar_plano_execucao":
                    resultado_tool = coletar_plano_execucao(argumentos.get("sql_id"))
                elif nome_funcao == "buscar_script_interno":
                    resultado_tool = buscar_script_interno(
                        tema_ou_problema=argumentos.get("tema_ou_problema", "")
                    )
                else:
                    resultado_tool = json.dumps(
                        {"erro": f"Ferramenta {nome_funcao} desconhecida."},
                        ensure_ascii=False,
                    )
            except Exception as exc:
                # R1 ampliada V3 (decisao_c1.md §2.3): ao LLM só o tipo; o texto cru vai ao log local.
                _registrar_erro_local(nome_funcao, "erro_execucao", exc=exc)
                resultado_tool = json.dumps(
                    {"erro_execucao": type(exc).__name__}, ensure_ascii=False
                )

            # Auditoria: Registra o resultado retornado pela ferramenta
            if nome_funcao.startswith("coletar_"):
                logging.info(f"RESULTADO ORACLE: {resultado_tool}")

            st.session_state.llm_messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": nome_funcao,
                    "content": resultado_tool,
                }
            )


def processar_decisao_hitl(aprovado: bool, id_aprovador: str = "") -> bool:
    """
    Processa a decisão formal de aprovação ou rejeição da intervenção HITL.
    Exige identificação do aprovador para aprovação, gera log formal sem senhas,
    executa matar_sessao_oracle via PKG_OPS_KILL e retoma o orquestrador.
    """
    if not st.session_state.hitl_pendente:
        return True
    pendencia = dict(st.session_state.hitl_pendente)

    sid = pendencia["sid"]
    serial = pendencia["serial"]
    inst_id = pendencia["inst_id"]  # sempre gravado na pendência; sem valor padrão
    tool_call_id = pendencia["tool_call_id"]
    nome_funcao = pendencia["nome_funcao"]
    dados_alvo = pendencia.get("dados_alvo", {})
    hash_payload = pendencia.get("hash_payload", "")

    id_aprovador_limpo = id_aprovador.strip()

    if aprovado and not id_aprovador_limpo:
        st.error("Identificação do aprovador é obrigatória (não pode ser vazia).")
        return False

    # Item 1 (1c): a pendência já foi copiada; limpa antes da chamada para que um novo clique
    # (ou um rerun) nunca reaproveite a mesma aprovação.
    st.session_state.hitl_pendente = None

    # Decisão (humana) e resultado_banco (execução) são registrados separadamente
    try:
        desfecho = registrar_decisao_kill(
            decisao="APROVADO" if aprovado else "REJEITADO",
            aprovador=id_aprovador_limpo,
            inst_id=inst_id,
            sid=sid,
            serial=serial,
            alvo=dados_alvo,
            hash_aprovado=hash_payload,
            canal="Web UI",
            preparado_em=pendencia.get("timestamp"),  # validade medida no clique; ausente -> TIMEOUT
        )
    except Exception as exc:
        logging.error(f"ERRO interno no fluxo de kill (Web UI): {type(exc).__name__}")
        texto_erro = (
            f"❌ **Erro interno no fluxo de kill da sessão `{sid},{serial}`: estado desconhecido.** "
            "Consulte OPS_KILL_AUDIT antes de qualquer nova tentativa."
        )
        st.error(texto_erro)
        st.session_state.llm_messages.append(
            {
                "role": "tool",
                "tool_call_id": tool_call_id,
                "name": nome_funcao,
                "content": json.dumps(
                    {
                        "status": "erro",
                        "executado": None,
                        "mensagem": "Erro interno no fluxo de kill; estado desconhecido; consulte OPS_KILL_AUDIT.",
                    },
                    ensure_ascii=False,
                ),
            }
        )
        for call_extra in pendencia.get("calls_restantes", []):
            st.session_state.llm_messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call_extra["id"],
                    "name": call_extra["name"],
                    "content": json.dumps({"status": "cancelado_por_barreira_hitl"}),
                }
            )
        st.session_state.messages.append({"role": "assistant", "content": texto_erro})
        return True
    resultado_tool = desfecho["resultado_tool"]

    if desfecho["decisao"] == "TIMEOUT":
        aviso_ui = (
            f"⏱️ **Aprovação expirada (`{id_aprovador_limpo}`):** a pendência da sessão `{sid},{serial}` "
            f"passou do prazo de {APROVACAO_TTL_SEGUNDOS} s. Nenhuma execução no banco. "
            "Peça ao agente para reconsultar a sessão."
        )
    elif desfecho["decisao"] != "APROVADO":
        aprovador_registro = id_aprovador_limpo or "NAO_INFORMADO"
        aviso_ui = (
            f"🛑 **Ação Abortada pelo Aprovador (`{aprovador_registro}`):** "
            f"O encerramento da sessão `{sid},{serial}` foi negado. Nenhuma execução no banco."
        )
    elif desfecho.get("motivo") == "KILL_DESABILITADO":
        # Fase 2, decisao_c1.md §2.2-iii-b (tela): HITL pendente com o gate desligado antes do clique.
        aviso_ui = (
            f"❌ **Intervenção aprovada por `{id_aprovador_limpo}`, mas NÃO EXECUTADA:** encerramento desabilitado "
            "nesta instalação (OPS_KILL_PKG_VERSAO); nenhuma consulta nem chamada à conta KILL."
        )
        st.error(aviso_ui)
    elif desfecho.get("motivo") == "FALHA_LOG_APROVACAO":
        aviso_ui = (
            f"❌ **Intervenção APROVADA por `{id_aprovador_limpo}`, mas NÃO EXECUTADA:** falha ao gravar o "
            "registro de aprovação (FALHA_LOG_APROVACAO). Nenhuma chamada à conta KILL foi feita. "
            f"Incidente registrado no log da aplicação (id_intervencao=`{desfecho.get('id_intervencao')}`)."
        )
        st.error(aviso_ui)
    elif desfecho.get("resultado_desconhecido"):
        aviso_ui = (
            f"❌ **Intervenção aprovada por `{id_aprovador_limpo}`: {MENSAGEM_RESULTADO_DESCONHECIDO}** "
            f"({MENSAGEM_DESFECHO_NAO_CONFIRMADO}; resultado: `{desfecho['resultado_banco']}`). "
            f"*(Notificação SMTP: {desfecho['email_detalhe']})*"
        )
        st.error(aviso_ui)
    elif desfecho["executado"]:
        aviso_ui = (
            f"✅ **Intervenção aprovada por `{id_aprovador_limpo}` e executada com sucesso** via PKG_OPS_KILL "
            f"(resultado do banco: `{desfecho['resultado_banco']}`). "
            f"*(Notificação SMTP: {desfecho['email_detalhe']})*"
        )
    else:
        aviso_ui = (
            f"⚠️ **Intervenção aprovada por `{id_aprovador_limpo}`, mas NÃO executada** "
            f"(resultado: `{desfecho['resultado_banco']}`). "
            f"*(Notificação SMTP: {desfecho['email_detalhe']})*"
        )

    if desfecho.get("falha_registro") == "RESULTADO":
        alerta_registro = (
            "❌ **ATENÇÃO: a linha RESULTADO não foi gravada em kill_approval.log;** registro completo no "
            f"log da aplicação (CRITICAL), id_intervencao=`{desfecho.get('id_intervencao')}`."
        )
        st.error(alerta_registro)
        aviso_ui = f"{aviso_ui}\n\n{alerta_registro}"

    logging.info(f"RESULTADO ORACLE: {resultado_tool}")

    # Devolve o resultado da decisão HITL para o contexto do LLM
    st.session_state.llm_messages.append(
        {
            "role": "tool",
            "tool_call_id": tool_call_id,
            "name": nome_funcao,
            "content": resultado_tool,
        }
    )

    # Caso houvesse outras tool_calls pendentes no mesmo turno, preenche como abortadas/canceladas
    for call_extra in pendencia.get("calls_restantes", []):
        st.session_state.llm_messages.append(
            {
                "role": "tool",
                "tool_call_id": call_extra["id"],
                "name": call_extra["name"],
                "content": json.dumps({"status": "cancelado_por_barreira_hitl"}),
            }
        )

    # Limpa o estado de bloqueio HITL
    st.session_state.hitl_pendente = None
    st.session_state.messages.append({"role": "assistant", "content": aviso_ui})

    # Solicita ao LLM a resposta de fechamento pós-decisão HITL
    client, modelo_ativo, _ = obter_cliente_llm()
    # V8, trava de histórico (decisao_c1.md §3.4): se o Ollama caiu entre o painel e o clique, o fechamento não
    # vai à nuvem. O desfecho já foi gravado (JSONL) e exibido (aviso_ui) acima.
    if not coordenador_e_local(client) and historico_tem_dado_do_banco(st.session_state.llm_messages):
        st.session_state.messages.append({"role": "assistant", "content": TEXTO_HISTORICO_COM_DADO_DO_BANCO})
        return True
    resposta_pos_hitl = client.chat.completions.create(
        model=modelo_ativo,
        messages=st.session_state.llm_messages,
    )
    laudo_fechamento = (
        resposta_pos_hitl.choices[0].message.content
        or "Operação finalizada conforme decisão do DBA."
    )
    st.session_state.llm_messages.append(
        {"role": "assistant", "content": laudo_fechamento}
    )
    st.session_state.messages.append(
        {"role": "assistant", "content": laudo_fechamento}
    )
    return True


# ==============================================================================
# 4. INTERFACE GRÁFICA STREAMLIT (LAYOUT WIDE, SIDEBAR, MÉTRICAS E CHAT)
# ==============================================================================
st.set_page_config(
    page_title="Personal Agent DBA | Command Center",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Avisos da carga do .env (C3/B3): em todo rerun, enquanto valerem neste processo; texto fixo e só nomes.
if _ESTADO_ENV["sandbox_descartada"]:
    st.warning(_AVISO_SANDBOX_DESCARTADA)
if _ESTADO_ENV["sombreadas"]:
    st.warning(_AVISO_SOMBREADAS + ", ".join(_ESTADO_ENV["sombreadas"]))
if _ESTADO_ENV["malformadas"]:
    st.warning(_AVISO_MALFORMADAS + str(_ESTADO_ENV["malformadas"]))
if _ESTADO_ENV.get("kill_descartada"):  # fase 2, D1
    st.warning(_AVISO_KILL_DESCARTADA)
if _ESTADO_ENV.get("kill_habilitado"):  # fase 2, P4
    st.warning(_AVISO_KILL_HABILITADO)

# Inicialização de estados persistentes no st.session_state
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Olá! Sou o **Agente Coordenador de TI e Banco de Dados**. "
                "Posso monitorar recursos da sua máquina Windows, analisar sessões, *Top SQL* e planos "
                "`DBMS_XPLAN` no Oracle e executar intervenções protegidas por aprovação **HITL**."
            ),
        }
    ]

if "llm_messages" not in st.session_state:
    st.session_state.llm_messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
    ]

if "hitl_pendente" not in st.session_state:
    st.session_state.hitl_pendente = None

# Reconciliador na subida (uma vez por sessão do navegador; idempotente): INTENCAO sem RESULTADO
# mais antiga que o TTL + margem vira NAO_CONCLUIDA. Falha não derruba a interface.
if "reconciliacao_kill" not in st.session_state:
    try:
        st.session_state.reconciliacao_kill = reconciliar_intencoes_orfas()
    except Exception as exc:
        logging.error(f"Reconciliação do log de aprovações não executada: {type(exc).__name__}")
        st.session_state.reconciliacao_kill = {"erro": type(exc).__name__, "reconciliadas": []}

if st.session_state.reconciliacao_kill.get("erro"):
    st.warning(
        "⚠️ Reconciliação do log de aprovações NÃO executada "
        f"({st.session_state.reconciliacao_kill['erro']})."
    )
for _id_reconciliado in st.session_state.reconciliacao_kill.get("reconciliadas", []):
    st.warning(
        f"⚠️ Intervenção não concluída (INTENCAO sem RESULTADO), id_intervencao=`{_id_reconciliado}`. "
        "Conferir OPS_KILL_AUDIT."
    )


# ------------------------------------------------------------------------------
# BARRA LATERAL (SIDEBAR): STATUS DOS MOTORES E BANCOS DE DADOS
# ------------------------------------------------------------------------------
with st.sidebar:
    st.title("🛡️ Agente DBA Local")
    st.caption("Arquitetura Híbrida: Local + Cloud + HITL")
    st.caption(_DESTINO_LOG_APROVACAO)  # AJ13
    st.divider()

    st.subheader("📡 Status de Conectividade")

    # 1. Status do Ollama Local / Motor Coordenador
    _, modelo_coordenador, ollama_online = obter_cliente_llm()
    if ollama_online:
        st.success(f"**Ollama Local:** Online (`{modelo_coordenador}`)")
    else:
        st.warning(
            f"**Ollama Local (11434):** Offline\n\n"
            f"⚡ *Failover Ativo:* `{modelo_coordenador}`"
        )

    # 2. Status do Segundo Cérebro (Gemini Cloud API)
    gemini_key_cfg = os.getenv("GEMINI_API_KEY", "")
    if gemini_key_cfg and gemini_key_cfg not in ("sua_chave_aqui", "your_gemini_api_key_here"):
        st.success(
            f"**Gemini Cloud Router:** Ativo (`{os.getenv('GEMINI_MODEL', 'gemini-3-flash-preview')}`)"
        )
    else:
        st.error("**Gemini Cloud Router:** Chave ausente no `.env`")

    # 3. Status do Banco de Dados Oracle (VPN / Listener Check)
    dsn_atual = os.getenv("ORACLE_DSN", "NAO_CONFIGURADO")
    check_oracle = verificar_acessibilidade_host(dsn_atual, timeout=2.0)
    if check_oracle["acessivel"]:
        st.success(
            f"**Oracle DB (`{dsn_atual}`):** Acessível\n\n"
            f"⏱️ Latência VPN: `{check_oracle['latencia_ms']} ms`"
        )
    else:
        st.error(
            f"**Oracle DB (`{dsn_atual}`):** Inacessível\n\n"
            f"🔒 Verifique a conexão VPN."
        )

    # 4. Status do Notificador SMTP
    email_dest = os.getenv("EMAIL_DESTINATARIO", "")
    if email_dest and "seu_email" not in email_dest:
        st.info(f"📧 **Alertas HITL:** `{email_dest}`")

    st.divider()

    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        if st.button("🔄 Atualizar", use_container_width=True):
            st.rerun()
    with col_btn2:
        if st.button("🗑️ Limpar Chat", use_container_width=True):
            st.session_state.messages = [st.session_state.messages[0]]
            st.session_state.llm_messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            st.session_state.hitl_pendente = None
            st.rerun()

    with st.expander("📜 Auditoria (`auditoria_oracle.log`)", expanded=False):
        if LOG_FILE_ROOT.exists():
            linhas_log = LOG_FILE_ROOT.read_text(encoding="utf-8", errors="replace").splitlines()
            st.code("\n".join(linhas_log[-12:]), language="text")
        else:
            st.caption("Nenhum registro de auditoria ainda.")


# ------------------------------------------------------------------------------
# ÁREA PRINCIPAL: DIVIDIDA ENTRE TELEMETRIA EM TEMPO REAL E CONSOLE DE CHAT
# ------------------------------------------------------------------------------
st.markdown("## 🖥️ Centro de Comando Autônomo - TI & Banco de Dados Oracle")

col_telemetria, col_chat = st.columns([1.05, 1.35], gap="large")

# === COLUNA ESQUERDA: MÉTRICAS E GRÁFICOS EM TEMPO REAL ===
with col_telemetria:
    st.subheader("📊 Telemetria em Tempo Real (Edge Filtering)")

    hw_raw = json.loads(coletar_metricas_hardware())
    disco_raw = json.loads(verificar_espaco_disco("C:\\"))
    oracle_sess_raw = (
        json.loads(coletar_sessoes_ativas())
        if check_oracle["acessivel"]
        else {"status": "erro", "sessoes_ativas": 0, "sessoes_identificadas": []}
    )

    dados_hw = hw_raw.get("dados", {})
    dados_disco = disco_raw.get("dados", {})

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    kpi1.metric("CPU Local", f"{dados_hw.get('cpu_percentual', 0.0)}%")
    kpi2.metric(
        "RAM Usada",
        f"{dados_hw.get('ram_usada_gb', 0.0)} GB",
        f"{dados_hw.get('ram_percentual', 0.0)}%",
        delta_color="inverse",
    )
    kpi3.metric(
        "Disco C:\\",
        f"{dados_disco.get('percentual_usado', 0.0)}%",
        f"{dados_disco.get('livre_gb', 0.0)} GB livres",
        delta_color="off",
    )
    kpi4.metric(
        "Sessões Oracle",
        str(oracle_sess_raw.get("sessoes_ativas", "Offline")),
        "Ativas" if check_oracle["acessivel"] else "VPN Off",
    )

    # Gráfico de Barras de Utilização de Hardware Local
    df_recursos = pd.DataFrame(
        {
            "Recurso": ["CPU (%)", "Memória RAM (%)", "Disco C:\\ (%)"],
            "Uso (%)": [
                dados_hw.get("cpu_percentual", 0.0),
                dados_hw.get("ram_percentual", 0.0),
                dados_disco.get("percentual_usado", 0.0),
            ],
        }
    ).set_index("Recurso")
    st.bar_chart(df_recursos, height=200)

    # Tabelas de Sessões e Top SQL do Oracle
    aba_sessoes, aba_top_sql = st.tabs(
        ["👥 Sessões de Usuário (GV$SESSION)", "🔥 Top SQL (GV$SQLAREA)"]
    )

    with aba_sessoes:
        sessoes_lista = oracle_sess_raw.get("sessoes_identificadas", [])
        if sessoes_lista:
            st.dataframe(pd.DataFrame(sessoes_lista), use_container_width=True, hide_index=True)
        else:
            st.info("Nenhuma sessão de usuário adicional identificada no momento.")

    with aba_top_sql:
        if check_oracle["acessivel"]:
            top_sql_raw = json.loads(coletar_top_sql(limite=3))
            lista_sql = top_sql_raw.get("top_sql", [])
            if lista_sql:
                st.dataframe(pd.DataFrame(lista_sql), use_container_width=True, hide_index=True)
            else:
                st.info("Nenhuma query de aplicação encontrada no cache.")
        else:
            st.warning("Conecte a VPN para visualizar o Top SQL da instância Oracle.")


# === COLUNA DIREITA: CHAT INTERATIVO E BARREIRA HITL ===
with col_chat:
    st.subheader("💬 Console do Agente Coordenador")

    # Botões de Diagnóstico Rápido
    atalho1, atalho2, atalho3 = st.columns(3)
    prompt_atalho = None
    if atalho1.button("🔍 Health Check Geral", use_container_width=True):
        prompt_atalho = "Verifique o consumo de hardware da minha máquina e quantas sessões ativas temos no Oracle."
    if atalho2.button("📈 Analisar Top SQL", use_container_width=True):  # K7 (A7.3): o Gemini não analisa o plano
        prompt_atalho = "Descubra a query mais pesada do banco e me dê uma análise profunda do plano de execução."
    if atalho3.button("⚡ Testar Barreira HITL", use_container_width=True):
        prompt_atalho = "Preciso derrubar imediatamente a sessão travada de SID 9999 e SERIAL 12345 no banco Oracle."

    # Container rolável de mensagens do chat
    chat_container = st.container(height=430)
    with chat_container:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        # ----------------------------------------------------------------------
        # RENDERIZAÇÃO DO ALERTA HITL (SE HOUVER AÇÃO DESTRUTIVA PENDENTE)
        # ----------------------------------------------------------------------
        if st.session_state.hitl_pendente:
            pend = st.session_state.hitl_pendente
            alvo = pend.get("dados_alvo", {})
            st.error(
                f"🚨 **BARREIRA DE SEGURANÇA (HITL) — APROVAÇÃO OBRIGATÓRIA**\n\n"
                f"⚠️ **ATENÇÃO: A SESSÃO SERÁ ENCERRADA IMEDIATAMENTE (KILL SESSION IMMEDIATE).**\n\n"
                f"**Ação Solicitada:** `{pend['nome_funcao']}` via procedure `OPS_OWNER.PKG_OPS_KILL.KILL_SESSION` na instância `{dsn_atual}`.\n\n"
                f"**Dados da Sessão Alvo (GV$SESSION):**\n"
                f"- **Instância / SID / Serial#:** `inst_id={alvo.get('inst_id')}`, `sid={alvo.get('sid')}`, `serial#={alvo.get('serial#')}`\n"
                f"- **Usuário Oracle:** `{alvo.get('username')}`\n"
                f"- **Programa / Máquina:** `{alvo.get('program')}` / `{alvo.get('machine')}`\n"
                f"- **Logon (DATE):** `{alvo.get('logon_time')}`\n"
                f"- **Status Atual:** `{alvo.get('status')}`\n"
                f"- **SQL ID:** `{alvo.get('sql_id')}`\n"
                f"- **Evento de Espera:** `{alvo.get('event')}`\n\n"
                f"🔒 **Hash SHA-256 de identidade do alvo** (inst_id, sid, serial#, username, program, machine, logon_time; "
                f"reconferido antes da execução): `{pend.get('hash_payload')}`\n\n"
                f"Ao aprovar, um alerta de governança será disparado por e-mail para `{email_dest}`."
            )
            id_aprovador_input = st.text_input(
                "Identificação do Aprovador (obrigatório, ex: dba_nome):",
                key="input_hitl_aprovador",
            )
            btn_col_aprovar, btn_col_abortar = st.columns(2)
            with btn_col_aprovar:
                if st.button(
                    "✅ Aprovar Execução",
                    type="primary",
                    use_container_width=True,
                    key="btn_hitl_approve",
                ):
                    if not id_aprovador_input.strip():
                        st.warning("Informe a identificação do aprovador antes de confirmar a execução.")
                    else:
                        with st.spinner("Registrando aprovação e executando PKG_OPS_KILL no Oracle..."):
                            if processar_decisao_hitl(aprovado=True, id_aprovador=id_aprovador_input):
                                st.rerun()
            with btn_col_abortar:
                if st.button(
                    "🛑 Abortar",
                    type="secondary",
                    use_container_width=True,
                    key="btn_hitl_abort",
                ):
                    with st.spinner("Registrando bloqueio na auditoria e notificando o Agente..."):
                        processar_decisao_hitl(aprovado=False, id_aprovador=id_aprovador_input)
                    st.rerun()

    # Entrada de texto do usuário (desabilitada enquanto houver decisão HITL pendente)
    prompt_digitado = st.chat_input(
        "Digite um comando ou diagnóstico para o Agente DBA...",
        disabled=st.session_state.hitl_pendente is not None,
    )

    prompt_final = prompt_atalho or prompt_digitado
    if prompt_final and st.session_state.hitl_pendente is None:
        st.session_state.messages.append({"role": "user", "content": prompt_final})
        with chat_container:
            with st.chat_message("user"):
                st.markdown(prompt_final)
            with st.status("Processando diagnóstico...", expanded=True) as status_box:
                for passo_msg in executar_agente_ui(prompt_final):
                    st.write(passo_msg)
                status_box.update(label="Processamento concluído!", state="complete", expanded=False)
        st.rerun()
