PROJECT_FILES_SUMMARY.mdimport httpx
from .config import settings
from .embeddings import embed_texts
from .chroma import get_collection

def retrieve(query: str, top_k: int):
    return retrieve_with_diagnostics(query, top_k)["chunks"]

def retrieve_with_diagnostics(query: str, top_k: int) -> dict:
    qvec = embed_texts([query])[0]
    col = get_collection()
    res = col.query(
        query_embeddings=[qvec],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )
    chunks = []
    scores = []
    for doc, meta, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0]):
        distance = float(dist)
        chunks.append({"text": doc, "meta": meta, "distance": distance})
        scores.append(distance)

    # For cosine distance, lower is better. Norm should be close to 1 because embeddings are normalized.
    norm = sum(v * v for v in qvec) ** 0.5
    return {
        "chunks": chunks,
        "query_embedding": qvec,
        "query_embedding_dim": len(qvec),
        "query_embedding_norm": norm,
        "retrieval_scores": scores,
    }

def build_prompt(question: str, chunks: list[dict]) -> tuple[str, list[dict]]:
    context_parts = []
    sources = []
    total = 0
    for i, c in enumerate(chunks, start=1):
        snippet = c["text"]
        meta = c["meta"] or {}
        src = {
            "rank": i,
            "doc_id": meta.get("doc_id"),
            "filename": meta.get("filename"),
            "page": meta.get("page"),
            "chunk_id": meta.get("chunk_id"),
        }
        tag = f"[Source {i}: {src['filename']} p.{src['page']} chunk {src['chunk_id']}]"
        block = f"{tag}\n{snippet}\n"
        if total + len(block) > settings.rag_max_context_chars:
            break
        context_parts.append(block)
        sources.append(src)
        total += len(block)

    system = (
        "You are a helpful assistant. Answer using ONLY the provided context. "
        "If the answer is not in the context, say you don't know. "
        "Cite sources like (Source 1), (Source 2) etc."
    )
    user = f"CONTEXT:\n{''.join(context_parts)}\nQUESTION:\n{question}"
    return system, user, sources

async def groq_chat(system: str, user: str) -> str:
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {settings.groq_api_key}"}
    payload = {
        "model": settings.groq_model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "temperature": 0.2,
    }
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(url, headers=headers, json=payload)
        r.raise_for_status()
        data = r.json()
        return data["choices"][0]["message"]["content"]