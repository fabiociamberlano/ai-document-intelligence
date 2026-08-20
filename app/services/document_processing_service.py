from datetime import (
    datetime,
    timezone,
)

from sqlalchemy import delete
from sqlalchemy.ext.asyncio import (
    AsyncSession,
)

from app.core.config import settings
from app.models.document import Document
from app.models.document_chunk import (
    DocumentChunk,
)
from app.models.document_status import (
    DocumentStatus,
)
from app.services.chunking_service import (
    chunk_text,
)
from app.services.embedding_service import (
    create_embeddings,
)
from app.services.pdf_service import (
    extract_pdf_pages,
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
        DocumentStatus
        .PROCESSING
        .value
    )

    document.error_message = None

    await db.commit()

    try:

        file_path = (
            settings.document_storage_path
            / document.storage_filename
        )

        pages = extract_pdf_pages(
            file_path
        )

        full_text = "\n\n".join(
            page
            for page in pages
            if page
        )

        chunk_data: list[
            tuple[int, int, str]
        ] = []

        chunk_index = 0

        for (
            page_number,
            page_text,
        ) in enumerate(
            pages,
            start=1,
        ):

            if not page_text:
                continue

            page_chunks = chunk_text(
                page_text
            )

            for chunk in page_chunks:

                chunk_data.append(
                    (
                        chunk_index,
                        page_number,
                        chunk,
                    )
                )

                chunk_index += 1

        if not chunk_data:

            raise ValueError(
                (
                    "No extractable text "
                    "found in document"
                )
            )

        chunk_contents = [
            chunk[2]
            for chunk in chunk_data
        ]

        embeddings = (
            await create_embeddings(
                chunk_contents
            )
        )

        if (
            len(embeddings)
            != len(chunk_data)
        ):

            raise ValueError(
                (
                    "Embedding count does "
                    "not match chunk count"
                )
            )

        await db.execute(
            delete(DocumentChunk)
            .where(
                DocumentChunk.document_id
                == document.id
            )
        )

        document_chunks = [
            DocumentChunk(
                document_id=document.id,
                chunk_index=(
                    chunk_index
                ),
                page_number=(
                    page_number
                ),
                content=content,
                embedding=embedding,
            )
            for (
                (
                    chunk_index,
                    page_number,
                    content,
                ),
                embedding,
            )
            in zip(
                chunk_data,
                embeddings,
                strict=True,
            )
        ]

        db.add_all(
            document_chunks
        )

        document.extracted_text = (
            full_text
        )

        document.page_count = len(
            pages
        )

        document.status = (
            DocumentStatus
            .READY
            .value
        )

        document.processed_at = (
            datetime.now(
                timezone.utc
            )
        )

        document.error_message = None

        await db.commit()

        await db.refresh(
            document
        )

    except Exception as error:

        await db.rollback()

        document = await db.get(
            Document,
            document_id,
            populate_existing=True,
        )

        if document is not None:

            document.status = (
                DocumentStatus
                .FAILED
                .value
            )

            document.error_message = (
                str(error)[:1000]
            )

            await db.commit()

            await db.refresh(
                document
            )

        raise