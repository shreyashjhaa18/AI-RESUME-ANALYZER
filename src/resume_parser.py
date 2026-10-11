"""Read text from an uploaded PDF resume.

The PDF is handled completely in memory (as bytes). It is never written to
disk, and the extracted text is never printed or logged.
"""

import fitz  # PyMuPDF is imported under the name "fitz"

MAX_FILE_SIZE_MB = 5
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024
MAX_PAGES = 15
# A real resume has far more text than this. Less means the PDF is probably a scan.
MIN_TEXT_CHARACTERS = 50


class ResumeParseError(Exception):
    """Raised with a user-friendly message when a resume cannot be read."""


def validate_upload(file_name, file_size_bytes):
    """Check the file name and size before we try to open the file."""
    if not file_name or not file_name.lower().endswith(".pdf"):
        raise ResumeParseError("Only PDF files are supported. Please upload a .pdf resume.")
    if file_size_bytes == 0:
        raise ResumeParseError("The uploaded file is empty (0 bytes).")
    if file_size_bytes > MAX_FILE_SIZE_BYTES:
        raise ResumeParseError(f"The file is larger than {MAX_FILE_SIZE_MB} MB. Please upload a smaller PDF.")


def extract_text_from_pdf(pdf_bytes):
    """Return all text found in a PDF, or raise ResumeParseError with a clear reason."""
    if not pdf_bytes:
        raise ResumeParseError("The uploaded file is empty.")

    # Every real PDF starts with the characters "%PDF" near the beginning.
    if b"%PDF" not in pdf_bytes[:1024]:
        raise ResumeParseError("This file does not look like a valid PDF. It may be corrupted or renamed.")

    try:
        document = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception as error:  # PyMuPDF raises several different error types
        raise ResumeParseError("The PDF could not be opened. It may be corrupted.") from error

    try:
        if document.needs_pass:
            raise ResumeParseError("The PDF is password-protected. Please upload an unlocked copy.")
        if document.page_count > MAX_PAGES:
            raise ResumeParseError(f"The PDF has more than {MAX_PAGES} pages, which is too long for a resume.")
        page_texts = [page.get_text("text") for page in document]
    except ResumeParseError:
        raise  # our own messages are already friendly, so pass them on unchanged
    except Exception as error:
        raise ResumeParseError("Text could not be read from this PDF. It may be corrupted.") from error
    finally:
        document.close()

    text = "\n".join(page_texts).strip()
    if len(text) < MIN_TEXT_CHARACTERS:
        raise ResumeParseError(
            "No readable text was found. The PDF may be a scanned image. "
            "Export your resume as a text-based PDF from Word or Google Docs, or paste the text instead."
        )
    return text
