"""
Módulo de Busca Semântica RAG Local (Retrieval-Augmented Generation) para o Agente Coordenador.
Consulta o banco vetorial local (./chroma_db) com embeddings HuggingFace (all-MiniLM-L6-v2)
para recuperar scripts SQL homologados e manuais do DBA.
"""
import json
import logging
import warnings
from pathlib import Path
from typing import Any, Dict, List

warnings.filterwarnings("ignore")

from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

SRC_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = SRC_DIR.parent
CHROMA_DB_DIR = PROJECT_ROOT / "chroma_db"

# AJ10: o modelo de embeddings é fixado por revisão e lido só do cache local (huggingface_hub, sem rede). A preparação
# do cache é um passo explícito, fora da execução (docs/OPERACAO.md §5). Sem o snapshot: exceção fixa, sem download.
EMBEDDING_MODEL_REPO = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_MODEL_REVISAO = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
TEXTO_CACHE_EMBEDDINGS_AUSENTE = "cache do modelo de embeddings ausente; rode a preparação offline"


class CacheEmbeddingsAusente(RuntimeError):
    """O snapshot da revisão fixa não está no cache local. A mensagem é fixa (sem caminho)."""


def _caminho_modelo_local() -> str:
    """Caminho do snapshot local da revisão fixa, montado na execução (HF_HOME ou o padrão do pacote)."""
    from huggingface_hub import snapshot_download

    try:
        return snapshot_download(
            repo_id=EMBEDDING_MODEL_REPO, revision=EMBEDDING_MODEL_REVISAO, local_files_only=True
        )
    except Exception:
        raise CacheEmbeddingsAusente(TEXTO_CACHE_EMBEDDINGS_AUSENTE) from None

# R1 ampliada fase 2, K3 (fase2/decisao_c1.md §8.3): o retorno não leva o caminho da base (perfil do Windows) nem o
# texto da exceção; o detalhe vai ao log local. O RAG é SO_LOCAL desde o K2.
logger = logging.getLogger(__name__)
TEXTO_BASE_VETORIAL_AUSENTE = "Base vetorial não encontrada. Execute 'python src/tools/rag_indexer.py' primeiro."

# Cache em memória para evitar recarregar o modelo de embeddings a cada chamada do Agente
_EMBEDDINGS_INSTANCE = None
_VECTORSTORE_INSTANCE = None


def _obter_vectorstore() -> Chroma:
    """Inicializa e mantém em cache a conexão com o ChromaDB local e o modelo de embeddings."""
    global _EMBEDDINGS_INSTANCE, _VECTORSTORE_INSTANCE
    if _EMBEDDINGS_INSTANCE is None:
        _EMBEDDINGS_INSTANCE = HuggingFaceEmbeddings(model_name=_caminho_modelo_local())
    if _VECTORSTORE_INSTANCE is None:
        # Isolamento do .env (fase 4, Achado 4): sem client_settings o Chroma cria Settings() que lê cwd/.env
        # fora da carga-env. O argumento do pydantic-settings é `_env_file` (com sublinhado); a forma sem sublinhado
        # seria ignorada em silêncio (model_config com extra="ignore"). Residual: o import do chromadb (na 1ª chamada)
        # ainda cria Settings() em argumentos-padrão do próprio pacote; por isso o import fica aqui, e não no topo
        # (no topo, essas leituras iriam para a subida das entradas e para a coleta dos testes).
        import chromadb.config

        _VECTORSTORE_INSTANCE = Chroma(
            persist_directory=str(CHROMA_DB_DIR),
            embedding_function=_EMBEDDINGS_INSTANCE,
            client_settings=chromadb.config.Settings(is_persistent=True, _env_file=None, anonymized_telemetry=False),
        )
    return _VECTORSTORE_INSTANCE


def buscar_script_interno(tema_ou_problema: str) -> str:
    """
    Realiza busca de similaridade semântica (Top 3) no ChromaDB local (./chroma_db)
    e retorna os trechos e caminhos dos scripts SQL homologados em formato JSON.
    """
    if not CHROMA_DB_DIR.exists():
        try:
            logger.warning("DETALHE LOCAL (fora do LLM) | ferramenta=buscar_script_interno | base ausente=%r",
                           str(CHROMA_DB_DIR))
        except Exception:
            pass
        return json.dumps({"status": "erro", "mensagem": TEXTO_BASE_VETORIAL_AUSENTE}, ensure_ascii=False)

    try:
        vectorstore = _obter_vectorstore()
        resultados = vectorstore.similarity_search_with_score(tema_ou_problema, k=3)

        scripts_encontrados = []
        arquivos_vistos = set()
        for doc, score in resultados:
            caminho_origem = doc.metadata.get("source", "desconhecido")
            try:
                nome_relativo = str(
                    Path(caminho_origem).relative_to(PROJECT_ROOT / "MeusScripts")
                )
            except ValueError:
                nome_relativo = Path(caminho_origem).name

            # Se o arquivo completo for compacto (<= 3000 caracteres), entrega o script SQL inteiro
            # para garantir que o Agente receba tanto o cabeçalho explicativo quanto a query SQL executável.
            conteudo_final = doc.page_content.strip()
            caminho_path = Path(caminho_origem)
            if caminho_path.exists() and nome_relativo not in arquivos_vistos:
                try:
                    texto_completo = caminho_path.read_text(encoding="utf-8", errors="replace").strip()
                    if len(texto_completo) <= 3000:
                        conteudo_final = texto_completo
                    else:
                        conteudo_final = texto_completo[:3000] + "\n-- ... [TRUNCADO] ..."
                except Exception:
                    pass
            arquivos_vistos.add(nome_relativo)

            scripts_encontrados.append(
                {
                    "arquivo": nome_relativo.replace("\\", "/"),
                    "score_distancia": round(float(score), 4),
                    "conteudo_sql": conteudo_final,
                }
            )

        return json.dumps(
            {
                "status": "sucesso",
                "consulta": tema_ou_problema,
                "total_encontrado": len(scripts_encontrados),
                "scripts_homologados": scripts_encontrados,
            },
            ensure_ascii=False,
        )

    except Exception as exc:
        # R-c (K3): ao LLM só o tipo; o detalhe vai ao log local.
        try:
            logger.warning(
                "DETALHE LOCAL (fora do LLM) | ferramenta=%s | erro=%s: %s",
                "buscar_script_interno", type(exc).__name__, exc,
            )
        except Exception:
            pass
        return json.dumps(
            {
                "status": "erro",
                "consulta": tema_ou_problema,
                "mensagem": f"Erro {type(exc).__name__}.",
            },
            ensure_ascii=False,
        )


# Schema no padrão OpenAI Tool Calling para exportação ao Orquestrador
rag_tools_schema: List[Dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "buscar_script_interno",
            "description": (
                "Pesquisa na base de conhecimento local do DBA por scripts SQL homologados, "
                "manuais ou queries históricas. Use sempre que precisar de uma query complexa "
                "que você não sabe de cor."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "tema_ou_problema": {
                        "type": "string",
                        "description": (
                            "O tema técnico, sintoma ou problema a ser pesquisado na base de scripts "
                            "(ex: 'bloqueio de linha lock', 'uso de tablespace', 'sessões inativas', 'rman backup')."
                        ),
                    }
                },
                "required": ["tema_ou_problema"],
            },
        },
    }
]


if __name__ == "__main__":
    print("=== Teste Isolado de Busca RAG Local (Top 3 Scripts DBA) ===")
    consulta_teste = "script para identificar bloqueios de linha e sessões bloqueadoras (locks)"
    print(f"\nPesquisando por: '{consulta_teste}'...")
    resultado_json = buscar_script_interno(consulta_teste)
    print("\n[Resultado do RAG]:")
    print(resultado_json)
