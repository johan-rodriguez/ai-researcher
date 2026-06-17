import os
from typing import List, Union
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_qdrant import Qdrant
from langchain_core.documents import Document
from qdrant_client import QdrantClient

def get_vector_embeddings() -> OllamaEmbeddings:
    """Initialize Ollama embeddings from environment variables."""
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    model = os.getenv("OLLAMA_EMBEDDING_MODEL", "nomic-embed-text")
    return OllamaEmbeddings(base_url=base_url, model=model)


def get_vector_store(collection_name: str) -> Union[Chroma, Qdrant]:
    """Retrieve the VectorStore client for a specific collection.
    
    Reads configurations from environment:
    - VECTOR_DB_BACKEND: 'chroma' or 'qdrant' (default: chroma)
    - VECTOR_DB_HOST: host endpoint (default: localhost)
    - DATA_DIR: data storage path (default: /data)
    """
    backend = os.getenv("VECTOR_DB_BACKEND", "chroma").lower()
    embeddings = get_vector_embeddings()
    
    if backend == "qdrant":
        host = os.getenv("VECTOR_DB_HOST", "localhost")
        # Initialize the sync Qdrant client
        client = QdrantClient(host=host, port=6333)
        return Qdrant(
            client=client,
            collection_name=collection_name,
            embeddings=embeddings
        )
    else:
        # Default to Chroma
        data_dir = os.getenv("DATA_DIR", "/data")
        persist_dir = os.path.join(data_dir, "chroma")
        return Chroma(
            collection_name=collection_name,
            embedding_function=embeddings,
            persist_directory=persist_dir
        )


def index_paper(chunks: List[Document], collection_name: str) -> int:
    """Embed and index document chunks into the specified collection.
    
    Ensures idempotency by generating deterministic IDs based on the collection
    name and chunk index.
    Returns the number of indexed chunks.
    """
    if not chunks:
        return 0
        
    vector_store = get_vector_store(collection_name)
    
    # Generate deterministic IDs to ensure idempotency
    ids = [f"{collection_name}_chunk_{i}" for i in range(len(chunks))]
    
    # Index the documents
    vector_store.add_documents(chunks, ids=ids)
    
    return len(chunks)
