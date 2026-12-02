"""Pagination helpers for list endpoints."""

from __future__ import annotations

from typing import Any


def paginate(items: list[Any], limit: int = 50, offset: int = 0) -> dict[str, object]:
    """Return a page envelope with total/limit/offset and the sliced items."""
    limit = max(1, min(limit, 200))
    offset = max(0, offset)
    return {
        "items": items[offset : offset + limit],
        "total": len(items),
        "limit": limit,
        "offset": offset,
    }
