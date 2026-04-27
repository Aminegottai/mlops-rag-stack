# Startup Guide

## Prerequisites
- Docker & Docker Compose installed
- Python 3.11+ (if running components locally)

## Quick Start with Docker

### 1. Setup environment
```bash
cp .env.example .env
# Edit .env and set GROQ_API_KEY
```

### 2. Launch all services
```bash
docker compose up --build
```

Services will be available at:
- **API docs**: http://localhost:8080/docs
- **UI**: http://localhost:8501
- **Chroma**: http://localhost:8000
- **MLflow**: http://localhost:5000

## Local Development (without Docker)

### Setup Python environment
```bash
python -m venv venv
.\venv\Scripts\Activate.ps1  # Windows
source venv/bin/activate     # Linux/Mac

# Install dependencies for API
cd services/api
pip install -r requirements.txt

# Install dependencies for Worker
cd ../worker
pip install -r requirements.txt

# Install dependencies for UI
cd ../ui
pip install -r requirements.txt
```

### Run each service separately

**1. MLflow UI** (in terminal 1):
```bash
mlflow ui --backend-store-uri file:///$(pwd)/.mlruns_local --port 5000
```

**2. API** (in terminal 2):
```bash
cd services/api
python -m uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
```

**3. Chroma** (in terminal 3):
```bash
chroma run --path ./chroma_data --port 8000
```

**4. Kafka** (in terminal 4):
```bash
# Requires local Kafka installation or Docker:
docker run -d -p 9092:9092 bitnami/kafka:3.7
```

**5. Worker** (in terminal 5):
```bash
cd services/worker
python -m worker.main
```

**6. UI** (in terminal 6):
```bash
cd services/ui
streamlit run ui/app.py
```

## Workflow Example

1. Open http://localhost:8501 (UI)
2. Upload a PDF or DOCX in the "Upload" tab
3. Check MLflow at http://localhost:5000 to see ingestion run
4. Go to "Chat" tab, ask a question
5. View chat run and retrieval scores in MLflow

## Troubleshooting

### API can't connect to Chroma
- Ensure Chroma is running on port 8000
- Check `CHROMA_HTTP_HOST` and `CHROMA_HTTP_PORT` in config

### Worker not processing messages
- Verify Kafka is running on port 9092
- Check `KAFKA_BOOTSTRAP_SERVERS` in config

### MLflow UI shows no data
- Verify `MLFLOW_TRACKING_URI` points to correct backend
- Check `.mlruns_local` directory exists and has permission

## Environment Variables Reference

See `.env.example` for all available configuration options.
