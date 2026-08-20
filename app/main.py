from fastapi import FastAPI

from app.api.routes.auth import (
    router as auth_router,
)
from app.api.routes.documents import (
    router as documents_router,
)
from app.api.routes.health import (
    router as health_router,
)


app = FastAPI(
    title="AI Document Intelligence API",
    description=(
        "API for document processing, "
        "semantic search and AI-powered "
        "question answering."
    ),
    version="0.1.0",
)


app.include_router(
    health_router,
    prefix="/api",
)

app.include_router(
    auth_router,
    prefix="/api",
)

app.include_router(
    documents_router,
    prefix="/api",
)