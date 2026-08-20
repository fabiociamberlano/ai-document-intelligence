from pathlib import Path

from pypdf import PdfReader


def extract_pdf_pages(
    file_path: Path,
) -> list[str]:

    reader = PdfReader(
        str(file_path)
    )

    pages: list[str] = []

    for page in reader.pages:

        text = (
            page.extract_text()
            or ""
        )

        pages.append(
            text.strip()
        )

    return pages


def extract_pdf_text(
    file_path: Path,
) -> tuple[str, int]:

    pages = extract_pdf_pages(
        file_path
    )

    full_text = "\n\n".join(
        text
        for text in pages
        if text
    )

    return (
        full_text,
        len(pages),
    )