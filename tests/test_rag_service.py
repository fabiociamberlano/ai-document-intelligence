from app.services.rag_service import (
    build_context,
)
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

    context = build_context(
        results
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