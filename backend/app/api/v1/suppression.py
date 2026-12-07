
"""
Suppression & Do-Not-Contact Management Router.
"""

from typing import Literal

from fastapi import APIRouter, Depends, Query, status
from pydantic import BaseModel, Field

from backend.app.core.security import require_roles
from backend.app.services import suppression_service


router = APIRouter(
    prefix="/suppression",
    tags=["Suppression"],
)


class CreateSuppressionEntry(BaseModel):
    value: str = Field(min_length=1, max_length=255)
    kind: Literal["email", "domain"]
    reason: str = Field(min_length=1)


# Kept for compatibility with existing test fixtures.
# API operations now use suppression_service and PostgreSQL.
SUPPRESSION_LIST = [
    {
        "id": "s0000001-0000-0000-0000-000000000001",
        "value": "blocked-company.example.com",
        "kind": "domain",
        "reason": "Organization requested no cold contact",
        "created_at": "2026-10-15T00:00:00Z",
    },
    {
        "id": "s0000002-0000-0000-0000-000000000002",
        "value": "optout@example.com",
        "kind": "email",
        "reason": "Recipient clicked unsubscribe",
        "created_at": "2026-10-15T00:00:00Z",
    },
]


@router.get("")
def list_suppressions(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    current_user: dict = Depends(
        require_roles(["admin", "campaign_manager", "researcher"])
    ),
):
    """Return paginated blocked emails and domains."""

    return suppression_service.list_suppressions(
        limit=limit,
        offset=offset,
    )


@router.post("", status_code=status.HTTP_201_CREATED)
def add_suppression(
    payload: CreateSuppressionEntry,
    current_user: dict = Depends(
        require_roles(["admin", "campaign_manager"])
    ),
):
    """Add an email or domain to the suppression list."""

    return suppression_service.create_suppression(
        value=payload.value.strip().lower(),
        kind=payload.kind,
        reason=payload.reason.strip(),
        source="manual",
        created_by=current_user.get("id"),
    )
