import os
import uuid
from fastapi import UploadFile
from .config import settings

def ensure_storage_dir():
    os.makedirs(settings.storage_dir, exist_ok=True)

async def save_upload(file: UploadFile) -> dict:
    ensure_storage_dir()
    doc_id = str(uuid.uuid4())
    filename = file.filename or "document"
    ext = os.path.splitext(filename)[1].lower()
    safe_name = f"{doc_id}{ext if ext else ''}"
    path = os.path.join(settings.storage_dir, safe_name)

    with open(path, "wb") as f:
        content = await file.read()
        f.write(content)

    return {"doc_id": doc_id, "filename": filename, "path": path, "size_bytes": len(content)}