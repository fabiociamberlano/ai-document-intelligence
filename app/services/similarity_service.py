import numpy as np


def cosine_similarity(
    first: list[float],
    second: list[float],
) -> float:

    first_vector = np.asarray(
        first,
        dtype=np.float32,
    )

    second_vector = np.asarray(
        second,
        dtype=np.float32,
    )

    if (
        first_vector.shape
        != second_vector.shape
    ):

        raise ValueError(
            (
                "Vectors must have "
                "the same dimensions"
            )
        )

    first_norm = np.linalg.norm(
        first_vector
    )

    second_norm = np.linalg.norm(
        second_vector
    )

    if (
        first_norm == 0
        or second_norm == 0
    ):

        raise ValueError(
            "Cannot compare zero vectors"
        )

    similarity = (
        np.dot(
            first_vector,
            second_vector,
        )
        /
        (
            first_norm
            * second_norm
        )
    )

    return float(
        similarity
    )


def rank_embeddings(
    query_embedding: list[float],
    embeddings: list[list[float]],
    top_k: int = 3,
) -> list[
    tuple[int, float]
]:

    scores = [
        (
            index,
            cosine_similarity(
                query_embedding,
                embedding,
            ),
        )
        for index, embedding
        in enumerate(embeddings)
    ]

    scores.sort(
        key=lambda item: item[1],
        reverse=True,
    )

    return scores[:top_k]