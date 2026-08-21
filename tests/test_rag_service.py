import asyncio

import app.services.rag_service as rag_service
from app.services.vector_search_service import (
    VectorSearchResult,
)


def test_build_context():

    results = [
        VectorSearchResult(
            chunk_index=3,
            page_number=2,
            content=(
                "The contract lasts "
                "24 months."
            ),
            similarity=0.82,
        ),
        VectorSearchResult(
            chunk_index=4,
            page_number=3,
            content=(
                "The agreement starts "
                "on January 1."
            ),
            similarity=0.74,
        ),
    ]

    context = (
        rag_service.build_context(
            results
        )
    )

    assert "[SOURCE 1]" in context
    assert "Page: 2" in context

    assert (
        "The contract lasts "
        "24 months."
        in context
    )

    assert "[SOURCE 2]" in context
    assert "Page: 3" in context


def test_rag_uses_retrieved_context(
    monkeypatch,
):

    search_results = [
        VectorSearchResult(
            chunk_index=7,
            page_number=4,
            content=(
                "The contract lasts "
                "24 months."
            ),
            similarity=0.91,
        ),
    ]

    captured = {}

    async def fake_search(
        db,
        document_id,
        query,
        top_k,
    ):

        captured[
            "document_id"
        ] = document_id

        captured[
            "query"
        ] = query

        captured[
            "top_k"
        ] = top_k

        return search_results

    async def fake_generate(
        system_prompt,
        user_prompt,
    ):

        captured[
            "system_prompt"
        ] = system_prompt

        captured[
            "user_prompt"
        ] = user_prompt

        return (
            "Il contratto dura "
            "24 mesi."
        )

    monkeypatch.setattr(
        rag_service,
        "search_document_chunks",
        fake_search,
    )

    monkeypatch.setattr(
        rag_service,
        "generate_text",
        fake_generate,
    )

    result = asyncio.run(
        rag_service
        .answer_document_question(
            db=object(),
            document_id=5,
            question=(
                "Quanto dura "
                "il contratto?"
            ),
            top_k=3,
        )
    )

    assert (
        result.answer
        == "Il contratto dura 24 mesi."
    )

    assert len(
        result.sources
    ) == 1

    assert (
        result.sources[0]
        .page_number
        == 4
    )

    assert (
        captured["document_id"]
        == 5
    )

    assert (
        captured["top_k"]
        == 3
    )

    assert (
        "Quanto dura il contratto?"
        in captured["user_prompt"]
    )

    assert (
        "The contract lasts "
        "24 months."
        in captured["user_prompt"]
    )


def test_rag_without_results(
    monkeypatch,
):

    async def fake_search(
        db,
        document_id,
        query,
        top_k,
    ):
        return []

    async def forbidden_generate(
        system_prompt,
        user_prompt,
    ):

        raise AssertionError(
            (
                "LLM should not be "
                "called without context"
            )
        )

    monkeypatch.setattr(
        rag_service,
        "search_document_chunks",
        fake_search,
    )

    monkeypatch.setattr(
        rag_service,
        "generate_text",
        forbidden_generate,
    )

    result = asyncio.run(
        rag_service
        .answer_document_question(
            db=object(),
            document_id=5,
            question="Unknown question",
            top_k=3,
        )
    )

    assert result.sources == []

    assert (
        "No relevant information"
        in result.answer
    )