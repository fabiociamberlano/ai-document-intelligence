import pytest

from app.services.similarity_service import (
    cosine_similarity,
    rank_embeddings,
)


def test_same_direction_vectors():

    similarity = cosine_similarity(
        [1.0, 0.0],
        [1.0, 0.0],
    )

    assert similarity == pytest.approx(
        1.0
    )


def test_orthogonal_vectors():

    similarity = cosine_similarity(
        [1.0, 0.0],
        [0.0, 1.0],
    )

    assert similarity == pytest.approx(
        0.0
    )


def test_rank_embeddings():

    query = [
        1.0,
        0.0,
    ]

    embeddings = [
        [0.0, 1.0],
        [1.0, 0.0],
        [0.8, 0.2],
    ]

    results = rank_embeddings(
        query,
        embeddings,
        top_k=2,
    )

    assert results[0][0] == 1
    assert results[1][0] == 2