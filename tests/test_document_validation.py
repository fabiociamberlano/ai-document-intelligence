import pytest

from app.exceptions import (
    InvalidDocumentFileError,
)
from app.services.document_service import (
    normalize_filename,
    validate_pdf_filename,
    validate_pdf_header,
)


def test_normalize_filename():

    filename = normalize_filename(
        r"C:\fakepath\contract.pdf"
    )

    assert filename == "contract.pdf"


def test_pdf_filename_is_valid():

    validate_pdf_filename(
        "contract.PDF"
    )


def test_non_pdf_filename_is_rejected():

    with pytest.raises(
        InvalidDocumentFileError
    ):
        validate_pdf_filename(
            "contract.txt"
        )


def test_valid_pdf_header():

    validate_pdf_header(
        b"%PDF-1.7 example"
    )


def test_invalid_pdf_header_is_rejected():

    with pytest.raises(
        InvalidDocumentFileError
    ):
        validate_pdf_header(
            b"not a pdf"
        )