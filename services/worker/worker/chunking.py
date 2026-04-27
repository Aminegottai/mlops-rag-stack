def chunk_text(text: str, chunk_size: int = 1200, overlap: int = 150) -> list[str]:
    t = " ".join(text.split())
    chunks = []
    start = 0
    while start < len(t):
        end = min(len(t), start + chunk_size)
        chunk = t[start:end]
        if chunk.strip():
            chunks.append(chunk)
        if end == len(t):
            break
        start = max(0, end - overlap)
    return chunks