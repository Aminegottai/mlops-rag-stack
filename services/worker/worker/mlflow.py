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


def log_ingestion_run(
    doc_id: str,
    filename: str,
    status: str,
    pages_parsed: int,
    chunks_indexed: int,
    latency_seconds: float,
    error: str | None = None,
) -> None:
    if not _ensure_initialized():
        return

    try:
        with mlflow.start_run(run_name="document_ingestion"):
            mlflow.set_tag("service", "worker")
            mlflow.set_tag("event", "ingestion")
            mlflow.log_param("doc_id", doc_id)
            mlflow.log_param("filename", filename)
            mlflow.log_param("status", status)
            mlflow.log_metric("pages_parsed", float(pages_parsed))
            mlflow.log_metric("chunks_indexed", float(chunks_indexed))
            mlflow.log_metric("latency_seconds", float(latency_seconds))
            if error:
                mlflow.set_tag("error", error[:500])
    except Exception as exc:
        logger.warning("MLflow ingestion logging failed: %s", exc)