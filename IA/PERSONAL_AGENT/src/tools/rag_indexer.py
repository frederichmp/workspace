"""
Módulo de Indexação RAG Local (Retrieval-Augmented Generation) para Scripts Oracle DBA.
Lê todos os arquivos .sql e .txt do repositório de scripts homologados (./MeusScripts e SCRIPT STARTUP GIT/oracle),
quebra em chunks de 1000 caracteres (overlap 200), gera embeddings locais (all-MiniLM-L6-v2)
e persiste no banco vetorial ChromaDB (./chroma_db).
"""
import os
import shutil
import warnings
from pathlib import Path
from typing import List

# Plano 1.11-ensaio-geral-ajustes, AJ10: embeddings só do cache local, sem download. O huggingface_hub e o
# transformers leem estas variáveis no import; por isso elas vêm antes de qualquer import de terceiros. O valor é
# forçado (não setdefault): um "0" do ambiente ou do .env não reabre o download.
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

warnings.filterwarnings("ignore")

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Caminhos base do projeto e do repositório de scripts Oracle do Workspace
SRC_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = SRC_DIR.parent
WORKSPACE_ROOT = PROJECT_ROOT.parent.parent

MEUS_SCRIPTS_DIR = PROJECT_ROOT / "MeusScripts"
ORACLE_WORKSPACE_SCRIPTS_DIR = WORKSPACE_ROOT / "SCRIPT STARTUP GIT" / "oracle"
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


def sincronizar_scripts_oracle() -> Path:
    """
    Garante que a pasta ./MeusScripts exista e sincroniza os scripts .sql e .txt
    do diretório 'SCRIPT STARTUP GIT/oracle' do Workspace para dentro de ./MeusScripts.
    """
    MEUS_SCRIPTS_DIR.mkdir(parents=True, exist_ok=True)

    if ORACLE_WORKSPACE_SCRIPTS_DIR.exists():
        contador = 0
        for ext in ("*.sql", "*.txt", "*.md"):
            for arquivo in ORACLE_WORKSPACE_SCRIPTS_DIR.rglob(ext):
                rel_path = arquivo.relative_to(ORACLE_WORKSPACE_SCRIPTS_DIR)
                destino = MEUS_SCRIPTS_DIR / rel_path
                destino.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(arquivo, destino)
                contador += 1
        print(
            f"[RAG Indexer]: {contador} arquivos sincronizados de "
            f"'{ORACLE_WORKSPACE_SCRIPTS_DIR}' para '{MEUS_SCRIPTS_DIR}'."
        )
    return MEUS_SCRIPTS_DIR


def indexar_base_conhecimento(
    pasta_scripts: str | Path = MEUS_SCRIPTS_DIR,
    pasta_chroma: str | Path = CHROMA_DB_DIR,
) -> int:
    """
    Lê todos os arquivos .sql e .txt de ./MeusScripts usando DirectoryLoader + TextLoader,
    divide em chunks de 1000 caracteres (overlap 200) e persiste os vetores no ChromaDB local.
    Retorna o total de chunks indexados.
    """
    pasta_alvo = Path(pasta_scripts)
    if not pasta_alvo.exists() or not any(pasta_alvo.rglob("*.*")):
        sincronizar_scripts_oracle()

    documentos = []
    # Carrega arquivos .sql e .txt com detecção automática de encoding (UTF-8 / Latin-1)
    for padrao in ("**/*.sql", "**/*.txt"):
        loader = DirectoryLoader(
            str(pasta_alvo),
            glob=padrao,
            loader_cls=TextLoader,
            loader_kwargs={"autodetect_encoding": True},
            show_progress=False,
            use_multithreading=True,
        )
        documentos.extend(loader.load())

    if not documentos:
        print(f"[RAG Indexer]: Nenhum arquivo .sql ou .txt encontrado em '{pasta_alvo}'.")
        return 0

    print(f"[RAG Indexer]: {len(documentos)} arquivos carregados. Gerando chunks...")

    # Quebra os arquivos em chunks de 1000 caracteres com 200 de overlap
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n-- ====", "\n\n", "\n", " ", ""],
    )
    chunks = splitter.split_documents(documentos)

    print(
        f"[RAG Indexer]: Inicializando modelo de embeddings '{EMBEDDING_MODEL_REPO}' (revisão fixa, cache local)..."
    )
    embeddings = HuggingFaceEmbeddings(model_name=_caminho_modelo_local())

    # Limpa índice anterior caso exista para evitar duplicação ao reindexar
    caminho_chroma = Path(pasta_chroma)
    if caminho_chroma.exists():
        shutil.rmtree(caminho_chroma)

    print(f"[RAG Indexer]: Gravando {len(chunks)} chunks em '{caminho_chroma}'...")
    import chromadb.config

    Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=str(caminho_chroma),
        client_settings=chromadb.config.Settings(is_persistent=True, _env_file=None, anonymized_telemetry=False),
    )

    return len(chunks)


if __name__ == "__main__":
    print("=== Iniciando Indexação da Base de Conhecimento DBA (RAG Local) ===")
    sincronizar_scripts_oracle()
    total_chunks = indexar_base_conhecimento()
    print(f"\n[Concluído]: {total_chunks} chunks salvos com sucesso em '{CHROMA_DB_DIR}'!")
