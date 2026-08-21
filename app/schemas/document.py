from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)

from app.models.document_status import (
    DocumentStatus,
)


class DocumentRead(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: int
    filename: str
    content_type: str
    size_bytes: int
    status: DocumentStatus
    error_message: str | None
    page_count: int | None
    created_at: datetime
    updated_at: datetime
    processed_at: datetime | None


class DocumentSearchRequest(
    BaseModel
):

    query: str = Field(
        min_length=1,
        max_length=1000,
    )

    top_k: int = Field(
        default=3,
        ge=1,
        le=10,
    )


class DocumentSearchResultRead(
    BaseModel
):

    chunk_index: int
    page_number: int | None
    content: str
    similarity: float


class DocumentSearchResponse(
    BaseModel
):

    document_id: int
    query: str

    results: list[
        DocumentSearchResultRead
    ]


class DocumentAskRequest(
    BaseModel
):

    question: str = Field(
        min_length=1,
        max_length=1000,
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=10,
    )


class DocumentSourceRead(
    BaseModel
):

    chunk_index: int
    page_number: int | None
    content: str
    similarity: float


class DocumentAskResponse(
    BaseModel
):

    document_id: int
    question: str
    answer: str

    sources: list[
        DocumentSourceRead
    ]