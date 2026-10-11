import fitz
import pytest

from src.resume_parser import MAX_FILE_SIZE_BYTES, ResumeParseError, extract_text_from_pdf, validate_upload


def make_pdf(text=None):
    """Create a small PDF in memory. text=None makes a blank page (like a scan)."""
    document = fitz.open()
    page = document.new_page()
    if text:
        page.insert_text((72, 72), text)
    data = document.tobytes()
    document.close()
    return data


def test_extracts_text_from_valid_pdf():
    text = extract_text_from_pdf(make_pdf("Python developer with SQL and pandas experience and projects."))
    assert "Python developer" in text


def test_blank_pdf_is_reported_as_unreadable():
    with pytest.raises(ResumeParseError, match="No readable text"):
        extract_text_from_pdf(make_pdf())


def test_random_bytes_are_rejected():
    with pytest.raises(ResumeParseError):
        extract_text_from_pdf(b"this is not a pdf at all")


def test_corrupted_pdf_is_rejected():
    with pytest.raises(ResumeParseError):
        extract_text_from_pdf(b"%PDF-1.4 corrupted content without structure")


def test_empty_bytes_are_rejected():
    with pytest.raises(ResumeParseError):
        extract_text_from_pdf(b"")


def test_validate_upload_rejects_wrong_extension():
    with pytest.raises(ResumeParseError, match="PDF"):
        validate_upload("resume.docx", 1000)


def test_validate_upload_rejects_empty_and_large_files():
    with pytest.raises(ResumeParseError):
        validate_upload("resume.pdf", 0)
    with pytest.raises(ResumeParseError, match="larger"):
        validate_upload("resume.pdf", MAX_FILE_SIZE_BYTES + 1)


def test_validate_upload_accepts_normal_file():
    validate_upload("My Resume.PDF", 200_000)  # should not raise
