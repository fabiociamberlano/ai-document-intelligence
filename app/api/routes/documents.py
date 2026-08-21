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
from app.core.config import settings
from app.db.session import get_db
from app.exceptions import (
    DocumentTooLargeError,
    InvalidDocumentFileError,
)
from app.models.document_status import (
    DocumentStatus,
)
from app.models.user import User
from app.schemas.document import (
    DocumentAskRequest,
    DocumentAskResponse,
    DocumentRead,
    DocumentSearchRequest,
    DocumentSearchResponse,
)
from app.services.document_processing_service import (
    process_document,
)
from app.services.document_service import (
    create_document,
    delete_document,
    get_document,
    list_documents,
)
from app.services.rag_service import (
    answer_document_question,
)
from app.services.vector_search_service import (
    search_document_chunks,
)
from app.tasks.document_tasks import (
    process_document_task,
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
    file: UploadFile = File(...),
    db: AsyncSession = Depends(
        get_db
    ),
    current_user: User = Depends(
        get_current_user
    ),
) -> DocumentRead:

    try:

        document = (
            await create_document(
                db,
                file,
                current_user,
            )
        )

    except DocumentTooLargeError as error:

        raise HTTPException(
            status_code=(
                status.HTTP_413_CONTENT_TOO_LARGE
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


@router.get(
    "",
    response_model=list[DocumentRead],
)
async def get_documents(
    db: AsyncSession = Depends(
        get_db
    ),
    current_user: User = Depends(
        get_current_user
    ),
) -> list[DocumentRead]:

    return await list_documents(
        db,
        current_user.id,
    )


@router.post(
    "/{document_id}/search",
    response_model=(
        DocumentSearchResponse
    ),
)
async def search_document(
    document_id: int,
    data: DocumentSearchRequest,
    db: AsyncSession = Depends(
        get_db
    ),
    current_user: User = Depends(
        get_current_user
    ),
) -> DocumentSearchResponse:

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

    if (
        document.status
        != DocumentStatus.READY.value
    ):

        raise HTTPException(
            status_code=(
                status.HTTP_409_CONFLICT
            ),
            detail=(
                "Document is not ready "
                "for semantic search"
            ),
        )

    results = (
        await search_document_chunks(
            db=db,
            document_id=document.id,
            query=data.query,
            top_k=data.top_k,
        )
    )

    return DocumentSearchResponse(
        document_id=document.id,
        query=data.query,
        results=[
            {
                "chunk_index": (
                    result.chunk_index
                ),
                "page_number": (
                    result.page_number
                ),
                "content": (
                    result.content
                ),
                "similarity": (
                    result.similarity
                ),
            }
            for result in results
        ],
    )


@router.post(
    "/{document_id}/ask",
    response_model=(
        DocumentAskResponse
    ),
)
async def ask_document(
    document_id: int,
    data: DocumentAskRequest,
    db: AsyncSession = Depends(
        get_db
    ),
    current_user: User = Depends(
        get_current_user
    ),
) -> DocumentAskResponse:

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

    if (
        document.status
        != DocumentStatus.READY.value
    ):

        raise HTTPException(
            status_code=(
                status.HTTP_409_CONFLICT
            ),
            detail=(
                "Document is not ready "
                "for question answering"
            ),
        )

    rag_answer = (
        await answer_document_question(
            db=db,
            document_id=document.id,
            question=data.question,
            top_k=data.top_k,
        )
    )

    return DocumentAskResponse(
        document_id=document.id,
        question=data.question,
        answer=rag_answer.answer,
        sources=[
            {
                "chunk_index": (
                    source.chunk_index
                ),
                "page_number": (
                    source.page_number
                ),
                "content": (
                    source.content
                ),
                "similarity": (
                    source.similarity
                ),
            }
            for source
            in rag_answer.sources
        ],
    )


@router.get(
    "/{document_id}",
    response_model=DocumentRead,
)
async def get_document_by_id(
    document_id: int,
    db: AsyncSession = Depends(
        get_db
    ),
    current_user: User = Depends(
        get_current_user
    ),
) -> DocumentRead:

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
    db: AsyncSession = Depends(
        get_db
    ),
    current_user: User = Depends(
        get_current_user
    ),
) -> Response:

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