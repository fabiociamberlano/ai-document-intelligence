from fastapi import FastAPI

from app.api.exception_handlers import (
    ai_service_exception_handler,
    unhandled_exception_handler,
)
from app.api.routes.auth import (
    router as auth_router,
)
from app.api.routes.documents import (
    router as documents_router,
)
from app.api.routes.health import (
    router as health_router,
)
from app.core.logging import (
    configure_logging,
)
from app.exceptions import (
    AIServiceError,
)
from app.middleware.request_logging import (
    RequestLoggingMiddleware,
)


configure_logging()


app = FastAPI(
    title="AI Document Intelligence API",
    description=(
        "API for document processing, "
        "semantic search and local "
        "RAG question answering."
    ),
    version="0.1.0",
)


app.add_middleware(
    RequestLoggingMiddleware
)


app.add_exception_handler(
    AIServiceError,
    ai_service_exception_handler,
)

app.add_exception_handler(
    Exception,
    unhandled_exception_handler,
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