from time import perf_counter
from uuid import uuid4

from starlette.middleware.base import (
    BaseHTTPMiddleware,
    RequestResponseEndpoint,
)
from starlette.requests import Request
from starlette.responses import Response

from app.core.logging import get_logger


logger = get_logger(
    "app.http"
)


class RequestLoggingMiddleware(
    BaseHTTPMiddleware
):

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:

        request_id = uuid4().hex

        request.state.request_id = (
            request_id
        )

        start_time = perf_counter()

        try:

            response = await call_next(
                request
            )

        except Exception:

            duration_ms = (
                perf_counter()
                - start_time
            ) * 1000

            logger.exception(
                (
                    "request_failed "
                    "method=%s "
                    "path=%s "
                    "duration_ms=%.2f "
                    "request_id=%s"
                ),
                request.method,
                request.url.path,
                duration_ms,
                request_id,
            )

            raise

        duration_ms = (
            perf_counter()
            - start_time
        ) * 1000

        response.headers[
            "X-Request-ID"
        ] = request_id

        logger.info(
            (
                "request_complete "
                "method=%s "
                "path=%s "
                "status=%s "
                "duration_ms=%.2f "
                "request_id=%s"
            ),
            request.method,
            request.url.path,
            response.status_code,
            duration_ms,
            request_id,
        )

        return response