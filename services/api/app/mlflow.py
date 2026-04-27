import logging

import mlflow

from .config import settings

logger = logging.getLogger(__name__)
_initialized = False


def _ensure_initialized() -> bool:
    global _initialized
    if _initialized:
        return True
    if not settings.mlflow_tracking_uri:
        return False

    try:
        mlflow.set_tracking_uri(settings.mlflow_tracking_uri)
        mlflow.set_experiment(settings.mlflow_experiment_name)
        _initialized = True
        return True
    except Exception as exc:
        logger.warning("MLflow initialization failed: %s", exc)
        return False


def log_upload_run(doc_id: str, filename: str, size_bytes: int, queued: bool, latency_seconds: float) -> None:
    if not _ensure_initialized():
        return

    try:
        with mlflow.start_run(run_name="document_upload"):
            mlflow.set_tag("service", "api")
            mlflow.set_tag("event", "upload")
            mlflow.log_param("doc_id", doc_id)
            mlflow.log_param("filename", filename)
            mlflow.log_metric("size_bytes", float(size_bytes))
            mlflow.log_metric("queued", 1.0 if queued else 0.0)
            mlflow.log_metric("latency_seconds", float(latency_seconds))
    except Exception as exc:
        logger.warning("MLflow upload logging failed: %s", exc)


def log_chat_run(
    question_length: int,
    top_k: int,
    chunks_retrieved: int,
    sources_returned: int,
    answer_length: int,
    latency_seconds: float,
    query_embedding_dim: int,
    query_embedding_norm: float,
    query_embedding_preview: list[float],
    retrieval_scores: list[float],
) -> None:
    if not _ensure_initialized():
        return

    try:
        with mlflow.start_run(run_name="chat_request"):
            mlflow.set_tag("service", "api")
            mlflow.set_tag("event", "chat")
            mlflow.log_param("top_k", top_k)
            mlflow.log_param("query_embedding_preview", ",".join(f"{x:.6f}" for x in query_embedding_preview))
            mlflow.log_metric("question_length", float(question_length))
            mlflow.log_metric("chunks_retrieved", float(chunks_retrieved))
            mlflow.log_metric("sources_returned", float(sources_returned))
            mlflow.log_metric("answer_length", float(answer_length))
            mlflow.log_metric("query_embedding_dim", float(query_embedding_dim))
            mlflow.log_metric("query_embedding_norm", float(query_embedding_norm))
            if retrieval_scores:
                mlflow.log_metric("retrieval_score_top1", float(retrieval_scores[0]))
                mlflow.log_metric("retrieval_score_min", float(min(retrieval_scores)))
                mlflow.log_metric("retrieval_score_max", float(max(retrieval_scores)))
                mlflow.log_metric("retrieval_score_avg", float(sum(retrieval_scores) / len(retrieval_scores)))
            mlflow.log_dict(
                {
                    "retrieval_scores": retrieval_scores,
                    "query_embedding_preview": query_embedding_preview,
                },
                "retrieval_debug.json",
            )
            mlflow.log_metric("latency_seconds", float(latency_seconds))
    except Exception as exc:
        logger.warning("MLflow chat logging failed: %s", exc)