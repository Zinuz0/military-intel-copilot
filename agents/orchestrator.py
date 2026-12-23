"""
orchestrator.py
---------------
LangGraph workflow orchestrating DocumentAgent, VisionAgent, ResearchAgent,
and ReportAgent with conditional routing and human-review status tracking.
"""

import uuid
from datetime import datetime, timezone
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from agents.document_agent import DocumentAgent
from agents.report_agent import ReportAgent
from agents.research_agent import ResearchAgent
from agents.vision_agent import VisionAgent
from backend.database.mongodb import save_report


class CopilotState(TypedDict, total=False):
    query: str
    document_ids: list[str] | None
    image_path_a: str | None
    image_path_b: str | None
    vision_analysis_id: str | None
    doc_findings: dict
    vision_findings: dict
    research_findings: dict
    brief: dict
    errors: list[str]


_doc_agent = DocumentAgent()
_vision_agent = VisionAgent()
_research_agent = ResearchAgent()
_report_agent = ReportAgent()


async def _document_node(state: CopilotState) -> dict:
    findings = await _doc_agent.run(
        query=state["query"],
        document_ids=state.get("document_ids"),
    )
    errors = list(state.get("errors", []))
    if findings.get("error"):
        errors.append(f"DocumentAgent: {findings['error']}")
    return {"doc_findings": findings, "errors": errors}


async def _vision_node(state: CopilotState) -> dict:
    findings = await _vision_agent.run(
        image_path_a=state.get("image_path_a"),
        image_path_b=state.get("image_path_b"),
        analysis_id=state.get("vision_analysis_id"),
    )
    errors = list(state.get("errors", []))
    if findings.get("error"):
        errors.append(f"VisionAgent: {findings['error']}")
    return {"vision_findings": findings, "errors": errors}


async def _research_node(state: CopilotState) -> dict:
    entities = state.get("doc_findings", {}).get("entities", [])
    findings = await _research_agent.run(entities=entities, query=state["query"])
    errors = list(state.get("errors", []))
    if findings.get("error"):
        errors.append(f"ResearchAgent: {findings['error']}")
    return {"research_findings": findings, "errors": errors}


async def _report_node(state: CopilotState) -> dict:
    brief = await _report_agent.run(
        query=state["query"],
        doc_findings=state.get("doc_findings"),
        vision_findings=state.get("vision_findings"),
        research_findings=state.get("research_findings"),
    )
    return {"brief": brief}


def _route_after_document(state: CopilotState) -> str:
    if state.get("image_path_a") or state.get("vision_analysis_id"):
        return "vision_node"
    return "research_node"


def build_copilot_graph():
    """Compile the LangGraph StateGraph for intelligence brief generation."""
    builder = StateGraph(CopilotState)
    builder.add_node("document_node", _document_node)
    builder.add_node("vision_node", _vision_node)
    builder.add_node("research_node", _research_node)
    builder.add_node("report_node", _report_node)

    builder.add_edge(START, "document_node")
    builder.add_conditional_edges(
        "document_node",
        _route_after_document,
        {"vision_node": "vision_node", "research_node": "research_node"},
    )
    builder.add_edge("vision_node", "research_node")
    builder.add_edge("research_node", "report_node")
    builder.add_edge("report_node", END)

    return builder.compile()


_compiled_graph = build_copilot_graph()


async def run_intelligence_workflow(
    query: str,
    document_ids: list[str] | None = None,
    image_path_a: str | None = None,
    image_path_b: str | None = None,
    vision_analysis_id: str | None = None,
) -> dict:
    """Execute the multi-agent workflow and persist the resulting brief to MongoDB."""
    initial_state: CopilotState = {
        "query": query,
        "document_ids": document_ids,
        "image_path_a": image_path_a,
        "image_path_b": image_path_b,
        "vision_analysis_id": vision_analysis_id,
        "errors": [],
    }
    final_state = await _compiled_graph.ainvoke(initial_state)

    report_id = str(uuid.uuid4())
    report_record = {
        "report_id": report_id,
        "query": query,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "brief": final_state.get("brief", {}),
        "status": final_state.get("brief", {}).get("status", "pending_human_review"),
        "errors": final_state.get("errors", []),
    }
    await save_report(report_record)
    return report_record
