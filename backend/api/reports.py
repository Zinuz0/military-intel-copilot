from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from agents.orchestrator import run_intelligence_workflow
from backend.database.mongodb import approve_report, get_report, list_reports

router = APIRouter()


class ReportGenerateRequest(BaseModel):
    query: str
    document_ids: list[str] | None = None
    vision_analysis_id: str | None = None


class ReportApproveRequest(BaseModel):
    reviewer_notes: str = ""


@router.post("/generate")
async def generate_report(request: ReportGenerateRequest) -> dict:
    """Run the LangGraph multi-agent workflow to generate an intelligence brief."""
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query must not be empty.")

    return await run_intelligence_workflow(
        query=request.query,
        document_ids=request.document_ids,
        vision_analysis_id=request.vision_analysis_id,
    )


@router.get("/")
async def get_all_reports(limit: int = 20) -> list[dict]:
    """List recent generated intelligence briefs."""
    return await list_reports(limit=limit)


@router.get("/{report_id}")
async def fetch_report(report_id: str) -> dict:
    """Retrieve a generated intelligence brief by report_id."""
    report = await get_report(report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found.")
    report.pop("_id", None)
    return report


@router.post("/{report_id}/approve")
async def sign_off_report(
    report_id: str, request: ReportApproveRequest
) -> dict:
    """Human analyst sign-off transitioning a brief from pending_human_review to approved."""
    existing = await get_report(report_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Report not found.")

    updated = await approve_report(report_id, reviewer_notes=request.reviewer_notes)
    if updated:
        updated.pop("_id", None)
    return updated or {"report_id": report_id, "status": "approved"}
