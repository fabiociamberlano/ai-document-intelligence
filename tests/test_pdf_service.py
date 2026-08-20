from unittest.mock import (
    MagicMock,
    patch,
)

from app.services.pdf_service import (
    extract_pdf_text,
)


def test_extract_pdf_text():

    page1 = MagicMock()
    page1.extract_text.return_value = (
        "First page"
    )

    page2 = MagicMock()
    page2.extract_text.return_value = (
        "Second page"
    )

    reader = MagicMock()

    reader.pages = [
        page1,
        page2,
    ]

    with patch(
        "app.services.pdf_service.PdfReader",
        return_value=reader,
    ):

        text, page_count = (
            extract_pdf_text(
                "fake.pdf"
            )
        )

    assert page_count == 2

    assert "First page" in text
    assert "Second page" in text