from datetime import (
    datetime,
    timezone,
)

from sqlalchemy.ext.asyncio import (
    AsyncSession,
)

from app.core.config import settings
from app.models.document import Document
from app.models.document_status import (
    DocumentStatus,
)
from app.services.pdf_service import (
    extract_pdf_text,
)


async def process_document(
    db: AsyncSession,
    document_id: int,
) -> None:

    document = await db.get(
        Document,
        document_id,
    )

    if document is None:
        return

    document.status = (
        DocumentStatus.PROCESSING.value
    )

    document.error_message = None

    await db.commit()

    try:

        file_path = (
            settings.document_storage_path
            / document.storage_filename
        )

        text, page_count = (
            extract_pdf_text(
                file_path
            )
        )

        document.extracted_text = text

        document.page_count = (
            page_count
        )

        document.status = (
            DocumentStatus.READY.value
        )

        document.processed_at = (
            datetime.now(
                timezone.utc
            )
        )

        document.error_message = None

        await db.commit()

        # Important with AsyncSession:
        # load server-generated values such
        # as updated_at explicitly.
        await db.refresh(
            document
        )

    except Exception as error:

        await db.rollback()

        document = await db.get(
            Document,
            document_id,
        )

        if document is not None:

            document.status = (
                DocumentStatus.FAILED.value
            )

            document.error_message = (
                str(error)[:1000]
            )

            await db.commit()

            await db.refresh(
                document
            )

        raise