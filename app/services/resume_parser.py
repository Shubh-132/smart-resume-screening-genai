"""
Resume Parser Service (Phase 2).

Responsibility: turn a PDF or DOCX resume file into clean raw text plus
best-effort contact info. Does NOT attempt to extract skills, experience,
education, or projects — that requires semantic understanding and is handled
by the GenAI-powered extraction service in Phase 4.

Design principle: never invent information. If something can't be reliably
found, it is set to "Not specified" rather than guessed.
"""

from __future__ import annotations

import logging
from pathlib import Path

from pypdf import PdfReader
from docx import Document

from app.models.candidate import ContactInfo, ParsedResume, SourceFileType
from app.utils.file_utils import validate_file, get_file_extension
from app.utils.text_utils import clean_text, extract_email, extract_phone, guess_name

logger = logging.getLogger(__name__)


class ResumeParsingError(Exception):
    """Raised when a resume file cannot be parsed (corrupted, unreadable, etc.)."""


def _extract_text_from_pdf(file_path: Path) -> tuple[str, int]:
    """Returns (raw_text, page_count)."""
    try:
        reader = PdfReader(str(file_path))
    except Exception as exc:  # pypdf raises various exceptions for corrupt files
        raise ResumeParsingError(f"Could not open PDF '{file_path.name}': {exc}") from exc

    if reader.is_encrypted:
        try:
            reader.decrypt("")  # try an empty password before giving up
        except Exception as exc:
            raise ResumeParsingError(
                f"PDF '{file_path.name}' is password-protected and could not be read."
            ) from exc

    pages_text = []
    for page in reader.pages:
        try:
            pages_text.append(page.extract_text() or "")
        except Exception as exc:
            logger.warning("Failed to extract text from a page in %s: %s", file_path.name, exc)
            pages_text.append("")

    return "\n".join(pages_text), len(reader.pages)


def _extract_text_from_docx(file_path: Path) -> tuple[str, int]:
    """Returns (raw_text, paragraph_count)."""
    try:
        document = Document(str(file_path))
    except Exception as exc:
        raise ResumeParsingError(f"Could not open DOCX '{file_path.name}': {exc}") from exc

    paragraphs = [p.text for p in document.paragraphs]

    # Resumes often put content in tables (e.g. skills grids) — capture those too.
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    paragraphs.append(cell.text)

    return "\n".join(paragraphs), len(paragraphs)


def parse_resume(file_path: str | Path) -> ParsedResume:
    """
    Parse a single resume file into a ParsedResume object.

    Raises:
        FileNotFoundError, UnsupportedFileTypeError, FileTooLargeError,
        EmptyFileError: from validate_file().
        ResumeParsingError: if the file is corrupted or unreadable.
    """
    file_path = Path(file_path)
    validate_file(file_path)

    extension = get_file_extension(file_path)
    warnings: list[str] = []

    if extension == "pdf":
        raw_text, unit_count = _extract_text_from_pdf(file_path)
        file_type = SourceFileType.PDF
    elif extension == "docx":
        raw_text, unit_count = _extract_text_from_docx(file_path)
        file_type = SourceFileType.DOCX
    else:
        # validate_file() already guards this, but keep it explicit for mypy/readers.
        raise ResumeParsingError(f"Unhandled file extension: {extension}")

    cleaned = clean_text(raw_text)

    if not cleaned:
        warnings.append(
            "No extractable text found. The file may be a scanned image "
            "without OCR, or contain only non-text elements."
        )

    contact = ContactInfo(
        name=guess_name(cleaned) if cleaned else "Not specified",
        email=extract_email(cleaned) if cleaned else "Not specified",
        phone=extract_phone(cleaned) if cleaned else "Not specified",
        location="Not specified",  # location extraction needs semantic context; Phase 4
    )

    return ParsedResume(
        source_filename=file_path.name,
        source_file_type=file_type,
        contact=contact,
        raw_text=cleaned,
        character_count=len(cleaned),
        page_or_paragraph_count=unit_count,
        warnings=warnings,
    )


def parse_resumes_batch(file_paths: list[str | Path]) -> tuple[list[ParsedResume], list[dict]]:
    """
    Parse multiple resumes, isolating failures so one bad file doesn't
    block the rest of the batch (spec requirement: handle up to 10-20
    resumes with inconsistent formats without failing the whole batch).

    Returns:
        (successfully_parsed, failures) where failures is a list of
        {"filename": str, "error": str} dicts.
    """
    parsed: list[ParsedResume] = []
    failures: list[dict] = []

    for file_path in file_paths:
        path_obj = Path(file_path)
        try:
            parsed.append(parse_resume(path_obj))
        except Exception as exc:
            logger.error("Failed to parse %s: %s", path_obj.name, exc)
            failures.append({"filename": path_obj.name, "error": str(exc)})

    return parsed, failures
