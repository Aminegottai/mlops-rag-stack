import traceback
import time
from .kafka import make_consumer, make_producer
from .config import settings
from .mlflow import log_ingestion_run
from .ingest import ingest

def main():
    consumer = make_consumer()
    producer = make_producer()

    print("Worker started. Waiting for ingestion messages...")

    for msg in consumer:
        event = msg.value
        doc_id = event["doc_id"]
        filename = event.get("filename", "")
        path = event["path"]
        started_at = time.perf_counter()

        try:
            result = ingest(doc_id, filename, path)
            status = {"doc_id": doc_id, "status": "ingested", **result}
        except Exception as e:
            status = {"doc_id": doc_id, "status": "failed", "error": str(e), "trace": traceback.format_exc()}

        producer.send(settings.kafka_topic_status, key=doc_id, value=status)
        producer.flush()
        log_ingestion_run(
            doc_id=doc_id,
            filename=filename,
            status=status["status"],
            pages_parsed=int(status.get("pages_parsed", 0)),
            chunks_indexed=int(status.get("chunks_indexed", 0)),
            latency_seconds=time.perf_counter() - started_at,
            error=status.get("error"),
        )
        print("Status:", status)

if __name__ == "__main__":
    main()