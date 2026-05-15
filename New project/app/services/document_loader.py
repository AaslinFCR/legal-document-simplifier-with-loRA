from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader


def extract_text_from_upload(filename: str, content: bytes) -> str:
    suffix = Path(filename).suffix.lower()

    if suffix == ".pdf":
        return extract_pdf_text(content)

    if suffix in {".txt", ".md"}:
        return content.decode("utf-8", errors="ignore")

    raise ValueError("Only .txt, .md, and .pdf files are supported.")


def extract_pdf_text(content: bytes) -> str:
    import io

    reader = PdfReader(io.BytesIO(content))
    pages = [page.extract_text() or "" for page in reader.pages]
    text = "\n".join(pages).strip()
    if not text:
        raise ValueError("No selectable text was found in the PDF.")
    return text
