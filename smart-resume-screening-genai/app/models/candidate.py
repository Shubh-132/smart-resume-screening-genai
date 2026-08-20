"""
Pydantic models representing resume data at various stages of the pipeline.

Phase 2 only populates `ParsedResume` (raw text + contact info extracted via
rules/regex). Structured fields like skills, education, and experience are
filled in during Phase 4 (Candidate Information Extraction), which uses the
GenAI service on top of this raw text.
"""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, Field

NOT_SPECIFIED = "Not specified"


class SourceFileType(str, Enum):
    PDF = "pdf"
    DOCX = "docx"


class ContactInfo(BaseModel):
    """Contact details extracted via regex. Reliable enough to not need an LLM."""

    name: str = Field(default=NOT_SPECIFIED)
    email: str = Field(default=NOT_SPECIFIED)
    phone: str = Field(default=NOT_SPECIFIED)
    location: str = Field(default=NOT_SPECIFIED)


class ParsedResume(BaseModel):
    """
    Output of the Phase 2 resume parser.

    `raw_text` is the full cleaned text extracted from the document — this is
    what later phases (JD matching, embeddings, GenAI extraction) will operate
    on. `contact` holds the handful of fields regex can extract reliably.
    """

    source_filename: str
    source_file_type: SourceFileType
    contact: ContactInfo
    raw_text: str
    character_count: int
    page_or_paragraph_count: int
    parsed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    warnings: list[str] = Field(default_factory=list)
