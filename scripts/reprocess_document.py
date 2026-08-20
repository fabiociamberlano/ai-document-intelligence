import asyncio
import sys

from app.db.session import (
    AsyncSessionLocal,
    engine,
)
from app.services.document_processing_service import (
    process_document,
)


async def main() -> None:

    if len(sys.argv) != 2:

        print(
            "Usage: python -m "
            "scripts.reprocess_document "
            "<document_id>"
        )

        return

    try:

        document_id = int(
            sys.argv[1]
        )

    except ValueError:

        print(
            "document_id must be "
            "an integer"
        )

        return

    try:

        async with (
            AsyncSessionLocal()
            as db
        ):

            await process_document(
                db,
                document_id,
            )

            print(
                (
                    "Document "
                    f"{document_id} "
                    "processed successfully."
                )
            )

    finally:

        await engine.dispose()


if __name__ == "__main__":

    asyncio.run(
        main()
    )