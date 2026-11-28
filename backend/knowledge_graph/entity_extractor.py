"""
entity_extractor.py
-------------------
Extracts and normalizes Knowledge Graph entities from document text.
Combines spaCy/regex extraction (from metadata.py) with LLM-assisted
extraction for Infrastructure and Events, preserving source provenance.
"""

import json
import logging
import os
import re

from openai import AsyncOpenAI

from backend.ingestion.metadata import extract_entities_from_text

logger = logging.getLogger(__name__)

_LLM_ENTITY_PROMPT = (
    "Extract military/geopolitical INFRASTRUCTURE (airfields, ports, bases, "
    "bridges, roads, depots, radar sites, power plants) and EVENTS "
    "(movements, exercises, construction, strikes, deployments, meetings) "
    "from the text below. Return ONLY valid JSON in the form:\n"
    '{"infrastructure": ["..."], "events": ["..."]}'
)


def normalize_entity_name(name: str, entity_type: str) -> tuple[str, str]:
    """
    Canonicalize an entity name and return (entity_id, clean_name).
    Example: ('Northern Airfield ', 'infrastructure') -> ('infrastructure:northern_airfield', 'Northern Airfield')
    """
    clean_name = re.sub(r"\s+", " ", name).strip()
    slug = re.sub(r"[^a-z0-9]+", "_", clean_name.lower()).strip("_")
    if not slug:
        slug = "unknown"
    return f"{entity_type}:{slug}", clean_name


async def _extract_infra_and_events_llm(text: str) -> dict[str, list[str]]:
    """Use OpenAI to extract infrastructure and event entities when API key is configured."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or not text.strip():
        return {"infrastructure": [], "events": []}

    try:
        client = AsyncOpenAI(api_key=api_key)
        response = await client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": _LLM_ENTITY_PROMPT},
                {"role": "user", "content": text[:8000]},
            ],
            response_format={"type": "json_object"},
            temperature=0.0,
        )
        raw = response.choices[0].message.content or "{}"
        data = json.loads(raw)
        return {
            "infrastructure": [str(x) for x in data.get("infrastructure", []) if x],
            "events": [str(x) for x in data.get("events", []) if x],
        }
    except Exception as exc:
        logger.warning("LLM entity extraction skipped due to error: %s", exc)
        return {"infrastructure": [], "events": []}


async def extract_graph_entities(
    text: str,
    source_doc_id: str,
    filename: str,
    page: int | None = None,
) -> list[dict]:
    """
    Extract normalized entities (dates, locations, organizations, persons,
    infrastructure, events) with source document/page provenance.
    """
    base = extract_entities_from_text(text)
    llm_extra = await _extract_infra_and_events_llm(text)

    typed_lists = [
        ("date", base.dates),
        ("location", base.locations),
        ("organization", base.organizations),
        ("person", base.persons),
        ("infrastructure", llm_extra["infrastructure"]),
        ("event", llm_extra["events"]),
    ]

    source_ref = {
        "document_id": source_doc_id,
        "filename": filename,
        "page": page,
    }

    entities: list[dict] = []
    for ent_type, values in typed_lists:
        for val in values:
            entity_id, clean_name = normalize_entity_name(val, ent_type)
            if not clean_name:
                continue
            entities.append({
                "entity_id": entity_id,
                "name": clean_name,
                "type": ent_type,
                "sources": [source_ref],
            })

    return deduplicate_entities(entities)


def deduplicate_entities(entities: list[dict]) -> list[dict]:
    """Merge duplicate entity records while preserving all unique source references."""
    merged: dict[str, dict] = {}
    for ent in entities:
        eid = ent["entity_id"]
        if eid not in merged:
            merged[eid] = {
                "entity_id": eid,
                "name": ent["name"],
                "type": ent["type"],
                "sources": list(ent.get("sources", [])),
            }
        else:
            existing_sources = merged[eid]["sources"]
            for src in ent.get("sources", []):
                if src not in existing_sources:
                    existing_sources.append(src)

    return list(merged.values())
