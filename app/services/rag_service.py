from dataclasses import dataclass

from sqlalchemy.ext.asyncio import (
    AsyncSession,
)

from app.core.config import settings
from app.services.llm_service import (
    generate_text,
)
from app.services.vector_search_service import (
    VectorSearchResult,
    search_document_chunks,
)


@dataclass
class RagSource:
    chunk_index: int
    page_number: int | None
    content: str
    similarity: float


@dataclass
class RagAnswer:
    answer: str
    sources: list[RagSource]


def build_context(
    results: list[VectorSearchResult],
) -> str:

    context_parts: list[str] = []

    for index, result in enumerate(
        results,
        start=1,
    ):

        page = (
            str(result.page_number)
            if result.page_number is not None
            else "unknown"
        )

        context_parts.append(
            (
                f"[SOURCE {index}]\n"
                f"Page: {page}\n"
                f"Chunk: {result.chunk_index}\n"
                f"Content:\n"
                f"{result.content}"
            )
        )

    return "\n\n".join(
        context_parts
    )


async def answer_document_question(
    db: AsyncSession,
    document_id: int,
    question: str,
    top_k: int | None = None,
) -> RagAnswer:

    effective_top_k = (
        top_k
        if top_k is not None
        else settings.rag_top_k
    )

    search_results = (
        await search_document_chunks(
            db=db,
            document_id=document_id,
            query=question,
            top_k=effective_top_k,
        )
    )

    if not search_results:

        return RagAnswer(
            answer=(
                "No relevant information "
                "was found in the document."
            ),
            sources=[],
        )

    context = build_context(
        search_results
    )

    system_prompt = (
        "You are a document question-answering assistant. "
        "You must answer using ONLY the information contained "
        "in the provided context. "
        "Do not use outside knowledge. "
        "If the context does not contain enough information, "
        "say that the information is not available in the document. "
        "\n\n"
        "LANGUAGE RULE: "
        "You MUST answer in the SAME LANGUAGE used by the user "
        "in the QUESTION. "
        "The language of the source document does NOT determine "
        "the language of your answer. "
        "If the question is in Italian, answer ONLY in Italian. "
        "If the question is in English, answer ONLY in English. "
        "Do not switch to the language used in the context."
    )

    user_prompt = (
        f"QUESTION:\n"
        f"{question}\n\n"
        f"CONTEXT:\n"
        f"{context}\n\n"
        f"IMPORTANT: Answer in the same language "
        f"as this question:\n"
        f"{question}"
    )

    answer = await generate_text(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
    )

    sources = [
        RagSource(
            chunk_index=result.chunk_index,
            page_number=result.page_number,
            content=result.content,
            similarity=result.similarity,
        )
        for result in search_results
    ]

    return RagAnswer(
        answer=answer,
        sources=sources,
    )