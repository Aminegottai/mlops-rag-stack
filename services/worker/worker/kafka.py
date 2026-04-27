import json
from kafka import KafkaConsumer, KafkaProducer
from .config import settings

def make_consumer():
    return KafkaConsumer(
        settings.kafka_topic_ingest,
        bootstrap_servers=settings.kafka_bootstrap_servers,
        value_deserializer=lambda v: json.loads(v.decode("utf-8")),
        key_deserializer=lambda v: v.decode("utf-8") if v else None,
        group_id="ingestion-workers",
        auto_offset_reset="earliest",
        enable_auto_commit=True,
    )

def make_producer():
    return KafkaProducer(
        bootstrap_servers=settings.kafka_bootstrap_servers,
        value_serializer=lambda v: json.dumps(v).encode("utf-8"),
        key_serializer=lambda v: v.encode("utf-8") if isinstance(v, str) else v,
    )