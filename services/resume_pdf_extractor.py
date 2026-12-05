from io import BytesIO

from pypdf import PdfReader
from pypdf.errors import PdfReadError


def extract_pdf_pages(pdf_bytes):
    """Extract selectable text from each page of a resume PDF."""
    try:
        reader = PdfReader(BytesIO(pdf_bytes))
    except (PdfReadError, OSError, ValueError) as error:
        raise ValueError("The uploaded file is not a readable PDF.") from error

    if reader.is_encrypted:
        raise ValueError("Password-protected PDFs are not supported.")

    pages = []
    for page_number, page in enumerate(reader.pages, start=1):
        try:
            text = page.extract_text() or ""
        except (PdfReadError, ValueError) as error:
            raise ValueError(
                f"Could not extract text from PDF page {page_number}."
            ) from error

        pages.append({"page": page_number, "text": text})

    if not pages:
        raise ValueError("The uploaded PDF does not contain any pages.")

    if not any(page["text"].strip() for page in pages):
        raise ValueError(
            "No selectable text was found in the PDF. "
            "Scanned resumes are not supported."
        )

    return pages
