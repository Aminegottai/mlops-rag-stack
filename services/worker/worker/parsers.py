import os
import fitz  # pymupdf
from docx import Document

def parse_pdf(path: str) -> list[dict]:
    doc = fitz.open(path)
    out = []
    for i, page in enumerate(doc, start=1):
        text = page.get_text("text")
        if text and text.strip():
            out.append({"page": i, "text": text})
    return out

def parse_docx(path: str) -> list[dict]:
    d = Document(path)
    text = "\n".join([p.text for p in d.paragraphs if p.text.strip()])
    return [{"page": 1, "text": text}] if text.strip() else []

def parse_document(path: str) -> list[dict]:
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        return parse_pdf(path)
    if ext in (".docx", ".doc"):
        return parse_docx(path)
    raise ValueError(f"Unsupported file type: {ext}")