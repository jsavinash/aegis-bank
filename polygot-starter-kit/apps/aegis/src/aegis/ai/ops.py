"""Technology, cyber & internal productivity handlers (detailed)."""

from __future__ import annotations

from typing import Any

from ._common import Handler, band, num


def dev_augmentation(payload: dict[str, Any]) -> dict[str, Any]:
    """Suggest an implementation and tests for a described task."""
    task = str(payload.get("task", ""))
    language = str(payload.get("language", "python"))
    return {
        "suggestion": f"Implement: {task}",
        "language": language,
        "tests": True,
        "steps": ["write_signature", "implement", "add_tests", "run_lint"],
        "complexity": "medium",
    }


def cyber_triage(payload: dict[str, Any]) -> dict[str, Any]:
    """Rate a security alert and decide containment."""
    severity = num(payload, "severity")
    contain = severity >= 0.7
    return {
        "severity": band(severity),
        "contain": contain,
        "playbook": "isolate" if contain else "monitor",
        "notify": contain,
        "evidence": ["auth_logs", "edr"],
        "sla_minutes": 15 if contain else 60,
    }


def knowledge_search(payload: dict[str, Any]) -> dict[str, Any]:
    """Find a cited answer in the knowledge base, or admit none."""
    query = str(payload.get("query", "")).lower()
    corpus = list(payload.get("corpus", []))
    hit = next((c for c in corpus if query in str(c).lower()), None)
    return {
        "answer": hit or "No grounded answer.",
        "cited": hit is not None,
        "sources": [hit] if hit else [],
        "query": query,
    }


def internal_audit(payload: dict[str, Any]) -> dict[str, Any]:
    """Review a control and note exceptions."""
    control = str(payload.get("control", ""))
    ok = bool(payload.get("ok", False))
    return {
        "control": control,
        "finding": "no exception" if ok else "exception noted",
        "severity": "none" if ok else "medium",
        "remediation": [] if ok else ["assign_owner", "set_due_date"],
    }


def doc_vision_extraction(payload: dict[str, Any]) -> dict[str, Any]:
    """Extract structured fields from a document or ID."""
    document = str(payload.get("document", ""))
    fields = {
        "name": "extracted",
        "amount": num(payload, "amount"),
        "source": document,
        "document_type": "id" if "id" in document.lower() else "statement",
    }
    return {
        "fields": fields,
        "confidence": 0.9,
        "needs_review": False,
        "raw_pages": 1,
    }


HANDLERS: dict[str, Handler] = {
    "dev_augmentation": dev_augmentation,
    "cyber_triage": cyber_triage,
    "knowledge_search": knowledge_search,
    "internal_audit": internal_audit,
    "doc_vision_extraction": doc_vision_extraction,
}
