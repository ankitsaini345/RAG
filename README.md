# Enterprise RAG System

A production-grade Retrieval-Augmented Generation (RAG) system built with FastAPI, OpenAI, and Chroma Vector DB.

## Overview

This system provides:

- **PDF Ingestion Pipeline**: Automatically extract, chunk, and embed PDF documents
- **OpenAI Integration**: Uses GPT-4 for answer generation and text-embedding-3-small for embeddings
- **Vector Database**: Persistent storage with Chroma for efficient similarity search
- **Role-Based Access Control**: Admin, User, and Viewer roles with JWT authentication
- **Source Citations**: Every answer includes source documents with similarity scores
- **Production-Ready**: Comprehensive logging, error handling, and Docker deployment

## Architecture

```
app/
├── core/                 # Core configuration and utilities
│   ├── config.py        # Environment and settings management
│   ├── logger.py        # Logging configuration
│   ├── models.py        # Pydantic models for validation
│   └── exceptions.py    # Custom exceptions
├── services/            # Business logic layer
│   ├── rag_service.py  # RAG operations (query, embedding)
│   ├── pdf_service.py  # PDF processing pipeline
│   └── vector_db_service.py  # Vector DB operations
├── api/                 # API layer
│   ├── routes.py       # API endpoints
│   └── auth.py         # Authentication & authorization
└── main.py             # FastAPI application entry point

scripts/
└── ingest_pdf.py       # Bulk PDF ingestion script

tests/
├── test_services.py    # Service unit tests
└── test_api.py         # API integration tests

data/
└── uploads/            # PDF uploads directory

chroma_db/              # Vector database persistence

logs/                   # Application logs
```

## Features

### 1. PDF Ingestion Pipeline

- Upload PDF documents via API
- Automatic text extraction from PDFs
- Intelligent chunking with configurable size and overlap
- Full pipeline: Upload → Extract → Chunk → Embed → Store

### 2. Vector Database (Chroma)

- Persistent storage with cosine similarity
- Automatic embedding generation via OpenAI
- Efficient retrieval with configurable top-k and similarity thresholds
- Collection management and statistics

### 3. RAG Query Engine

- Natural language queries
- Context retrieval from vector database
- GPT-4 answer generation
- Source attribution with similarity scores
- Performance metrics (response time tracking)

### 4. Role-Based Access Control

- **Admin**: Full access including document upload and system statistics
- **User**: Can upload documents and query the system
- **Viewer**: Read-only access to query results
- JWT token-based authentication
- Configurable token expiration

### 5. API Endpoints

#### Authentication

- `POST /auth/login` - Login and get access token

#### Query

- `POST /query` - Submit a query and get answer with sources

#### Documents

- `POST /documents/upload` - Upload PDF document
- `GET /documents` - List all documents

#### Health & Stats

- `GET /health` - Health check
- `GET /health/stats` - System statistics (admin only)

## Installation

### Prerequisites

- Python 3.11+
- OpenAI API key
- Docker (optional)

### Local Setup

1. **Clone the repository**

```bash
cd RAG
```

2. **Create virtual environment**

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Configure environment**

```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

5. **Run the application**

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

### Docker Setup

1. **Configure environment**

```bash
cp .env.example .env
# Add your OpenAI API key to .env
```

2. **Build and run with Docker Compose**

```bash
docker-compose up -d
```

3. **Access the API**

```
http://localhost:8000
```

## Usage

### API Documentation

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Authentication

Login to get access token:

```bash
curl -X POST "http://localhost:8000/auth/login?username=admin&password=admin_password"
```

Demo credentials:

- **Admin**: username=`admin`, password=`admin_password`
- **User**: username=`user`, password=`user_password`
- **Viewer**: username=`viewer`, password=`viewer_password`

### Upload Document

```bash
curl -X POST "http://localhost:8000/documents/upload" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@document.pdf"
```

### Query the System

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is machine learning?",
    "top_k": 5,
    "min_similarity": 0.6
  }'
```

### Bulk PDF Ingestion

```bash
# Ingest single file
python scripts/ingest_pdf.py path/to/document.pdf

# Ingest directory
python scripts/ingest_pdf.py path/to/pdf/directory/
```

## Configuration

Key configuration options in `.env`:

```ini
# OpenAI Configuration
OPENAI_API_KEY=sk-...
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
OPENAI_GPT_MODEL=gpt-4-turbo
OPENAI_MAX_TOKENS=2048

# Chroma Database
CHROMA_PERSIST_DIR=./chroma_db
CHROMA_COLLECTION_NAME=rag_documents

# RAG Configuration
TOP_K_DOCUMENTS=5          # Number of documents to retrieve
MIN_SIMILARITY_SCORE=0.6   # Minimum similarity threshold
CHUNK_SIZE=1000            # Characters per chunk
CHUNK_OVERLAP=100          # Character overlap between chunks

# JWT Authentication
SECRET_KEY=your-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/rag_system.log
```

## Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_services.py

# Run with coverage
pytest --cov=app tests/
```

## Logging

Application logs are persisted to `logs/rag_system.log` with:

- Rotating file handler (10MB per file, 5 backups)
- Console output
- Structured logging with timestamps
- Configurable log level (DEBUG, INFO, WARNING, ERROR)

View logs:

```bash
tail -f logs/rag_system.log
```

## Production Deployment

### Pre-deployment Checklist

1. ✅ Update OpenAI API key in `.env`
2. ✅ Change `SECRET_KEY` to a strong random value
3. ✅ Configure `ALLOWED_ORIGINS` for CORS
4. ✅ Set `DEBUG=False`
5. ✅ Review and adjust configuration parameters
6. ✅ Test with sample PDFs
7. ✅ Review logging setup
8. ✅ Enable HTTPS for production

### Docker Deployment

```bash
# Build image
docker build -t rag-system .

# Run with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f rag-backend

# Stop services
docker-compose down
```

### Environment Variables for Production

```bash
export OPENAI_API_KEY="sk-..."
export SECRET_KEY="change-to-strong-key"
export DEBUG="False"
export LOG_LEVEL="INFO"
export ALLOWED_ORIGINS='["https://yourdomain.com"]'
```

## Performance Considerations

1. **Embedding Generation**: ~0.1-0.2 seconds per document chunk
2. **Vector Search**: <100ms for similarity search in large collections
3. **GPT-4 Generation**: 1-3 seconds depending on answer length
4. **Total Query Time**: Typically 2-5 seconds end-to-end

### Optimization Tips

- Adjust `CHUNK_SIZE` and `CHUNK_OVERLAP` for your use case
- Use `TOP_K_DOCUMENTS` efficiently (usually 3-5 is sufficient)
- Set appropriate `MIN_SIMILARITY_SCORE` threshold
- Consider caching for frequently asked questions
- Use ReadReplicas for horizontal scaling

## Troubleshooting

### Issue: OpenAI API Key Error

```
Solution: Ensure OPENAI_API_KEY is correctly set in .env
```

### Issue: Vector DB Connection Error

```
Solution: Check if chroma_db directory exists and has write permissions
```

### Issue: PDF Processing Failed

```
Solution: Ensure PDF is valid and not corrupted. Max size is 50MB by default.
```

### Issue: Out of Memory

```
Solution: Reduce CHUNK_SIZE or process PDFs in smaller batches
```

## Security Best Practices

1. ✅ Use strong `SECRET_KEY` for JWT
2. ✅ Rotate API keys regularly
3. ✅ Use HTTPS in production
4. ✅ Implement rate limiting
5. ✅ Use environment variables for secrets
6. ✅ Regularly update dependencies
7. ✅ Implement request validation
8. ✅ Use role-based access control

## Contributing

1. Create a feature branch
2. Make your changes
3. Run tests: `pytest`
4. Submit a pull request

## License

MIT License

## Support

For issues or questions:

1. Check the documentation
2. Review logs in `logs/rag_system.log`
3. Check API docs at `/docs` endpoint
4. Create an issue with detailed information

## Roadmap

- [ ] Multi-language support
- [ ] Advanced RAG with re-ranking
- [ ] Document versioning
- [ ] Analytics dashboard
- [ ] Webhook integrations
- [ ] Caching layer (Redis)
- [ ] Advanced search filters
- [ ] Chat history persistence
