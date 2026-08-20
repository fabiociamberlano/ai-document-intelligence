import asyncio
import sys

from sqlalchemy import select

from app.db.session import (
    AsyncSessionLocal,
    engine,
)
from app.models.document import Document
from app.models.document_status import (
    DocumentStatus,
)
from app.services.chunking_service import (
    chunk_text,
)
from app.services.embedding_service import (
    create_embedding,
    create_embeddings,
)
from app.services.similarity_service import (
    rank_embeddings,
)


async def main() -> None:

    if len(sys.argv) < 3:

        print(
            "Usage: python -m "
            "scripts.semantic_demo "
            "<document_id> "
            "\"your question\""
        )

        return

    try:
        document_id = int(
            sys.argv[1]
        )

    except ValueError:

        print(
            "document_id must be "
            "an integer."
        )

        return

    query = " ".join(
        sys.argv[2:]
    ).strip()

    if not query:

        print(
            "Question cannot be empty."
        )

        return

    try:

        async with (
            AsyncSessionLocal()
            as db
        ):

            result = await db.execute(
                select(Document)
                .where(
                    Document.id
                    == document_id,

                    Document.status
                    == DocumentStatus
                    .READY
                    .value,

                    Document.extracted_text
                    .is_not(None),
                )
            )

            document = (
                result
                .scalar_one_or_none()
            )

            if document is None:

                print(
                    (
                        "No READY document "
                        "found with id "
                        f"{document_id}."
                    )
                )

                return

            chunks = chunk_text(
                document.extracted_text
            )

            if not chunks:

                print(
                    "The document contains "
                    "no searchable text."
                )

                return

            print(
                (
                    "\nDocument: "
                    f"{document.filename}"
                )
            )

            print(
                (
                    "Document ID: "
                    f"{document.id}"
                )
            )

            print(
                (
                    "Chunks: "
                    f"{len(chunks)}"
                )
            )

            print(
                "\nCreating local "
                "embeddings..."
            )

            chunk_embeddings = (
                await create_embeddings(
                    chunks
                )
            )

            query_embedding = (
                await create_embedding(
                    query
                )
            )

            results = rank_embeddings(
                query_embedding,
                chunk_embeddings,
                top_k=3,
            )

            print(
                (
                    "\nQuestion: "
                    f"{query}\n"
                )
            )

            for position, (
                chunk_index,
                score,
            ) in enumerate(
                results,
                start=1,
            ):

                chunk = chunks[
                    chunk_index
                ]

                print(
                    (
                        f"--- Result "
                        f"{position} ---"
                    )
                )

                print(
                    (
                        "Chunk index: "
                        f"{chunk_index}"
                    )
                )

                print(
                    (
                        "Similarity: "
                        f"{score:.4f}"
                    )
                )

                print()

                print(
                    chunk[:700]
                )

                print()

    finally:

        await engine.dispose()


if __name__ == "__main__":

    asyncio.run(
        main()
    )