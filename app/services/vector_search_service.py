from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.ext.asyncio import (
    AsyncSession,
)

from app.models.document_chunk import (
    DocumentChunk,
)
from app.services.embedding_service import (
    create_embedding,
)


@dataclass
class VectorSearchResult:
    chunk_index: int
    page_number: int | None
    content: str
    similarity: float


async def search_document_chunks(
    db: AsyncSession,
    document_id: int,
    query: str,
    top_k: int = 3,
) -> list[VectorSearchResult]:

    query_embedding = (
        await create_embedding(
            query
        )
    )

    distance = (
        DocumentChunk
        .embedding
        .cosine_distance(
            query_embedding
        )
        .label("distance")
    )

    statement = (
        select(
            DocumentChunk,
            distance,
        )
        .where(
            DocumentChunk.document_id
            == document_id
        )
        .order_by(
            distance
        )
        .limit(
            top_k
        )
    )

    result = await db.execute(
        statement
    )

    rows = result.all()

    search_results: list[
        VectorSearchResult
    ] = []

    for (
        chunk,
        cosine_distance,
    ) in rows:

        similarity = (
            1.0
            - float(
                cosine_distance
            )
        )

        search_results.append(
            VectorSearchResult(
                chunk_index=(
                    chunk.chunk_index
                ),
                page_number=(
                    chunk.page_number
                ),
                content=(
                    chunk.content
                ),
                similarity=(
                    similarity
                ),
            )
        )

    return search_results