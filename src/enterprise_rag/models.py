
from __future__ import annotations

from dataclasses import dataclass
from datetime import date


# These fields form the document contract shared by ingestion and retrieval.
REQUIRED_METADATA_FIELDS = {
    "title",
    "source_id",
    "document_type",
    "department",
    "effective_date",
    "owner",
    "security_level",
}

ALLOWED_SECURITY_LEVELS = {"public", "internal", "confidential"}


class MetadataValidationError(ValueError):
    """Raised when a document is missing required or valid metadata."""


@dataclass(frozen=True)
class Document:
    source_path: str
    content: str
    metadata: dict[str, str]

    @property
    def source_id(self) -> str:
        return self.metadata["source_id"]

    @property
    def title(self) -> str:
        return self.metadata["title"]


@dataclass(frozen=True)
# Keep source offsets with the text so an answer can point back to its evidence.
class DocumentChunk:
    chunk_id: str
    source_id: str
    text: str
    metadata: dict[str, str]
    start_char: int
    end_char: int


@dataclass(frozen=True)
# Retrieval adds a score and position for this question to the original passage.
class RetrievedChunk:
    chunk_id: str
    source_id: str
    text: str
    metadata: dict[str, str]
    start_char: int
    end_char: int
    score: float
    rank: int


@dataclass(frozen=True)
# Keep the refusal flag separate so clients never have to parse a sentence to
# detect a refusal.
class Answer:
    text: str
    citations: list[str]
    refused: bool


def validate_metadata(metadata: dict[str, str]) -> None:
    # Report absent keys separately from keys present with empty values.
    missing_fields = sorted(REQUIRED_METADATA_FIELDS - metadata.keys())
    if missing_fields:
        raise MetadataValidationError(f"Missing metadata fields: {', '.join(missing_fields)}")

    blank_fields = sorted(field for field in REQUIRED_METADATA_FIELDS if not metadata[field].strip())
    if blank_fields:
        raise MetadataValidationError(f"Blank metadata fields: {', '.join(blank_fields)}")

    # Reject unfamiliar labels before downstream filtering relies on them.
    security_level = metadata["security_level"].strip().lower()
    if security_level not in ALLOWED_SECURITY_LEVELS:
        allowed = ", ".join(sorted(ALLOWED_SECURITY_LEVELS))
        raise MetadataValidationError(
            f"Invalid security_level '{metadata['security_level']}'. Expected one of: {allowed}"
        )

    try:
        # Check that this is a calendar date. The check alone does not determine
        # whether a policy is current.
        date.fromisoformat(metadata["effective_date"])
    except ValueError as exc:
        raise MetadataValidationError("effective_date must use YYYY-MM-DD format") from exc
