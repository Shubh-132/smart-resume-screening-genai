"""
Text cleaning and lightweight regex-based extraction helpers.

These functions only extract what regex can reliably get right: email,
phone number, and a best-effort guess at the candidate's name. Everything
else (skills, experience, education) needs semantic understanding and is
handled by the GenAI service in a later phase.
"""

from __future__ import annotations

import re

EMAIL_PATTERN = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")

# Matches common phone formats: +91 98765 43210, (123) 456-7890, 123-456-7890, etc.
PHONE_PATTERN = re.compile(
    r"(?:\+?\d{1,3}[\s-]?)?"          # optional country code
    r"(?:\(\d{2,4}\)[\s-]?)?"          # optional area code in parens
    r"\d{3,5}[\s-]?\d{3,5}(?:[\s-]?\d{2,4})?"
)

NOT_SPECIFIED = "Not specified"


def clean_text(raw_text: str) -> str:
    """Normalize whitespace and strip control characters from extracted text."""
    if not raw_text:
        return ""
    text = raw_text.replace("\x00", "")
    # Collapse 3+ blank lines down to a single blank line
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Collapse runs of spaces/tabs
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text.strip()


def extract_email(text: str) -> str:
    match = EMAIL_PATTERN.search(text)
    return match.group(0) if match else NOT_SPECIFIED


def extract_phone(text: str) -> str:
    for candidate in PHONE_PATTERN.findall(text):
        digits_only = re.sub(r"\D", "", candidate)
        # A real phone number has at least 7 digits; this filters out
        # incidental number sequences (dates, zip codes, bullet numbers).
        if len(digits_only) >= 7:
            return candidate.strip()
    return NOT_SPECIFIED


def guess_name(text: str) -> str:
    """
    Best-effort guess: resumes conventionally put the candidate's name as
    the first non-empty line. This is a heuristic, not a guarantee — it is
    corrected/verified by the GenAI extraction step in Phase 4.
    """
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        # Skip lines that are clearly not a name (contain email/phone/URLs)
        if EMAIL_PATTERN.search(stripped) or "@" in stripped:
            continue
        if re.search(r"\d{4,}", stripped):
            continue
        if len(stripped) > 60:
            continue
        return stripped
    return NOT_SPECIFIED
