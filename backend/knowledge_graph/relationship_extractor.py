"""
relationship_extractor.py
-------------------------
Extracts directed relationships between entities and document nodes,
preserving source document and page provenance on every edge.
"""

import json
import logging
import os

from openai import AsyncOpenAI

logger = logging.getLogger(__name__)

_REL_SYSTEM_PROMPT = (
    "You are an intelligence analyst extracting factual relationships from text. "
    "Given a list of known entities and a text excerpt, identify directed "
    "relationships strictly between entities in the provided list. "
    "Use concise UPPER_SNAKE_CASE relation labels such as: "
    "OCCURRED_ON, LOCATED_AT, OPERATES_AT, REFERENCES, INVOLVES, CONNECTED_TO, NEAR. "
    "Return ONLY valid JSON in the form:\n"
    '{"relationships": [{"source": "Exact Name", "relation": "LOCATED_AT", "target": "Exact Name", "evidence": "short quote"}]}'
)


def build_document_mention_edges(
    doc_id: str,
    filename: str,
    entities: list[dict],
    page: int | None = None,
) -> list[dict]:
    """
    Create deterministic structural edges: (doc:<doc_id>) --[MENTIONS]--> (entity_id).
    """
    doc_node_id = f"doc:{doc_id}"
    edges: list[dict] = []
    for ent in entities:
        edges.append({
            "source_id": doc_node_id,
            "target_id": ent["entity_id"],
            "relation": "MENTIONS",
            "evidence": f"Mentioned in {filename}" + (f" (p.{page})" if page else ""),
            "source_doc_id": doc_id,
            "filename": filename,
            "page": page,
        })
    return edges


async def extract_semantic_relationships(
    text: str,
    entities: list[dict],
    source_doc_id: str,
    filename: str,
    page: int | None = None,
) -> list[dict]:
    """
    Use OpenAI structured JSON output to extract semantic relationships
    between extracted entities in the given chunk text.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or len(entities) < 2 or not text.strip():
        return []

    name_to_id = {ent["name"].lower(): ent["entity_id"] for ent in entities}
    entity_summary = ", ".join(f"{ent['name']} ({ent['type']})" for ent in entities[:50])

    user_prompt = (
        f"ENTITIES:\n{entity_summary}\n\n"
        f"TEXT:\n{text[:6000]}"
    )

    try:
        client = AsyncOpenAI(api_key=api_key)
        response = await client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": _REL_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.0,
        )
        raw = response.choices[0].message.content or "{}"
        data = json.loads(raw)
    except Exception as exc:
        logger.warning("LLM relationship extraction skipped due to error: %s", exc)
        return []

    edges: list[dict] = []
    for rel in data.get("relationships", []):
        src_name = str(rel.get("source", "")).strip().lower()
        tgt_name = str(rel.get("target", "")).strip().lower()
        relation = str(rel.get("relation", "")).strip().upper().replace(" ", "_")

        src_id = name_to_id.get(src_name)
        tgt_id = name_to_id.get(tgt_name)
        if not src_id or not tgt_id or src_id == tgt_id or not relation:
            continue

        edges.append({
            "source_id": src_id,
            "target_id": tgt_id,
            "relation": relation,
            "evidence": str(rel.get("evidence", ""))[:300],
            "source_doc_id": source_doc_id,
            "filename": filename,
            "page": page,
        })

    return edges
