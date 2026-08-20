import asyncio

from app.services.embedding_service import (
    create_embeddings,
)
from app.services.similarity_service import (
    cosine_similarity,
)


async def main() -> None:

    sentences = [
        (
            "Il gatto sta dormendo "
            "sul divano."
        ),
        (
            "Il felino riposa "
            "sul sofà."
        ),
        (
            "PostgreSQL è un "
            "database relazionale."
        ),
    ]

    embeddings = (
        await create_embeddings(
            sentences
        )
    )

    print(
        "Number of embeddings:",
        len(embeddings),
    )

    print(
        "Embedding dimensions:",
        len(embeddings[0]),
    )

    similar_score = (
        cosine_similarity(
            embeddings[0],
            embeddings[1],
        )
    )

    different_score = (
        cosine_similarity(
            embeddings[0],
            embeddings[2],
        )
    )

    print(
        "Cat vs feline:",
        round(
            similar_score,
            4,
        ),
    )

    print(
        "Cat vs PostgreSQL:",
        round(
            different_score,
            4,
        ),
    )


if __name__ == "__main__":

    asyncio.run(
        main()
    )