# RAG + Groq + Kafka + MLOps

A production-ready MLOps stack for retrieval-augmented generation (RAG) with Groq, Chroma, and Kafka.

## Features

✅ **RAG Pipeline**: Upload PDFs/DOCX → Parse & chunk → Index in Chroma → Query with LLM
✅ **Async Ingestion**: Kafka-based document processing
✅ **MLflow Tracking**: Logs ingestion, chat metrics, embeddings, and retrieval scores
✅ **FastAPI**: RESTful API with automatic Swagger docs
✅ **Streamlit UI**: Easy-to-use interface for uploading and querying
✅ **Docker Compose**: One-command deployment
✅ **Vector Embeddings**: Normalized sentence-transformers embeddings
✅ **LLM Integration**: Groq API for fast inference

## Quick Start

### Prerequisites
- Docker & Docker Compose (for full stack)
- Python 3.11+ (for local development)
- Groq API key (get at [groq.com](https://console.groq.com))

### Run with Docker (Recommended)

```bash
# Clone and setup
cp .env.example .env
# Edit .env and add your GROQ_API_KEY

# Launch all services
docker compose up --build
```

Access at:
- **API Docs**: http://localhost:8080/docs
- **UI**: http://localhost:8501
- **Chroma Vector DB**: http://localhost:8000
- **MLflow Tracking**: http://localhost:5000

### Run Locally (without Docker)

See [STARTUP_GUIDE.md](STARTUP_GUIDE.md) for detailed local setup instructions.

## Architecture

```
UI (Streamlit)
    ↓
API (FastAPI)
    ├→ Upload Endpoint → Save File → Kafka Event
    └→ Chat Endpoint → Retrieve from Chroma → Groq LLM → Response
         ↑
      Chroma (Vector DB)
    
Worker (Kafka Consumer)
    → Parse PDF/DOCX → Chunk Text → Embed → Index in Chroma

MLflow (Experiment Tracking)
    ← All runs logged with metrics, params, artifacts
```

## Data Flow

1. **Upload**: User uploads PDF/DOCX in Streamlit UI
2. **Queue**: API saves file, publishes Kafka event
3. **Ingest**: Worker parses document, chunks text, computes embeddings, indexes in Chroma
4. **Query**: User asks question in Streamlit
5. **Retrieve**: API embeds question, retrieves top-K similar chunks from Chroma
6. **Generate**: API sends context + question to Groq for answer
7. **Track**: MLflow logs all metrics (embeddings, scores, latency, etc.)

## Project Structure

```
mlops/
├── services/
│   ├── api/           # FastAPI application
│   ├── worker/        # Kafka consumer for ingestion
│   ├── ui/            # Streamlit interface
│   └── mlflow/        # MLflow tracking server
├── docker-compose.yml # Full stack orchestration
├── .env.example       # Environment variables template
├── .gitignore         # Git ignore rules
├── STARTUP_GUIDE.md   # Detailed startup instructions
├── PROJECT_FILES_SUMMARY.md  # File-by-file documentation
└── tests/             # Unit tests
```

## MLflow Tracking

Every operation is tracked:
- **Uploads**: Document metadata, file size, latency
- **Chat Queries**: Question length, retrieval scores, answer stats
- **Ingestion**: Pages parsed, chunks indexed, status, latency
- **Embeddings**: Vector dimension, norm, sample values
- **Retrieval**: Top-1/min/max/avg cosine distances

View all experiments and runs at http://localhost:5000

## Configuration

All settings are in `.env` (copy from `.env.example`):
- `GROQ_API_KEY`: Your Groq API key (required)
- `GROQ_MODEL`: Model name (default: llama-3.1-70b-versatile)
- `RAG_TOP_K`: Number of chunks to retrieve (default: 6)
- `RAG_MAX_CONTEXT_CHARS`: Max context size for LLM (default: 12000)
- `MLFLOW_TRACKING_URI`: MLflow backend URI

## API Endpoints

### Upload Document
```bash
POST /documents
Content-Type: multipart/form-data

file: (PDF or DOCX file)
```

Response:
```json
{
  "status": "queued",
  "doc_id": "uuid",
  "filename": "document.pdf",
  "path": "/data/uploads/...",
  "size_bytes": 1024000
}
```

### Chat/Query
```bash
POST /chat
Content-Type: application/json

{
  "question": "What is this document about?",
  "top_k": 6
}
```

Response:
```json
{
  "answer": "The document is about...",
  "sources": [
    {
      "rank": 1,
      "doc_id": "uuid",
      "filename": "document.pdf",
      "page": 3,
      "chunk_id": "3-0"
    }
  ]
}
```

## Testing

Run unit tests:
```bash
pip install pytest
pytest tests/
```

## Documentation

- **[STARTUP_GUIDE.md](STARTUP_GUIDE.md)** – Detailed setup and troubleshooting
- **[PROJECT_FILES_SUMMARY.md](PROJECT_FILES_SUMMARY.md)** – File-by-file documentation
- **API Docs** – Interactive Swagger at `/docs` endpoint

## Troubleshooting

**API can't connect to Chroma?**
→ Ensure Chroma service is running on port 8000

**Worker not processing documents?**
→ Check Kafka is running, verify `KAFKA_BOOTSTRAP_SERVERS`

**No MLflow data showing?**
→ Verify `MLFLOW_TRACKING_URI` and check `.mlruns_local` directory

See [STARTUP_GUIDE.md](STARTUP_GUIDE.md) for more help.

## Tech Stack

- **API**: FastAPI, Pydantic, HTTPX
- **Worker**: Kafka-Python, Pydantic
- **UI**: Streamlit
- **Vector DB**: Chroma
- **Embeddings**: Sentence-Transformers (all-MiniLM-L6-v2)
- **LLM**: Groq API (llama-3.1-70b-versatile)
- **Message Queue**: Kafka
- **Tracking**: MLflow
- **Container**: Docker, Docker Compose