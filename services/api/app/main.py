import os
import time
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from .config import settings
from .mlflow import log_chat_run, log_upload_run
from .storage import save_upload
from .kafka import make_producer
from .rag import retrieve_with_diagnostics, build_prompt, groq_chat

app = FastAPI(title="RAG Groq + Kafka + Chroma")

producer = None

@app.on_event("startup")
def _startup():
    global producer
    os.makedirs(settings.storage_dir, exist_ok=True)
    producer = make_producer()

class ChatRequest(BaseModel):
    question: str
    top_k: int | None = None

@app.post("/documents")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Missing filename")
    started_at = time.perf_counter()
    meta = await save_upload(file)
    event = {
        "doc_id": meta["doc_id"],
        "filename": meta["filename"],
        "path": meta["path"],
    }
    producer.send(settings.kafka_topic_ingest, key=meta["doc_id"], value=event)
    producer.flush()
    log_upload_run(
        doc_id=meta["doc_id"],
        filename=meta["filename"],
        size_bytes=meta.get("size_bytes", 0),
        queued=True,
        latency_seconds=time.perf_counter() - started_at,
    )
    return {"status": "queued", **meta}

@app.post("/chat")
async def chat(req: ChatRequest):
    started_at = time.perf_counter()
    top_k = req.top_k or settings.rag_top_k
    retrieval = retrieve_with_diagnostics(req.question, top_k=top_k)
    chunks = retrieval["chunks"]
    system, user, sources = build_prompt(req.question, chunks)
    answer = await groq_chat(system, user)
    log_chat_run(
        question_length=len(req.question),
        top_k=top_k,
        chunks_retrieved=len(chunks),
        sources_returned=len(sources),
        answer_length=len(answer),
        latency_seconds=time.perf_counter() - started_at,
        query_embedding_dim=int(retrieval["query_embedding_dim"]),
        query_embedding_norm=float(retrieval["query_embedding_norm"]),
        query_embedding_preview=[float(x) for x in retrieval["query_embedding"][:10]],
        retrieval_scores=[float(x) for x in retrieval["retrieval_scores"]],
    )
    return {"answer": answer, "sources": sources}