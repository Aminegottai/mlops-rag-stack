from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    kafka_bootstrap_servers: str = "localhost:9092"
    kafka_topic_ingest: str = "docs.ingest"
    kafka_topic_status: str = "docs.status"

    chroma_http_host: str = "localhost"
    chroma_http_port: int = 8000

    storage_dir: str = "./uploads"

    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    chunk_size_chars: int = 1200
    chunk_overlap_chars: int = 150

    mlflow_tracking_uri: str = ""
    mlflow_experiment_name: str = "rag-groq-kafka"

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()