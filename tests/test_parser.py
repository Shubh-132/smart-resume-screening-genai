"""
Tests for the Phase 2 resume parser.

Run with: pytest tests/test_parser.py -v
No API keys or network calls needed — this phase is pure rule-based parsing.
"""

from pathlib import Path

import pytest
from docx import Document

from app.services.resume_parser import (
    parse_resume,
    parse_resumes_batch,
    ResumeParsingError,
)
from app.utils.file_utils import (
    validate_file,
    UnsupportedFileTypeError,
    EmptyFileError,
)
from app.utils.text_utils import extract_email, extract_phone, clean_text

SAMPLES_DIR = Path(__file__).resolve().parent.parent / "data" / "sample_resumes"


# ---------- text_utils ----------

def test_extract_email_found():
    assert extract_email("Contact me at rahul@example.com please") == "rahul@example.com"


def test_extract_email_not_found():
    assert extract_email("No contact info here") == "Not specified"


def test_extract_phone_found():
    assert extract_phone("Call me: +91 98765 43210") != "Not specified"


def test_extract_phone_ignores_short_numbers():
    # A 4-digit number (e.g. a year) should not be mistaken for a phone number
    assert extract_phone("Graduated in 2022") == "Not specified"


def test_clean_text_collapses_whitespace():
    messy = "Line one\n\n\n\nLine two   with   spaces"
    cleaned = clean_text(messy)
    assert "\n\n\n" not in cleaned
    assert "   " not in cleaned


# ---------- file_utils ----------

def test_validate_file_rejects_unsupported_extension(tmp_path):
    bad_file = tmp_path / "resume.txt"
    bad_file.write_text("hello")
    with pytest.raises(UnsupportedFileTypeError):
        validate_file(bad_file)


def test_validate_file_rejects_empty_file(tmp_path):
    empty_file = tmp_path / "resume.docx"
    empty_file.touch()
    with pytest.raises(EmptyFileError):
        validate_file(empty_file)


def test_validate_file_rejects_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        validate_file(tmp_path / "does_not_exist.pdf")


# ---------- resume_parser: full resume ----------

def test_parse_complete_docx_resume():
    result = parse_resume(SAMPLES_DIR / "rahul_sharma.docx")

    assert result.source_filename == "rahul_sharma.docx"
    assert result.contact.name == "Rahul Sharma"
    assert result.contact.email == "rahul@example.com"
    assert result.contact.phone != "Not specified"
    assert "Spring Boot" in result.raw_text
    assert result.character_count > 0
    assert result.warnings == []


# ---------- resume_parser: resume with missing sections ----------

def test_parse_minimal_docx_resume_does_not_invent_data():
    result = parse_resume(SAMPLES_DIR / "priya_singh_minimal.docx")

    # Email/phone genuinely aren't in this file — must be "Not specified",
    # never fabricated.
    assert result.contact.email == "Not specified"
    assert result.contact.phone == "Not specified"
    assert "Python" in result.raw_text


# ---------- batch parsing ----------

def test_parse_batch_isolates_failures(tmp_path):
    good_file = SAMPLES_DIR / "rahul_sharma.docx"
    bad_file = tmp_path / "corrupted.pdf"
    bad_file.write_bytes(b"this is not a real pdf")

    parsed, failures = parse_resumes_batch([good_file, bad_file])

    assert len(parsed) == 1
    assert len(failures) == 1
    assert failures[0]["filename"] == "corrupted.pdf"


def test_parse_resume_raises_on_corrupted_pdf(tmp_path):
    bad_pdf = tmp_path / "corrupted.pdf"
    bad_pdf.write_bytes(b"%PDF-1.4 not actually valid content")
    with pytest.raises(ResumeParsingError):
        parse_resume(bad_pdf)
