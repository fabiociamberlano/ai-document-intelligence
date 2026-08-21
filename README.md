# AI Document Intelligence

[![CI](https://github.com/fabiociamberlano/ai-document-intelligence/actions/workflows/ci.yml/badge.svg)](https://github.com/fabiociamberlano/ai-document-intelligence/actions/workflows/ci.yml)

Production-oriented AI document intelligence backend built with **FastAPI, PostgreSQL, pgvector, Redis, Celery, Sentence Transformers, PyTorch, NumPy and a local LLM**.

The application allows authenticated users to upload PDF documents, process them asynchronously, generate multilingual vector embeddings, perform semantic search, and ask natural-language questions using a fully local Retrieval-Augmented Generation (RAG) pipeline.

No external AI API is required for embeddings or question answering.

---

## Overview

AI Document Intelligence is a backend application designed to demonstrate how modern AI capabilities can be integrated into a production-oriented Python service.

Users can:

- register and authenticate with JWT
- upload PDF documents
- process documents asynchronously
- extract text from PDFs
- split documents into token-based chunks
- generate local multilingual embeddings
- persist embeddings in PostgreSQL using pgvector
- perform semantic vector search
- ask natural-language questions about a specific document
- receive AI-generated answers grounded in retrieved document content
- identify the source page and chunk used to generate the answer

The project combines traditional backend engineering with applied AI techniques such as embeddings, vector similarity, semantic retrieval and RAG.

---

## Key Features

### Authentication

- User registration
- JWT authentication
- Password hashing with Argon2
- Protected document endpoints
- Per-user document isolation

Users can only access, search and query their own documents.

---

### PDF Document Management

Authenticated users can:

- upload PDF files
- list uploaded documents
- retrieve document metadata
- delete documents
- monitor processing status

Supported document states:

```text
UPLOADED
    ↓
PROCESSING
    ↓
READY

or

FAILED
```

Uploaded files are validated using both:

- `.pdf` file extension
- `%PDF-` file signature

A configurable upload size limit is also enforced.

---

### Asynchronous Document Processing

Document processing is designed around:

- **Celery**
- **Redis**
- **PostgreSQL**

Production-like flow:

```text
FastAPI
   ↓
PDF upload
   ↓
PostgreSQL metadata
   ↓
Celery task
   ↓
Redis broker
   ↓
Celery worker
   ↓
PDF processing
```

The worker performs:

```text
PDF
 ↓
text extraction
 ↓
page extraction
 ↓
token chunking
 ↓
embedding generation
 ↓
pgvector persistence
 ↓
READY
```

For Windows development environments where Celery workers are not officially supported, the application can run processing eagerly.

---

## Local AI Embeddings

Embeddings are generated locally using:

**sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2**

The model:

- supports multilingual semantic representation
- works well with Italian and English documents
- generates **384-dimensional embeddings**
- runs locally through PyTorch
- requires no external embedding API

Example:

```text
"Quanto dura il contratto?"
        ↓
Sentence Transformer
        ↓
[0.083, -0.041, 0.118, ...]
        ↓
384-dimensional vector
```

The same process is applied to each document chunk.

Semantically similar text produces vectors that are close in the embedding space even when the wording or language is different.

This enables use cases such as:

```text
Italian query
     ↓
English PDF
     ↓
relevant English passage
```

without translating the document first.

---

## NumPy and Vector Similarity

**NumPy** is used to implement and demonstrate vector operations behind semantic similarity.

The project includes an in-memory semantic search implementation based on cosine similarity.

Core operations include:

```python
np.asarray(...)
np.dot(...)
np.linalg.norm(...)
```

Cosine similarity is calculated conceptually as:

```text
                 A · B
similarity = --------------
              ||A|| × ||B||
```

This implementation demonstrates the mathematical foundation of vector search before moving retrieval into PostgreSQL with pgvector.

The project therefore includes both:

```text
NumPy semantic similarity
→ educational / in-memory implementation

pgvector semantic similarity
→ persistent database-backed implementation
```

---

## PostgreSQL + pgvector

Document embeddings are persisted directly inside PostgreSQL using the pgvector extension.

Each document is divided into multiple chunks:

```text
Document
   │
   ├── Chunk 0
   ├── Chunk 1
   ├── Chunk 2
   └── ...
```

Each chunk stores:

- document ID
- chunk index
- source page number
- textual content
- 384-dimensional embedding

Conceptually:

```text
document_chunks
───────────────────────────────
id
document_id
chunk_index
page_number
content
embedding VECTOR(384)
created_at
```

Semantic search uses pgvector cosine distance.

Conceptually:

```sql
SELECT *
FROM document_chunks
WHERE document_id = :document_id
ORDER BY embedding <=> :query_embedding
LIMIT :top_k;
```

This means vector retrieval is executed directly inside PostgreSQL instead of loading every embedding into Python.

---

## Semantic Search

The API exposes document-specific semantic search.

```text
POST /api/documents/{document_id}/search
```

Example request:

```json
{
  "query": "Quanto dura il contratto?",
  "top_k": 3
}
```

Example response:

```json
{
  "document_id": 5,
  "query": "Quanto dura il contratto?",
  "results": [
    {
      "chunk_index": 7,
      "page_number": 4,
      "content": "The agreement shall remain in force for 24 months...",
      "similarity": 0.82
    }
  ]
}
```

The query can be expressed differently from the original document wording.

Because the embedding model is multilingual, cross-language retrieval is also supported.

---

# Retrieval-Augmented Generation (RAG)

The application includes a fully local RAG pipeline.

```text
User Question
      ↓
Embedding Model
      ↓
Query Embedding
      ↓
PostgreSQL + pgvector
      ↓
Top Relevant Chunks
      ↓
Context Construction
      ↓
Local LLM
      ↓
Grounded Answer
      +
Document Sources
```

The RAG implementation separates retrieval from generation.

### Retrieval

The multilingual Sentence Transformer converts the question into an embedding.

pgvector compares it with stored document chunk embeddings and retrieves the most relevant passages.

### Augmentation

Retrieved chunks are converted into structured context containing:

```text
source
page
chunk
content
```

### Generation

The context and user question are passed to a local instruction-tuned language model.

The model is instructed to:

- use only retrieved document content
- avoid outside knowledge
- state when the document does not contain enough information
- answer in the same language as the user question

---

## Local LLM

Question answering uses:

**Qwen/Qwen2.5-0.5B-Instruct**

The model runs locally through:

- Hugging Face Transformers
- PyTorch

No external LLM API is required.

The model is executed in inference mode:

```python
with torch.inference_mode():
    model.generate(...)
```

This means the application performs inference only:

```text
pre-trained model
      ↓
new input
      ↓
generated answer
```

No training or fine-tuning is performed.

The model is intentionally lightweight so the project can demonstrate local RAG without requiring high-end GPU infrastructure.

The LLM can be replaced through configuration without redesigning the application architecture.

---

## Source Attribution

The LLM does **not** generate source metadata.

Instead, sources are retrieved directly from PostgreSQL.

This prevents the model from inventing page references.

The API response separates:

```text
answer
→ generated by the LLM

sources
→ retrieved from PostgreSQL
```

Example:

```json
{
  "document_id": 5,
  "question": "Quanto dura il contratto?",
  "answer": "Il contratto ha una durata di 24 mesi.",
  "sources": [
    {
      "chunk_index": 7,
      "page_number": 4,
      "content": "The agreement shall remain in force for 24 months...",
      "similarity": 0.82
    }
  ]
}
```

---

# Architecture

```mermaid
flowchart TD

    USER[Client / User]

    API[FastAPI API]

    AUTH[JWT Authentication]

    DB[(PostgreSQL + pgvector)]

    REDIS[(Redis)]

    WORKER[Celery Worker]

    PDF[PDF Storage]

    EXTRACT[pypdf Text Extraction]

    CHUNK[Token-based Chunking]

    EMBED[Sentence Transformer]

    TORCH1[PyTorch]

    VECTOR[Vector Embeddings]

    SEARCH[pgvector Semantic Search]

    CONTEXT[RAG Context Builder]

    LLM[Qwen Local LLM]

    TORCH2[PyTorch Inference]

    ANSWER[Answer + Sources]


    USER --> API

    API --> AUTH

    AUTH --> DB

    API --> PDF

    API --> REDIS

    REDIS --> WORKER

    WORKER --> PDF

    WORKER --> EXTRACT

    EXTRACT --> CHUNK

    CHUNK --> EMBED

    EMBED --> TORCH1

    TORCH1 --> VECTOR

    VECTOR --> DB

    USER --> API

    API --> SEARCH

    SEARCH --> DB

    DB --> CONTEXT

    CONTEXT --> LLM

    LLM --> TORCH2

    TORCH2 --> ANSWER

    ANSWER --> API

    API --> USER
```

---

# Technology Stack

| Area | Technology |
|---|---|
| Language | Python 3.13 |
| API Framework | FastAPI |
| Validation | Pydantic |
| ORM | SQLAlchemy Async |
| Database | PostgreSQL 18 |
| Vector Database | pgvector |
| PostgreSQL Driver | asyncpg |
| Migrations | Alembic |
| Authentication | JWT |
| Password Hashing | Argon2 |
| PDF Processing | pypdf |
| Async File I/O | aiofiles |
| Background Jobs | Celery |
| Message Broker | Redis |
| Embedding Model | Sentence Transformers |
| Transformer Runtime | PyTorch |
| Vector Mathematics | NumPy |
| Model Ecosystem | Hugging Face Transformers |
| Local LLM | Qwen2.5-0.5B-Instruct |
| Testing | pytest |
| Containers | Docker |
| Orchestration | Docker Compose |
| CI | GitHub Actions |
| API Documentation | OpenAPI / Swagger |

---

# API Endpoints

## Health

```text
GET /api/health
```

---

## Authentication

```text
POST /api/auth/register
POST /api/auth/token
GET  /api/auth/me
```

---

## Documents

```text
POST   /api/documents
GET    /api/documents
GET    /api/documents/{document_id}
DELETE /api/documents/{document_id}
```

---

## Semantic Search

```text
POST /api/documents/{document_id}/search
```

---

## RAG Question Answering

```text
POST /api/documents/{document_id}/ask
```

---

# Document Processing Pipeline

A successful upload follows this lifecycle:

```text
1. Authenticate user

2. Validate PDF

3. Store file

4. Create document record
   status = UPLOADED

5. Send Celery task to Redis

6. Worker receives task
   status = PROCESSING

7. Extract text page by page

8. Tokenize text

9. Create overlapping chunks

10. Generate local embeddings

11. Store chunks and VECTOR(384)
    embeddings in PostgreSQL

12. status = READY
```

If processing fails:

```text
status = FAILED
error_message = ...
```

---

# Chunking Strategy

Documents are split using the tokenizer associated with the embedding model.

Default configuration:

```text
Chunk size:
100 tokens

Overlap:
20 tokens
```

Example:

```text
Chunk 1
tokens 0 → 99

Chunk 2
tokens 80 → 179

Chunk 3
tokens 160 → 259
```

Overlap reduces information loss at chunk boundaries.

Page numbers are preserved so retrieved chunks can be traced back to the original PDF.

---

# Security

The application includes:

- JWT authentication
- Argon2 password hashing
- protected document endpoints
- per-user document ownership
- hidden documents belonging to other users
- upload size limits
- PDF extension validation
- PDF signature validation
- environment-based secrets
- `.env` exclusion from Git
- safe API error responses

A user cannot access or query another user's document simply by guessing its ID.

---

# Logging and Observability

HTTP requests are logged with:

```text
HTTP method
path
status
response time
request ID
```

Example:

```text
request_complete
method=POST
path=/api/documents/5/ask
status=200
duration_ms=4281.43
request_id=...
```

Each response also includes:

```text
X-Request-ID
```

Sensitive values such as JWT tokens, passwords and complete document contents are intentionally not logged.

AI-specific failures are translated into clean API errors rather than exposing internal stack traces.

---

# Error Handling

The API distinguishes between different failure categories.

```text
Client errors
→ 4xx

AI model unavailable
→ 503

Unexpected server errors
→ 500
```

Examples include:

```text
404
Document not found

409
Document not ready for semantic search

413
PDF exceeds configured size limit

422
Invalid request

503
Local AI service unavailable
```

---

# Testing

The test suite covers areas including:

- health endpoint
- authentication/security utilities
- PDF validation
- PDF text extraction
- token chunking
- NumPy cosine similarity
- embedding ranking
- RAG context construction
- RAG orchestration
- request ID middleware

AI orchestration tests mock retrieval and generation so unit tests remain:

```text
fast
deterministic
CI-friendly
```

The normal test suite therefore does not need to load the complete local LLM.

Run:

```bash
pytest
```

---

# Docker Architecture

Docker Compose runs:

```text
db
→ PostgreSQL 18 + pgvector

redis
→ Celery message broker

migrate
→ Alembic migrations

api
→ FastAPI application

worker
→ Celery document processor
```

Persistent/shared volumes are used for:

```text
PostgreSQL data
PDF storage
Hugging Face model cache
```

The API and worker share document storage so uploaded PDFs can be processed by a separate worker container.

---

# Running with Docker

Create the Docker environment file:

```bash
cp .env.docker.example .env.docker
```

Configure at least:

```env
POSTGRES_PASSWORD=change-this
JWT_SECRET_KEY=change-this-with-a-long-random-value
```

Build:

```bash
docker compose --env-file .env.docker build
```

Start:

```bash
docker compose --env-file .env.docker up -d
```

Check services:

```bash
docker compose --env-file .env.docker ps
```

The API is available at:

```text
http://localhost:8000
```

Swagger documentation:

```text
http://localhost:8000/docs
```

Health endpoint:

```text
http://localhost:8000/api/health
```

Stop the stack:

```bash
docker compose --env-file .env.docker down
```

Remove volumes as well:

```bash
docker compose --env-file .env.docker down -v
```

---

# Local Development

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it and install dependencies:

```bash
pip install -r requirements.txt
```

Create:

```text
.env
```

based on:

```text
.env.example
```

Apply migrations:

```bash
alembic upgrade head
```

Start FastAPI:

```bash
fastapi dev app/main.py
```

For local environments where a real Celery worker is not available:

```env
CELERY_TASK_ALWAYS_EAGER=True
```

This executes document processing inline while keeping the same processing service used by Celery.

---

# Continuous Integration

GitHub Actions runs two independent validation stages.

## Python Tests

```text
checkout
↓
Python 3.13
↓
install dependencies
↓
pytest
```

## Docker Integration

```text
Docker build
↓
PostgreSQL + pgvector
↓
Redis
↓
Alembic migrations
↓
FastAPI
↓
Celery worker
↓
health checks
↓
pgvector validation
↓
VECTOR(384) validation
↓
Celery worker ping
↓
Celery task registration
↓
container test suite
```

The Docker integration job runs with:

```text
CELERY_TASK_ALWAYS_EAGER=False
```

which verifies that document processing infrastructure works with a real:

```text
FastAPI
↓
Redis
↓
Celery Worker
```

architecture.

---

# Engineering Decisions

## Local AI instead of paid APIs

The project intentionally uses local models instead of external paid AI APIs.

Benefits:

- no per-request AI cost
- no API key required
- data remains local
- reproducible development environment
- direct experience with Transformer inference
- model provider can be replaced later

The architecture can later be extended with external providers without redesigning the RAG pipeline.

---

## Separate Embedding Model and LLM

Two different models perform different jobs.

### Embedding model

```text
Sentence Transformer
↓
text → vector
↓
retrieval
```

### Language model

```text
Qwen
↓
context → generated text
↓
generation
```

This separation keeps the architecture modular.

---

## PostgreSQL as Application and Vector Database

Instead of introducing a separate vector database, the application uses:

```text
PostgreSQL
+
pgvector
```

Benefits include:

- fewer infrastructure components
- relational and vector data in one database
- transactional document metadata
- simple ownership filtering
- straightforward backups and migrations

---

## Exact Search Before Approximate Indexing

The project currently uses exact cosine vector search.

Approximate indexes such as:

```text
HNSW
IVFFlat
```

are intentionally not enabled yet.

For the current dataset size, exact retrieval provides simple and deterministic results.

HNSW would become appropriate when scaling to substantially larger vector collections.

---

## Sources Come From the Database

The LLM generates the answer but does not invent source metadata.

```text
LLM
→ answer

PostgreSQL
→ page
→ chunk
→ similarity
→ source content
```

This reduces the risk of hallucinated citations.

---

## AI Work Is Kept Outside the Event Loop

CPU-bound model inference is executed using worker threads when invoked from async application code.

This prevents synchronous model execution from directly blocking the FastAPI event loop.

Document ingestion is additionally designed to run through Celery workers.

---

# Current Limitations

The current version intentionally focuses on the core document intelligence architecture.

Known limitations include:

- PDF text extraction only
- no OCR for scanned/image-only PDFs
- lightweight local LLM prioritizes portability over maximum answer quality
- no conversation history
- no streaming generation
- exact vector search rather than HNSW
- local filesystem document storage
- one-document-at-a-time RAG queries
- no dedicated AI evaluation benchmark yet

---

# Future Improvements

Possible future extensions include:

- OCR for scanned PDFs
- HNSW vector indexes
- larger or quantized local LLMs
- GPU inference
- streaming responses
- conversational document chat
- multi-document retrieval
- hybrid keyword + semantic search
- retrieval score thresholds
- reranking models
- automated RAG evaluation
- object storage such as S3
- model provider abstraction
- optional OpenAI-compatible providers
- observability and metrics
- rate limiting
- document processing retries
- distributed worker scaling

---

# Project Structure

```text
ai-document-intelligence/
│
├── app/
│   ├── api/
│   │   ├── routes/
│   │   ├── dependencies.py
│   │   └── exception_handlers.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── logging.py
│   │   └── security.py
│   │
│   ├── db/
│   │   ├── base.py
│   │   └── session.py
│   │
│   ├── middleware/
│   │   └── request_logging.py
│   │
│   ├── models/
│   │   ├── document.py
│   │   ├── document_chunk.py
│   │   ├── document_status.py
│   │   └── user.py
│   │
│   ├── schemas/
│   │
│   ├── services/
│   │   ├── auth_service.py
│   │   ├── chunking_service.py
│   │   ├── document_processing_service.py
│   │   ├── document_service.py
│   │   ├── embedding_service.py
│   │   ├── llm_service.py
│   │   ├── pdf_service.py
│   │   ├── rag_service.py
│   │   ├── similarity_service.py
│   │   └── vector_search_service.py
│   │
│   ├── tasks/
│   │   └── document_tasks.py
│   │
│   ├── worker/
│   │   └── celery_app.py
│   │
│   └── main.py
│
├── docker/
│   └── postgres/
│       └── init.sql
│
├── migrations/
│
├── scripts/
│   ├── embedding_demo.py
│   ├── reprocess_document.py
│   └── semantic_demo.py
│
├── tests/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── Dockerfile
├── compose.yaml
├── requirements.txt
├── .env.example
├── .env.docker.example
└── README.md
```

---

# What This Project Demonstrates

This project was built to demonstrate practical backend and AI engineering rather than only model experimentation.

It combines:

```text
Backend Engineering
+
Database Design
+
Authentication
+
Async Python
+
Background Processing
+
Docker
+
CI
+
Transformer Inference
+
PyTorch
+
NumPy
+
Embeddings
+
Vector Databases
+
Semantic Search
+
RAG
```

The goal is to show how AI models can be integrated into a structured, testable and maintainable backend architecture.

---

# Status

**v1.0 — Feature Complete**

Core functionality is implemented and validated through automated tests and Docker-based CI integration.