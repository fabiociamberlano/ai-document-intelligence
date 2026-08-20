from functools import lru_cache

from transformers import (
    AutoTokenizer,
    PreTrainedTokenizerBase,
)

from app.core.config import settings


@lru_cache
def get_tokenizer(
) -> PreTrainedTokenizerBase:

    return AutoTokenizer.from_pretrained(
        settings.embedding_model
    )


def chunk_text(
    text: str,
    chunk_size: int | None = None,
    overlap: int | None = None,
) -> list[str]:

    if not text.strip():
        return []

    chunk_size = (
        chunk_size
        or settings.chunk_size_tokens
    )

    overlap = (
        overlap
        if overlap is not None
        else settings
        .chunk_overlap_tokens
    )

    if chunk_size <= 0:

        raise ValueError(
            "chunk_size must be positive"
        )

    if overlap < 0:

        raise ValueError(
            "overlap cannot be negative"
        )

    if overlap >= chunk_size:

        raise ValueError(
            (
                "overlap must be smaller "
                "than chunk_size"
            )
        )

    tokenizer = get_tokenizer()

    tokens = tokenizer.encode(
        text,
        add_special_tokens=False,
    )

    chunks: list[str] = []

    step = (
        chunk_size
        - overlap
    )

    for start in range(
        0,
        len(tokens),
        step,
    ):

        end = (
            start
            + chunk_size
        )

        chunk_tokens = tokens[
            start:end
        ]

        chunk = tokenizer.decode(
            chunk_tokens,
            skip_special_tokens=True,
        ).strip()

        if chunk:

            chunks.append(
                chunk
            )

        if end >= len(tokens):
            break

    return chunks