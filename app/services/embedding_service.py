import asyncio
from functools import lru_cache

import numpy as np
from sentence_transformers import (
    SentenceTransformer,
)

from app.core.config import settings


class EmbeddingModelError(Exception):
    pass


@lru_cache
def get_embedding_model(
) -> SentenceTransformer:

    model = SentenceTransformer(
        settings.embedding_model,
        device=settings.embedding_device,
    )

    dimensions = (
        model
        .get_embedding_dimension()
    )

    if (
        dimensions
        != settings.embedding_dimensions
    ):

        raise EmbeddingModelError(
            (
                "Unexpected embedding "
                f"dimensions: {dimensions}"
            )
        )

    return model


def _encode_texts(
    texts: list[str],
) -> list[list[float]]:

    model = get_embedding_model()

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        show_progress_bar=False,
    )

    return [
        embedding.astype(
            np.float32
        ).tolist()
        for embedding in embeddings
    ]


async def create_embeddings(
    texts: list[str],
) -> list[list[float]]:

    clean_texts = [
        text.strip()
        for text in texts
        if text.strip()
    ]

    if not clean_texts:
        return []

    return await asyncio.to_thread(
        _encode_texts,
        clean_texts,
    )


async def create_embedding(
    text: str,
) -> list[float]:

    embeddings = (
        await create_embeddings(
            [text]
        )
    )

    if not embeddings:

        raise ValueError(
            "Cannot embed empty text"
        )

    return embeddings[0]