import logging
from pathlib import Path
from uuid import uuid4

import aiofiles
from fastapi import UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import (
    AsyncSession,
)

from app.core.config import settings
from app.exceptions import (
    DocumentTooLargeError,
    InvalidDocumentFileError,
)
from app.models.document import Document
from app.models.document_status import (
    DocumentStatus,
)
from app.models.user import User


logger = logging.getLogger(__name__)


CHUNK_SIZE = 1024 * 1024

PDF_SIGNATURE = b"%PDF-"


def normalize_filename(
    filename: str | None,
) -> str:

    if not filename:
        return "document.pdf"

    normalized = filename.replace(
        "\\",
        "/",
    )

    normalized = normalized.split("/")[-1]

    return normalized[:255]


def validate_pdf_filename(
    filename: str,
) -> None:

    if (
        Path(filename)
        .suffix
        .lower()
        != ".pdf"
    ):
        raise InvalidDocumentFileError(
            "Only PDF files are supported"
        )


def validate_pdf_header(
    data: bytes,
) -> None:

    if not data.startswith(
        PDF_SIGNATURE
    ):
        raise InvalidDocumentFileError(
            "File content is not a valid PDF"
        )


async def store_pdf(
    file: UploadFile,
) -> tuple[
    str,
    int,
]:

    original_filename = (
        normalize_filename(
            file.filename
        )
    )

    validate_pdf_filename(
        original_filename
    )

    await file.seek(0)

    first_chunk = await file.read(
        CHUNK_SIZE
    )

    validate_pdf_header(
        first_chunk
    )

    storage_directory = (
        settings.document_storage_path
    )

    storage_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    storage_filename = (
        f"{uuid4().hex}.pdf"
    )

    destination = (
        storage_directory
        / storage_filename
    )

    size_bytes = 0

    try:

        async with aiofiles.open(
            destination,
            "wb",
        ) as output:

            chunk = first_chunk

            while chunk:

                size_bytes += len(chunk)

                if (
                    size_bytes
                    > settings
                    .max_upload_size_bytes
                ):
                    raise (
                        DocumentTooLargeError(
                            (
                                "Document exceeds "
                                "maximum upload size"
                            )
                        )
                    )

                await output.write(
                    chunk
                )

                chunk = await file.read(
                    CHUNK_SIZE
                )

    except Exception:

        destination.unlink(
            missing_ok=True
        )

        raise

    finally:

        await file.close()

    return (
        storage_filename,
        size_bytes,
    )


async def create_document(
    db: AsyncSession,
    file: UploadFile,
    owner: User,
) -> Document:

    original_filename = (
        normalize_filename(
            file.filename
        )
    )

    content_type = (
        file.content_type
        or "application/octet-stream"
    )

    storage_filename, size_bytes = (
        await store_pdf(
            file
        )
    )

    document = Document(
        owner_id=owner.id,
        filename=original_filename,
        storage_filename=(
            storage_filename
        ),
        content_type=content_type,
        size_bytes=size_bytes,
        status=(
            DocumentStatus
            .UPLOADED
            .value
        ),
    )

    db.add(document)

    try:

        await db.commit()

    except Exception:

        await db.rollback()

        (
            settings
            .document_storage_path
            .joinpath(
                storage_filename
            )
            .unlink(
                missing_ok=True
            )
        )

        raise

    await db.refresh(
        document
    )

    return document


async def list_documents(
    db: AsyncSession,
    owner_id: int,
) -> list[Document]:

    result = await db.execute(
        select(Document)
        .where(
            Document.owner_id
            == owner_id
        )
        .order_by(
            Document.created_at.desc()
        )
    )

    return list(
        result.scalars().all()
    )


async def get_document(
    db: AsyncSession,
    document_id: int,
    owner_id: int,
) -> Document | None:

    result = await db.execute(
        select(Document)
        .where(
            Document.id
            == document_id,
            Document.owner_id
            == owner_id,
        )
    )

    return (
        result
        .scalar_one_or_none()
    )


async def delete_document(
    db: AsyncSession,
    document: Document,
) -> None:

    storage_filename = (
        document.storage_filename
    )

    await db.delete(
        document
    )

    await db.commit()

    file_path = (
        settings
        .document_storage_path
        / storage_filename
    )

    try:

        file_path.unlink(
            missing_ok=True
        )

    except OSError as error:

        logger.warning(
            (
                "document_file_delete_failed "
                "document_id=%s "
                "path=%s "
                "error=%s"
            ),
            document.id,
            file_path,
            error,
        )