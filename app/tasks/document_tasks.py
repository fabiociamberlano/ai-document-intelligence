import asyncio

from app.db.session import (
    AsyncSessionLocal,
    engine,
)
from app.services.document_processing_service import (
    process_document,
)
from app.worker.celery_app import (
    celery_app,
)


async def process_document_async(
    document_id: int,
) -> None:

    try:

        async with (
            AsyncSessionLocal()
            as db
        ):

            await process_document(
                db,
                document_id,
            )

    finally:

        await engine.dispose()


@celery_app.task(
    name="process_document",
)
def process_document_task(
    document_id: int,
) -> None:

    asyncio.run(
        process_document_async(
            document_id
        )
    )