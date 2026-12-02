"""Multi-agent supervisor endpoints."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from ..agents.supervisor import build_supervisor

router = APIRouter(prefix="/supervisor", tags=["supervisor"])
supervisor = build_supervisor()


class RunRequest(BaseModel):
    goal: str
    task: dict[str, Any] = Field(default_factory=dict)


@router.get("/agents")
def agents() -> dict[str, object]:
    return {"agents": sorted(supervisor.agents)}


@router.post("/run")
def run(req: RunRequest) -> dict[str, Any]:
    return supervisor.run(req.goal, req.task)
