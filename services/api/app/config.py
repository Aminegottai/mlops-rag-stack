from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    groq_api_key: str
    groq_model: str = "llama-3.1-70b-versatile"

    kafka_bootstrap_servers: str = "localhost:9092"
    kafka_topic_ingest: str = "docs.ingest"
    kafka_topic_status: str = "docs.status"

    chroma_http_host: str = "localhost"
    chroma_http_port: int = 8000

    storage_dir: str = "./uploads"

    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    rag_top_k: int = 6
    rag_max_context_chars: int = 12000

    mlflow_tracking_uri: str = ""
    mlflow_experiment_name: str = "rag-groq-kafka"

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()