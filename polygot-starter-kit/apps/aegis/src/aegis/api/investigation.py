"""Agentic AML investigation endpoints (Aegis-IR).

Exposes the LangGraph-shaped case graph: start an investigation, inspect the
checkpointed state, approve to file the SAR (HITL gate), and run the eval suite.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from ..agents.eval import EvalSuite
from ..agents.graph import CaseGraph
from ..agents.state import CaseState
from ..agents.store import InvestigationStore
from ..security import require_roles
from ..security.idempotency import idempotent
from ..security.stepup import require_step_up

router = APIRouter(prefix="/investigation", tags=["investigation"])
graph = CaseGraph()
store = InvestigationStore()
eval_suite = EvalSuite()


class StartInvestigation(BaseModel):
    alert_id: str
    customer_id: str
    amount: float = 0.0
    currency: str = "USD"
    signals: dict[str, float] = Field(default_factory=dict)


def _view(state: CaseState) -> dict[str, object]:
    return {
        "alert_id": state.alert_id,
        "customer_id": state.customer_id,
        "status": state.status,
        "typology": state.typology,
        "requires_approval": state.requires_approval,
        "approved": state.approved,
        "evidence_count": len(state.evidence),
        "hypotheses": [h.model_dump() for h in state.hypotheses],
        "narrative": None if state.narrative is None else state.narrative.model_dump(),
        "qa": None if state.qa is None else state.qa.model_dump(),
        "audit": state.audit,
    }


@router.post("/start", status_code=201, dependencies=[Depends(idempotent)])
def start(req: StartInvestigation) -> dict[str, object]:
    state = CaseState(
        alert_id=req.alert_id,
        customer_id=req.customer_id,
        amount=req.amount,
        currency=req.currency,
        signals=dict(req.signals),
    )
    outcome = graph.run(state)
    store.save(outcome.state)
    return _view(outcome.state)


@router.get("/{alert_id}")
def get(alert_id: str) -> dict[str, object]:
    state = store.get(alert_id)
    if state is None:
        raise HTTPException(status_code=404, detail="investigation not found")
    return _view(state)


@router.post(
    "/{alert_id}/approve",
    dependencies=[Depends(require_roles("supervisor")), Depends(require_step_up)],
)
def approve(alert_id: str) -> dict[str, object]:
    state = store.get(alert_id)
    if state is None:
        raise HTTPException(status_code=404, detail="investigation not found")
    state.approved = True
    outcome = graph.resume(state)
    store.save(outcome.state)
    return _view(outcome.state)


@router.get("/{alert_id}/audit")
def audit(alert_id: str) -> list[dict[str, object]]:
    state = store.get(alert_id)
    if state is None:
        raise HTTPException(status_code=404, detail="investigation not found")
    return [
        {
            "id": str(e.id),
            "action": e.action,
            "resource": e.resource,
            "actor": e.actor,
            "metadata": e.metadata,
            "created_at": e.created_at.isoformat(),
        }
        for e in graph.audit.for_resource(alert_id)
    ]


@router.post("/eval")
def run_eval() -> dict[str, object]:
    report = eval_suite.run(graph)
    return {
        "total": report.total,
        "mean_score": report.mean_score,
        "failures": report.failures,
        "gate_passed": EvalSuite.gate(report),
        "cases": [c.__dict__ for c in report.cases],
    }
