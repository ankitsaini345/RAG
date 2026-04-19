# Architecture Documentation

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                       Client Application                         │
│                    (Web UI / API Consumer)                       │
└────────────────────────────┬────────────────────────────────────┘
                             │
                    ┌────────▼────────┐
                    │  HTTPS/TLS      │
                    │  Reverse Proxy  │
                    │ (Nginx/HAProxy) │
                    └────────┬────────┘
                             │
         ┌───────────────────┼───────────────────┐
         │                   │                   │
    ┌────▼────┐         ┌────▼────┐        ┌────▼────┐
    │ Worker 1│         │ Worker 2│  ...   │ Worker N│
    │Gunicorn │         │Gunicorn │        │Gunicorn │
    └─┬──┬────┘         └─┬──┬────┘        └─┬──┬────┘
      │  │                │  │                │  │
      │  └────────────────┼──┼────────────────┘  │
      │                   │  │                   │
      └───────────────────┼──┼───────────────────┘
                          │  │
     ┌────────────────────▼──▼────────────────────┐
     │         FastAPI Application                │
     │  ┌──────────────────────────────────────┐  │
     │  │       API Routes Layer               │  │
     │  │  • Authentication (/auth)            │  │
     │  │  • Query (/query)                    │  │
     │  │  • Documents (/documents)            │  │
     │  │  • Health (/health)                  │  │
     │  └──────────────────────────────────────┘  │
     │                    │                       │
     │  ┌────────────────▼──────────────────┐    │
     │  │    Business Logic Services         │    │
     │  │  ┌──────────────────────────────┐ │    │
     │  │  │   RAG Service                │ │    │
     │  │  │ • Query Processing           │ │    │
     │  │  │ • Document Ranking           │ │    │
     │  │  │ • Answer Generation (GPT-4)  │ │    │
     │  │  └──────────────────────────────┘ │    │
     │  │  ┌──────────────────────────────┐ │    │
     │  │  │  Vector DB Service           │ │    │
     │  │  │ • Embedding Storage          │ │    │
     │  │  │ • Similarity Search          │ │    │
     │  │  └──────────────────────────────┘ │    │
     │  │  ┌──────────────────────────────┐ │    │
     │  │  │  PDF Service                 │ │    │
     │  │  │ • Text Extraction            │ │    │
     │  │  │ • Document Chunking          │ │    │
     │  │  └──────────────────────────────┘ │    │
     │  └────────────────┬───────────────────┘    │
     │                   │                       │
     │  ┌────────────────▼──────────────────┐    │
     │  │    Core Utilities                  │    │
     │  │  • Configuration Management        │    │
     │  │  • Logging                         │    │
     │  │  • Exception Handling              │    │
     │  │  • Data Models & Validation        │    │
     │  └────────────────────────────────────┘    │
     └─┬──────────────────────────────────────┬──┘
       │                                      │
    ┌──▼──────────────┐              ┌───────▼──────┐
    │   Data Layer    │              │ External APIs│
    │                 │              │              │
    │ ┌─────────────┐ │              │ ┌──────────┐ │
    │ │  Chroma DB  │ │              │ │ OpenAI   │ │
    │ │  (Vector)   │ │              │ │ API      │ │
    │ └─────────────┘ │              │ └──────────┘ │
    │ ┌─────────────┐ │              │              │
    │ │  File Store │ │              │ • Embeddings │
    │ │  (PDFs)     │ │              │ • GPT-4      │
    │ └─────────────┘ │              │              │
    │ ┌─────────────┐ │              └──────────────┘
    │ │  Logs       │ │
    │ │  (Rotated)  │ │
    │ └─────────────┘ │
    └─────────────────┘
```

## Data Flow

### Document Ingestion Pipeline

```
PDF Upload
    │
    ▼
┌─────────────────┐
│  Validate File  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Extract Text   │ ◄─── PyPDF2
│  (PyPDF2)       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Split into      │
│ Chunks          │ (Configurable size & overlap)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Generate        │
│ Embeddings      │ ◄─── OpenAI API
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Store in        │
│ Chroma DB       │ (With metadata)
└─────────────────┘
```

### Query Processing Pipeline

```
User Query
    │
    ▼
┌─────────────────────┐
│ Authenticate User   │ (JWT Token)
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│ Generate Query      │
│ Embedding           │ ◄─── OpenAI API
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│ Search Vector DB    │
│ (Similarity Match)  │ (Cosine distance)
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│ Build Context       │
│ from Results        │
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│ Generate Answer     │
│ with Context        │ ◄─── GPT-4 API
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│ Create Citations    │
│ Map Sources         │
└────────┬────────────┘
         │
         ▼
Return QueryResponse
with Answer + Sources
```

## Authentication Flow

```
User Credentials
    │
    ▼
┌─────────────────────┐
│  POST /auth/login   │
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│ Verify Credentials  │
│ (Hash comparison)   │
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│ Create JWT Token    │
│ • user_id           │
│ • role              │
│ • expiration        │
└────────┬────────────┘
         │
         ▼
Return Token to Client

────────────────────────────

Subsequent Requests:

Include Token in Header
Authorization: Bearer <JWT>
    │
    ▼
┌─────────────────────┐
│ Extract Token       │
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│ Verify Signature    │
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│ Check Expiration    │
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│ Extract user_id     │
│ Extract role        │
└────────┬────────────┘
         │
         ▼
Create User Context
for Request
```

## Role-Based Access Control

```
┌──────────────────────────────────────────────────────┐
│                    Request                            │
└────────────────────────┬─────────────────────────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │  Extract JWT Token   │
              └──────────┬───────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │  Decode & Verify     │
              │  Extract Role        │
              └──────────┬───────────┘
                         │
         ┌───────────────┼───────────────┐
         │               │               │
         ▼               ▼               ▼
    ┌────────┐      ┌────────┐     ┌────────┐
    │ ADMIN  │      │ USER   │     │VIEWER  │
    └────┬───┘      └────┬───┘     └────┬───┘
         │               │             │
         ▼               ▼             ▼
    ┌────────────────────────────────────────┐
    │          Check Endpoint Role           │
    │      Requirements vs User Role         │
    └─┬──────────────────────────────────────┤
      │                                      │
   Access Allowed                    Access Denied
      │                                      │
      ▼                                      ▼
   Process Request                    Return 403 Forbidden
```

### Permission Matrix

| Endpoint               | Admin | User | Viewer |
| ---------------------- | ----- | ---- | ------ |
| POST /query            | ✅    | ✅   | ✅     |
| POST /documents/upload | ✅    | ✅   | ❌     |
| GET /documents         | ✅    | ✅   | ✅     |
| GET /health            | ✅    | ✅   | ✅     |
| GET /health/stats      | ✅    | ❌   | ❌     |

## Component Interactions

### RAG Service Dependencies

```
RAGService
    │
    ├─► VectorDBService
    │   └─► Chroma Client
    │       └─► Persistent Storage
    │
    └─► OpenAI API
        ├─► Embeddings
        └─► GPT-4 Completions
```

### Request Handler Dependencies

```
APIRoute
    │
    ├─► Authentication (JWT)
    │   └─► User Verification
    │
    ├─► Authorization (RBAC)
    │   └─► Role Verification
    │
    ├─► RAGService
    │   ├─► VectorDB Query
    │   └─► OpenAI Generation
    │
    └─► Error Handling
        └─► Logging
```

## Performance Characteristics

### Latency Breakdown (Per Query)

| Component            | Typical  | Max       |
| -------------------- | -------- | --------- |
| JWT Verification     | 10ms     | 50ms      |
| DB Query             | 100ms    | 500ms     |
| Embedding Generation | 200ms    | 1000ms    |
| GPT-4 Generation     | 2000ms   | 10000ms   |
| **Total**            | **2.3s** | **11.5s** |

### Throughput

- Single Worker: 10 queries/sec
- 4 Workers: 40 queries/sec
- 8 Workers: 80 queries/sec

### Storage

| Component      | Per Document                 | Scalability |
| -------------- | ---------------------------- | ----------- |
| Raw PDF        | Variable                     | Linear      |
| Extracted Text | ~5x compression              | Linear      |
| Embeddings     | 1,536 floats (6KB) per chunk | Linear      |
| Metadata       | ~1KB                         | Linear      |

## Scaling Strategy

### Horizontal Scaling

- Multiple Gunicorn workers (processed by LB)
- Shared chroma_db (NFS, cloud storage)
- Redis cache (optional, future)

### Vertical Scaling

- Increase server resources
- Optimize chunk size
- Tune embedding batch size

### Database Scaling

- Implement collection sharding
- Use vector DB clustering
- Implement caching layers

## Security Architecture

```
┌──────────────────────────────────┐
│      HTTPS/TLS Encryption        │
├──────────────────────────────────┤
│      Request Validation          │
├──────────────────────────────────┤
│    Authentication (JWT)          │
├──────────────────────────────────┤
│   Authorization (RBAC)           │
├──────────────────────────────────┤
│    Input Sanitization            │
├──────────────────────────────────┤
│    Rate Limiting (planned)        │
├──────────────────────────────────┤
│    Audit Logging                 │
└──────────────────────────────────┘
```

## Deployment Architecture

### Development

```
Developer Machine
    │
    ├─► Python venv
    ├─► FastAPI (dev server)
    └─► Chroma DB (local)
```

### Production (Docker)

```
Docker Host
    │
    ├─► Nginx Container (Reverse Proxy)
    ├─► RAG Backend Container
    │   ├─► Gunicorn (4 workers)
    │   ├─► FastAPI App
    │   └─► Chroma DB (mounted volume)
    └─► Redis Container (optional)
```

### Enterprise (Kubernetes)

```
Kubernetes Cluster
    │
    ├─► Ingress (HTTPS)
    ├─► Load Balancer Service
    ├─► RAG Deployment Replicas (3+)
    │   └─► Pod with RAG Container
    ├─► Persistent Volumes
    │   ├─► Chroma DB Storage
    │   └─► PDF Upload Storage
    └─► ConfigMap & Secrets
        ├─► Application Config
        └─► API Keys
```

---

For more details, see:

- [README.md](README.md)
- [DEPLOYMENT.md](DEPLOYMENT.md)
