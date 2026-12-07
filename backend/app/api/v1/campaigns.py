
"""
Campaign Management and AI Draft Generation Router.
"""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from psycopg.errors import ForeignKeyViolation
from pydantic import BaseModel

from backend.app.core.security import require_roles
from backend.app.repositories import campaigns_repo, drafts_repo


router = APIRouter(
    prefix="/campaigns",
    tags=["Campaigns & Drafts"]
)


class DraftRequest(BaseModel):
    opportunity_id: UUID
    recipient_contact_method_id: UUID
    tone: Optional[str] = "hr"


@router.get("")
def list_campaigns(
    current_user: dict = Depends(
        require_roles(["admin", "campaign_manager"])
    )
):
    """
    Lists available campaigns from the database.
    """
    return campaigns_repo.list_campaigns()


@router.post("/{id}/drafts")
def generate_draft(
    id: UUID,
    payload: DraftRequest,
    current_user: dict = Depends(
        require_roles(["admin", "campaign_manager"])
    )
):
    """
    Creates and persists a campaign draft.

    Uses a deterministic server-side template until
    an AI generation provider is integrated.
    """

    ai_output = {
        "subject": "Regarding your open role",
        "body": (
            "Hello,\n\n"
            "I noticed the opportunity and wanted to reach out. "
            "Would you be open to a short conversation?\n\n"
            "Best regards"
        ),
        "personalization_summary": (
            "Server-generated draft template awaiting verified opportunity facts."
        ),
        "claims_used": [],
        "missing_information_warnings": [
            "Opportunity-specific verified facts were not supplied to the draft generator."
        ],
        "confidence_note": (
            "No AI confidence score is available for the current server template."
        ),
    }

    try:
        return drafts_repo.create_draft(
            campaign_id=id,
            opportunity_id=payload.opportunity_id,
            recipient_contact_method_id=payload.recipient_contact_method_id,
            model="server-template",
            prompt_version="draft-template-v1",
            ai_output=ai_output,
        )

    except ForeignKeyViolation as exc:
        raise HTTPException(
            status_code=404,
            detail=(
                "Campaign, opportunity or recipient contact method not found."
            )
        ) from exc
