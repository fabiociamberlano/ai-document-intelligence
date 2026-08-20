import pytest

from app.services.chunking_service import (
    chunk_text,
)


def test_empty_text_returns_no_chunks():

    assert chunk_text("") == []


def test_short_text_creates_one_chunk():

    chunks = chunk_text(
        "Questo è un documento breve.",
        chunk_size=100,
        overlap=20,
    )

    assert len(chunks) == 1


def test_long_text_creates_multiple_chunks():

    text = (
        "Questo è un esempio. "
        * 300
    )

    chunks = chunk_text(
        text,
        chunk_size=50,
        overlap=10,
    )

    assert len(chunks) > 1


def test_invalid_overlap():

    with pytest.raises(
        ValueError
    ):

        chunk_text(
            "testo",
            chunk_size=100,
            overlap=100,
        )