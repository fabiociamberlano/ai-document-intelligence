from pathlib import Path

from pypdf import PdfReader


def extract_pdf_text(
    file_path: Path,
) -> tuple[str, int]:

    reader = PdfReader(
        str(file_path)
    )

    pages_text: list[str] = []

    for page in reader.pages:

        text = (
            page.extract_text()
            or ""
        )

        pages_text.append(
            text.strip()
        )

    full_text = "\n\n".join(
        text
        for text in pages_text
        if text
    )

    return (
        full_text,
        len(reader.pages),
    )