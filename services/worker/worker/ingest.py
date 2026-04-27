from .parsers import parse_document
from .chunking import chunk_text
from .embeddings import embed_texts
from .chroma import get_collection
from .config import settings

def ingest(doc_id: str, filename: str, path: str):
    pages = parse_document(path)
    col = get_collection()

    ids = []
    docs = []
    metas = []

    for p in pages:
        page_num = p["page"]
        text = p["text"]
        chunks = chunk_text(text, settings.chunk_size_chars, settings.chunk_overlap_chars)
        for idx, ch in enumerate(chunks):
            chunk_id = f"{page_num}-{idx}"
            ids.append(f"{doc_id}:{chunk_id}")
            docs.append(ch)
            metas.append({
                "doc_id": doc_id,
                "filename": filename,
                "page": page_num,
                "chunk_id": chunk_id,
                "path": path,
            })

    if not docs:
        return {"pages_parsed": len(pages), "chunks_indexed": 0}

    vecs = embed_texts(docs)
    col.upsert(ids=ids, documents=docs, metadatas=metas, embeddings=vecs)
    return {"pages_parsed": len(pages), "chunks_indexed": len(docs)}