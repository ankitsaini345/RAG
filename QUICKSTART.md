# Quick Start Guide

Get the RAG system up and running in minutes.

## Option 1: Local Development (Fastest)

### Prerequisites

- Python 3.11+
- OpenAI API key

### Setup (5 minutes)

```bash
# 1. Navigate to project
cd RAG

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env and add your OpenAI API key

# 5. Initialize system
python scripts/init_system.py

# 6. Run development server
uvicorn app.main:app --reload
```

### Access the API

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **API Root**: http://localhost:8000

## Option 2: Docker (Most Convenient)

### Prerequisites

- Docker & Docker Compose installed

### Setup (3 minutes)

```bash
# 1. Navigate to project
cd RAG

# 2. Configure environment
cp .env.example .env
# Edit .env and add your OpenAI API key

# 3. Start services
docker-compose up -d

# 4. Wait for startup (check health)
curl http://localhost:8000/health

# 5. View logs
docker-compose logs -f rag-backend
```

### Access the API

- **Swagger UI**: http://localhost:8000/docs
- **API Root**: http://localhost:8000

### Stop services

```bash
docker-compose down
```

## Demo Credentials

Use these to test authentication:

| Role   | Username | Password        |
| ------ | -------- | --------------- |
| Admin  | admin    | admin_password  |
| User   | user     | user_password   |
| Viewer | viewer   | viewer_password |

## API Usage Examples

### 1. Get Login Token

```bash
curl -X POST "http://localhost:8000/auth/login?username=admin&password=admin_password"
```

Response:

```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

Save the token as: `TOKEN="<access_token_here>"`

### 2. Upload a PDF Document

```bash
curl -X POST "http://localhost:8000/documents/upload" \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@your_document.pdf"
```

Response:

```json
{
  "document_id": "550e8400-e29b-41d4-a716-446655440000",
  "filename": "your_document.pdf",
  "message": "Document uploaded and ingested successfully",
  "status": "completed"
}
```

### 3. Query the System

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is machine learning?",
    "top_k": 5,
    "min_similarity": 0.6
  }'
```

Response:

```json
{
  "query": "What is machine learning?",
  "answer": "Machine learning is a subset of artificial intelligence...",
  "sources": [
    {
      "document_id": "550e8400-...",
      "filename": "document.pdf",
      "chunk_index": 0,
      "content_preview": "Machine learning is an application of artificial intelligence...",
      "similarity_score": 0.87
    }
  ],
  "response_time_ms": 2345,
  "timestamp": "2024-04-19T10:30:00"
}
```

### 4. List Documents

```bash
curl -X GET "http://localhost:8000/documents" \
  -H "Authorization: Bearer $TOKEN"
```

### 5. Health Check

```bash
curl -X GET "http://localhost:8000/health"
```

### 6. Get System Stats (Admin only)

```bash
curl -X GET "http://localhost:8000/health/stats" \
  -H "Authorization: Bearer $TOKEN"
```

## Bulk PDF Ingestion

### Ingest a Single File

```bash
python scripts/ingest_pdf.py path/to/document.pdf
```

### Ingest a Directory

```bash
# Put all PDF files in a folder
python scripts/ingest_pdf.py path/to/pdf/folder/
```

## Testing

### Run All Tests

```bash
pytest
```

### Run Specific Test File

```bash
pytest tests/test_services.py -v
```

### Run with Coverage

```bash
pytest --cov=app tests/
```

## Common Issues

### Issue: "OpenAI API key not set"

**Solution**:

- Ensure `.env` file exists
- Check that `OPENAI_API_KEY=sk-...` is set
- Restart the application

### Issue: "Vector DB connection failed"

**Solution**:

- Ensure `chroma_db/` directory exists
- Check folder permissions: `chmod 755 chroma_db/`
- Restart the application

### Issue: "PDF processing failed"

**Solution**:

- Verify PDF is valid (not corrupted)
- Check file size (max 50MB by default)
- View logs: `tail -f logs/rag_system.log`

### Issue: Port 8000 already in use

**Solution** (Docker):

- Use different port: `docker-compose -f docker-compose.yml up -d -e PORT=8001`

**Solution** (Local):

```bash
uvicorn app.main:app --port 8001
```

## Project Structure

```
RAG/
├── app/                          # Main application
│   ├── api/                      # API routes & auth
│   │   ├── routes.py            # API endpoints
│   │   └── auth.py              # Authentication & RBAC
│   ├── services/                # Business logic
│   │   ├── rag_service.py      # RAG operations
│   │   ├── pdf_service.py      # PDF processing
│   │   └── vector_db_service.py # Vector DB operations
│   ├── core/                    # Core utilities
│   │   ├── config.py            # Configuration
│   │   ├── models.py            # Pydantic models
│   │   ├── logger.py            # Logging setup
│   │   └── exceptions.py        # Custom exceptions
│   └── main.py                  # FastAPI app
├── scripts/                      # Utility scripts
│   ├── ingest_pdf.py            # PDF ingestion
│   └── init_system.py           # System initialization
├── tests/                        # Test suite
│   ├── test_api.py              # API tests
│   └── test_services.py         # Service tests
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment template
├── Dockerfile                    # Docker image
├── docker-compose.yml           # Docker Compose config
├── gunicorn_config.py           # Production server config
├── README.md                    # Full documentation
├── DEPLOYMENT.md                # Deployment guide
└── ARCHITECTURE.md              # Architecture docs
```

## Next Steps

1. ✅ [Setup the system](#setup)
2. ✅ [Get API token](#1-get-login-token)
3. ✅ [Upload a PDF](#2-upload-a-pdf-document)
4. ✅ [Query the system](#3-query-the-system)
5. 📚 Read the [full documentation](README.md)
6. 🚀 Deploy to [production](DEPLOYMENT.md)

## Advanced Topics

- [Architecture Overview](ARCHITECTURE.md)
- [Deployment Guide](DEPLOYMENT.md)
- [Configuration Options](README.md#configuration)
- [Performance Tuning](README.md#performance-considerations)

## Support

- 📖 Documentation: [README.md](README.md)
- 🏗️ Architecture: [ARCHITECTURE.md](ARCHITECTURE.md)
- 🚀 Deployment: [DEPLOYMENT.md](DEPLOYMENT.md)
- 🐛 Issues: Check logs in `logs/rag_system.log`

---

**Ready to get started?** Follow [Option 1](#option-1-local-development-fastest) or [Option 2](#option-2-docker-most-convenient) above!
