"""Core banking ledger endpoints (double-entry posting + balance)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ..ai.integrations import MockCoreBanking
from ..security.idempotency import idempotent
from .pagination import paginate

router = APIRouter(prefix="/core", tags=["core"])
core = MockCoreBanking()


class PostEntry(BaseModel):
    account_id: str
    amount: float
    currency: str = "USD"
    direction: str = "credit"


@router.post("/ledger", status_code=201, dependencies=[Depends(idempotent)])
def post_ledger(req: PostEntry) -> dict[str, object]:
    try:
        return core.post_ledger(req.account_id, req.amount, req.currency, req.direction)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/balance/{account_id}")
def balance(account_id: str) -> dict[str, object]:
    return {"account": account_id, "balance": core.balance(account_id)}


@router.get("/entries")
def entries(limit: int = 50, offset: int = 0) -> dict[str, object]:
    items = [
        {
            "account": e.account_id,
            "amount": e.amount,
            "currency": e.currency,
            "direction": e.direction,
            "balance_after": e.balance_after,
        }
        for e in core.entries()
    ]
    return paginate(items, limit, offset)
