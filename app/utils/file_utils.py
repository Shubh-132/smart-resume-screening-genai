"""
File validation and IO helpers shared across the parsing pipeline.

Kept deliberately dependency-light and free of any GenAI/LLM calls so it can
be unit tested in isolation (see tests/test_parser.py).
"""

from __future__ import annotations

from pathlib import Path

ALLOWED_RESUME_EXTENSIONS = {".pdf", ".docx"}
MAX_FILE_SIZE_MB = 10


class UnsupportedFileTypeError(Exception):
    """Raised when a file extension isn't one we know how to parse."""


class FileTooLargeError(Exception):
    """Raised when a file exceeds MAX_FILE_SIZE_MB."""


class EmptyFileError(Exception):
    """Raised when a file has no readable content at all."""


def validate_file(file_path: Path, max_size_mb: int = MAX_FILE_SIZE_MB) -> None:
    """
    Validate a resume file before attempting to parse it.

    Raises:
        FileNotFoundError: path does not exist.
        UnsupportedFileTypeError: extension is not .pdf or .docx.
        FileTooLargeError: file exceeds the configured size limit.
        EmptyFileError: file is zero bytes.
    """
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    extension = file_path.suffix.lower()
    if extension not in ALLOWED_RESUME_EXTENSIONS:
        raise UnsupportedFileTypeError(
            f"Unsupported file type '{extension}'. "
            f"Allowed types: {sorted(ALLOWED_RESUME_EXTENSIONS)}"
        )

    size_bytes = file_path.stat().st_size
    if size_bytes == 0:
        raise EmptyFileError(f"File is empty: {file_path}")

    max_bytes = max_size_mb * 1024 * 1024
    if size_bytes > max_bytes:
        raise FileTooLargeError(
            f"File size {size_bytes / (1024 * 1024):.2f}MB exceeds "
            f"the {max_size_mb}MB limit: {file_path}"
        )


def get_file_extension(file_path: Path) -> str:
    return file_path.suffix.lower().lstrip(".")
