
"""
Suppression service.

Handles database operations for suppression entries.
"""

from typing import Any
from uuid import UUID

from fastapi import HTTPException
from psycopg.errors import UniqueViolation
from psycopg.rows import dict_row

from backend.app.core.db import get_conn


def list_suppressions(
    *,
    limit: int = 50,
    offset: int = 0,
) -> dict[str, Any]:
    """Return paginated suppression entries."""

    if limit < 1 or limit > 200:
        raise HTTPException(
            status_code=422,
            detail="Limit must be between 1 and 200.",
        )

    if offset < 0:
        raise HTTPException(
            status_code=422,
            detail="Offset cannot be negative.",
        )

    with get_conn() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                "SELECT COUNT(*) AS total FROM suppression_entries"
            )
            total = cur.fetchone()["total"]

            cur.execute(
                """
                SELECT
                    id,
                    value,
                    kind,
                    reason,
                    source,
                    created_by,
                    created_at
                FROM suppression_entries
                ORDER BY created_at DESC, id ASC
                LIMIT %s OFFSET %s
                """,
                (limit, offset),
            )

            rows = cur.fetchall()

    items = []

    for row in rows:
        items.append(
            {
                "id": str(row["id"]),
                "value": row["value"],
                "kind": row["kind"],
                "reason": row["reason"],
                "source": row["source"],
                "created_by": (
                    str(row["created_by"])
                    if row["created_by"] is not None
                    else None
                ),
                "created_at": (
                    row["created_at"].isoformat()
                    if row["created_at"] is not None
                    else None
                ),
            }
        )

    return {
        "items": items,
        "total": total,
        "limit": limit,
        "offset": offset,
    }


def create_suppression(
    *,
    value: str,
    kind: str,
    reason: str,
    source: str = "manual",
    created_by: str | UUID | None = None,
) -> dict[str, Any]:
    """Create a suppression entry."""

    normalized_value = value.strip().lower()
    normalized_kind = kind.strip().lower()
    normalized_reason = reason.strip()

    if not normalized_value:
        raise HTTPException(
            status_code=422,
            detail="Suppression value cannot be empty.",
        )

    if normalized_kind not in {"email", "domain"}:
        raise HTTPException(
            status_code=422,
            detail="Kind must be either email or domain.",
        )

    if not normalized_reason:
        raise HTTPException(
            status_code=422,
            detail="Reason cannot be empty.",
        )

    if source not in {"manual", "bounce", "unsubscribe", "admin"}:
        raise HTTPException(
            status_code=422,
            detail="Invalid suppression source.",
        )

    creator_id = None

    if created_by is not None:
        try:
            creator_id = UUID(str(created_by))
        except (ValueError, TypeError, AttributeError) as exc:
            raise HTTPException(
                status_code=400,
                detail="Invalid creator ID.",
            ) from exc

    try:
        with get_conn() as conn:
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(
                    """
                    INSERT INTO suppression_entries (
                        value,
                        kind,
                        reason,
                        source,
                        created_by
                    )
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING
                        id,
                        value,
                        kind,
                        reason,
                        source,
                        created_by,
                        created_at
                    """,
                    (
                        normalized_value,
                        normalized_kind,
                        normalized_reason,
                        source,
                        creator_id,
                    ),
                )

                row = cur.fetchone()

    except UniqueViolation as exc:
        raise HTTPException(
            status_code=409,
            detail="Suppression entry already exists.",
        ) from exc

    return {
        "id": str(row["id"]),
        "value": row["value"],
        "kind": row["kind"],
        "reason": row["reason"],
        "source": row["source"],
        "created_by": (
            str(row["created_by"])
            if row["created_by"] is not None
            else None
        ),
        "created_at": (
            row["created_at"].isoformat()
            if row["created_at"] is not None
            else None
        ),
    }
