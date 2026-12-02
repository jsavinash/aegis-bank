"""Technology, cyber & internal productivity handlers."""

from __future__ import annotations

from typing import Any

from ._common import Handler, band, num


def dev_augmentation(payload: dict[str, Any]) -> dict[str, Any]:
    task = str(payload.get("task", ""))
    return {
        "suggestion": f"Implement: {task}",
        "tests": True,
        "language": payload.get("language", "python"),
    }


def cyber_triage(payload: dict[str, Any]) -> dict[str, Any]:
    severity = num(payload, "severity")
    contain = severity >= 0.7
    return {
        "severity": band(severity),
        "contain": contain,
        "playbook": "isolate" if contain else "monitor",
    }


def knowledge_search(payload: dict[str, Any]) -> dict[str, Any]:
    query = str(payload.get("query", ""))
    corpus = list(payload.get("corpus", []))
    hit = next((c for c in corpus if query.lower() in str(c).lower()), None)
    return {"answer": hit or "No grounded answer.", "cited": hit is not None}


def internal_audit(payload: dict[str, Any]) -> dict[str, Any]:
    control = str(payload.get("control", ""))
    return {
        "control": control,
        "finding": "no exception" if payload.get("ok") else "exception noted",
    }


def doc_vision_extraction(payload: dict[str, Any]) -> dict[str, Any]:
    document = str(payload.get("document", ""))
    fields = {"name": "extracted", "amount": num(payload, "amount"), "source": document}
    return {"fields": fields, "confidence": 0.9}


HANDLERS: dict[str, Handler] = {
    "dev_augmentation": dev_augmentation,
    "cyber_triage": cyber_triage,
    "knowledge_search": knowledge_search,
    "internal_audit": internal_audit,
    "doc_vision_extraction": doc_vision_extraction,
}
