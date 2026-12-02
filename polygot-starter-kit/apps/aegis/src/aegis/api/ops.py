"""Operations endpoints: SLO, cost chargeback, compliance archive."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..ai.drift import ChampionChallenger, Contender, DriftDetector
from ..ai.ragas import EvalCase, OnlineEval, RagasEvaluator
from ..ai.serving import default_fraud_server
from ..ai.slo import CostAccount, SloTracker
from ..services.compliance_archive import ComplianceArchive

router = APIRouter(prefix="/ops", tags=["ops"])
slo = SloTracker()
cost = CostAccount()
archive = ComplianceArchive()
drift = DriftDetector()
_fraud_model = default_fraud_server().get("fraud")
assert _fraud_model is not None
champion = ChampionChallenger(champion=Contender("champion", _fraud_model))


class SloRecord(BaseModel):
    ok: bool
    latency_ms: float


class CostCharge(BaseModel):
    tenant: str
    tokens: int


class ArchiveCase(BaseModel):
    alert_id: str
    typology: str | None = None
    narrative: str = ""
    legal_hold: bool = False


class LegalHold(BaseModel):
    hold: bool


@router.post("/slo/record")
def slo_record(req: SloRecord) -> dict[str, object]:
    slo.record(req.ok, req.latency_ms)
    return {"recorded": True}


@router.get("/slo")
def slo_get() -> dict[str, object]:
    return {
        "availability": slo.availability(),
        "latency_p95_ms": slo.latency_p95(),
        "compliant": slo.compliant(),
    }


@router.post("/cost/charge")
def cost_charge(req: CostCharge) -> dict[str, float]:
    cost.charge(req.tenant, req.tokens)
    return cost.report()


@router.get("/cost")
def cost_get() -> dict[str, float]:
    return cost.report()


@router.post("/compliance/cases", status_code=201)
def archive_create(req: ArchiveCase) -> dict[str, object]:
    case = archive.archive(req.alert_id, req.typology, req.narrative, req.legal_hold)
    return {"id": str(case.id), "alert_id": case.alert_id, "legal_hold": case.legal_hold}


@router.get("/compliance/cases")
def archive_list(legal_hold: bool | None = None) -> list[dict[str, object]]:
    return [
        {
            "id": str(c.id),
            "alert_id": c.alert_id,
            "typology": c.typology,
            "legal_hold": c.legal_hold,
        }
        for c in archive.list(legal_hold)
    ]


@router.post("/compliance/cases/{case_id}/legal-hold")
def archive_hold(case_id: UUID, req: LegalHold) -> dict[str, object]:
    try:
        case = archive.set_legal_hold(case_id, req.hold)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="case not found") from exc
    return {"id": str(case.id), "legal_hold": case.legal_hold}


class DriftData(BaseModel):
    data: list[dict[str, float]]


class FeaturesBody(BaseModel):
    features: dict[str, float]


class PromoteBody(BaseModel):
    name: str


@router.post("/drift/fit")
def drift_fit(req: DriftData) -> dict[str, object]:
    drift.fit(req.data)
    return {"fitted": len(req.data)}


@router.post("/drift/check")
def drift_check(req: DriftData) -> dict[str, object]:
    return {"drift": drift.drift(req.data)}


@router.post("/champion/shadow")
def champion_shadow(req: FeaturesBody) -> dict[str, float]:
    return champion.shadow(req.features)


@router.post("/champion/promote")
def champion_promote(req: PromoteBody) -> dict[str, object]:
    champion.promote(req.name)
    return {"champion": champion.champion.name}


class RagasCase(BaseModel):
    id: str
    question: str
    answer: str
    contexts: list[str]
    ground_truth: str
    tags: list[str] = []


class RagasCases(BaseModel):
    cases: list[RagasCase]


online_eval = OnlineEval()


def _to_case(c: RagasCase) -> EvalCase:
    return EvalCase(
        id=c.id,
        question=c.question,
        answer=c.answer,
        contexts=c.contexts,
        ground_truth=c.ground_truth,
        tags=tuple(c.tags),
    )


@router.post("/ragas/evaluate")
def ragas_evaluate(req: RagasCases) -> dict[str, float]:
    return RagasEvaluator([_to_case(c) for c in req.cases]).evaluate()


@router.post("/ragas/online")
def ragas_online(req: RagasCase) -> dict[str, float]:
    online_eval.log(_to_case(req))
    return online_eval.metrics()


@router.get("/ragas/online")
def ragas_online_get() -> dict[str, float]:
    return online_eval.metrics()
