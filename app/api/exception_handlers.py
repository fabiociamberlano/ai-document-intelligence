from fastapi import Request
from fastapi.responses import (
    JSONResponse,
)

from app.core.logging import get_logger
from app.exceptions import (
    AIServiceError,
)


logger = get_logger(
    "app.errors"
)


async def ai_service_exception_handler(
    request: Request,
    exc: AIServiceError,
) -> JSONResponse:

    request_id = getattr(
        request.state,
        "request_id",
        None,
    )

    logger.error(
        (
            "ai_service_error "
            "path=%s "
            "request_id=%s "
            "error=%s"
        ),
        request.url.path,
        request_id,
        str(exc),
    )

    return JSONResponse(
        status_code=503,
        content={
            "detail": (
                "AI service temporarily "
                "unavailable"
            ),
            "request_id": request_id,
        },
        headers=(
            {
                "X-Request-ID":
                request_id
            }
            if request_id
            else {}
        ),
    )


async def unhandled_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:

    request_id = getattr(
        request.state,
        "request_id",
        None,
    )

    logger.error(
        (
            "unhandled_error "
            "path=%s "
            "request_id=%s "
            "error=%r"
        ),
        request.url.path,
        request_id,
        exc,
    )

    return JSONResponse(
        status_code=500,
        content={
            "detail": (
                "Internal server error"
            ),
            "request_id": request_id,
        },
        headers=(
            {
                "X-Request-ID":
                request_id
            }
            if request_id
            else {}
        ),
    )