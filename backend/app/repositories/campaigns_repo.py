
"""
Campaign repository.

Handles database operations for campaigns.
"""

from typing import Any

from psycopg.rows import dict_row

from backend.app.core.db import get_conn


def list_campaigns() -> list[dict[str, Any]]:
    """Return all campaigns ordered by creation date."""

    query = """
        SELECT
            id,
            name,
            purpose,
            status,
            daily_limit
        FROM campaigns
        ORDER BY created_at DESC, id ASC
    """

    with get_conn() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(query)
            rows = cur.fetchall()

    return [
        {
            "id": str(row["id"]),
            "name": row["name"],
            "purpose": row["purpose"],
            "status": row["status"],
            "daily_limit": row["daily_limit"],
        }
        for row in rows
    ]
