import chromadb
from chromadb.config import Settings as ChromaSettings
from .config import settings

def get_client():
    return chromadb.HttpClient(
        host=settings.chroma_http_host,
        port=settings.chroma_http_port,
        settings=ChromaSettings(anonymized_telemetry=False),
    )

def get_collection(name: str = "documents"):
    client = get_client()
    return client.get_or_create_collection(name=name, metadata={"hnsw:space": "cosine"})