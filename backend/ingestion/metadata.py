"""
metadata.py
-----------
Extracts document-level and chunk-level metadata from already-extracted page text.
Uses spaCy NER for entities (organizations, persons, locations) and regex for
dates and geographic coordinates that spaCy may miss.

Does NOT re-open the PDF — it receives the pages list produced by pdf_extractor.py.
"""

import re
import logging
from functools import lru_cache

import spacy

from backend.database.schemas import ExtractedEntities

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def _load_nlp():
    """Load the spaCy model once and cache it."""
    try:
        return spacy.load("en_core_web_sm")
    except OSError:
        logger.warning(
            "spaCy model 'en_core_web_sm' not found. "
            "Run: python -m spacy download en_core_web_sm"
        )
        return None


# ---------------------------------------------------------------------------
# Regex patterns
# ---------------------------------------------------------------------------

_DATE_PATTERNS = [
    r"\b\d{4}-\d{2}-\d{2}\b",                                          # 2024-05-12
    r"\b\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\w*\s+\d{4}\b",  # 12 June 2024
    r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\w*\s+\d{4}\b",             # June 2024
    r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}\b",  # January 1, 2024
]

_COORD_PATTERN = re.compile(
    r"\d{1,3}(?:\.\d+)?\s*°?\s*[NS],?\s*\d{1,3}(?:\.\d+)?\s*°?\s*[EW]",
    re.IGNORECASE,
)


def _extract_dates_regex(text: str) -> list[str]:
    found = []
    for pattern in _DATE_PATTERNS:
        found.extend(re.findall(pattern, text, flags=re.IGNORECASE))
    return list(dict.fromkeys(found))  # deduplicate, preserve order


def _extract_coords_regex(text: str) -> list[str]:
    return _COORD_PATTERN.findall(text)


# Public API:

def extract_entities_from_text(text: str) -> ExtractedEntities:
    """
    Run spaCy NER + regex on a single piece of text.
    Returns an ExtractedEntities object.
    Used for both per-document and per-chunk extraction.
    """
    dates: set[str] = set(_extract_dates_regex(text))
    locations: set[str] = set(_extract_coords_regex(text))
    organizations: set[str] = set()
    persons: set[str] = set()

    nlp = _load_nlp()
    if nlp is not None:
        doc = nlp(text[:100_000])  # spaCy has an internal limit; cap at 100k chars
        for ent in doc.ents:
            value = ent.text.strip()
            if not value:
                continue
            if ent.label_ == "ORG":
                organizations.add(value)
            elif ent.label_ == "PERSON":
                persons.add(value)
            elif ent.label_ in ("GPE", "LOC", "FAC"):
                locations.add(value)
            elif ent.label_ == "DATE":
                dates.add(value)

    return ExtractedEntities(
        dates=sorted(dates),
        locations=sorted(locations),
        organizations=sorted(organizations),
        persons=sorted(persons),
    )


def extract_document_metadata(pages: list[dict]) -> ExtractedEntities:
    """
    Extracts document-level metadata by running NER page by page and aggregating
    results. Processing per page keeps each text well under spaCy's internal limit
    and avoids sentence-context bleed across page boundaries.
    Receives the pages list from pdf_extractor.py — does not re-open the PDF.
    """
    dates: set[str] = set()
    locations: set[str] = set()
    organizations: set[str] = set()
    persons: set[str] = set()

    for page in pages:
        entities = extract_entities_from_text(page.get("text", ""))
        dates.update(entities.dates)
        locations.update(entities.locations)
        organizations.update(entities.organizations)
        persons.update(entities.persons)
        # basically a union of all the entities found across pages

    return ExtractedEntities(
        dates=sorted(dates),
        locations=sorted(locations),
        organizations=sorted(organizations),
        persons=sorted(persons),
    )


def extract_chunk_entities(chunk_text: str) -> ExtractedEntities:
    """
    Extracts entities from a single chunk's text.
    Called per-chunk inside save_document() in mongodb.py.
    """
    return extract_entities_from_text(chunk_text)
