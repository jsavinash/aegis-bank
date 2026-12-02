"""Aegis-IR: agentic AML investigation & SAR engine.

A LangGraph-shaped, offline-safe implementation of the AI-native reference
architecture in `03_high_level_design_hld/06_ai_native_reference_architectures.md`
(Project A). Each production tool has a deterministic 1:1 stand-in so the graph
runs with zero external services; swap the stand-in for the production backend
(vLLM, Qdrant, Neo4j, NeMo, Langfuse) without changing the graph.
"""

from .graph import CaseGraph, InvestigationOutcome
from .store import InvestigationStore

__all__ = ["CaseGraph", "InvestigationOutcome", "InvestigationStore"]
