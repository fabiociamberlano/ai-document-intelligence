from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    Response,
    UploadFile,
    status,
)
from sqlalchemy.ext.asyncio import (
    AsyncSession,
)

from app.api.dependencies import (
    get_current_user,
)
from app.db.session import get_db
from app.exceptions import (
    DocumentTooLargeError,
    InvalidDocumentFileError,
)
from app.models.user import User
from app.schemas.document import (
    DocumentRead,
)
from app.services.document_service import (
    create_document,
    delete_document,
    get_document,
    list_documents,
)

from app.tasks.document_tasks import (
    process_document_task,
)

from app.core.config import settings

from app.services.document_processing_service import (
    process_document,
)


router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)


@router.post(
    "",
    response_model=DocumentRead,
    status_code=status.HTTP_201_CREATED,
)
async def upload_document(
    file: Annotated[
        UploadFile,
        File(
            description=(
                "PDF document to upload"
            )
        ),
    ],
    db: Annotated[
        AsyncSession,
        Depends(get_db),
    ],
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
):

    try:

        document = await create_document(
            db,
            file,
            current_user,
        )

        if settings.celery_task_always_eager:

            await process_document(
                db,
                document.id,
            )

        else:

            process_document_task.delay(
                document.id
            )

        return document

    except DocumentTooLargeError as error:

        raise HTTPException(
            status_code=(
                status
                .HTTP_413_CONTENT_TOO_LARGE
            ),
            detail=str(error),
        ) from error

    except InvalidDocumentFileError as error:

        raise HTTPException(
            status_code=(
                status.HTTP_400_BAD_REQUEST
            ),
            detail=str(error),
        ) from error


@router.get(
    "",
    response_model=list[DocumentRead],
)
async def get_documents(
    db: Annotated[
        AsyncSession,
        Depends(get_db),
    ],
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
):

    return await list_documents(
        db,
        current_user.id,
    )


@router.get(
    "/{document_id}",
    response_model=DocumentRead,
)
async def get_document_detail(
    document_id: int,
    db: Annotated[
        AsyncSession,
        Depends(get_db),
    ],
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
):

    document = await get_document(
        db,
        document_id,
        current_user.id,
    )

    if document is None:

        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
            ),
            detail="Document not found",
        )

    return document


@router.delete(
    "/{document_id}",
    status_code=(
        status.HTTP_204_NO_CONTENT
    ),
)
async def remove_document(
    document_id: int,
    db: Annotated[
        AsyncSession,
        Depends(get_db),
    ],
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
):

    document = await get_document(
        db,
        document_id,
        current_user.id,
    )

    if document is None:

        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
            ),
            detail="Document not found",
        )

    await delete_document(
        db,
        document,
    )

    return Response(
        status_code=(
            status.HTTP_204_NO_CONTENT
        )
    )