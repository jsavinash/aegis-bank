"""Ragas-style evaluation (Pillar 6): faithfulness, relevancy, context metrics.

Deterministic and offline. Production swaps the heuristic judge for a pinned,
bias-controlled LLM-as-judge and Langfuse for tracing; the metric set and dataset
model are unchanged.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

_TOKEN = re.compile(r"[a-z0-9]+")


def _tokens(text: str) -> set[str]:
    return set(_TOKEN.findall(text.lower()))


def faithfulness(answer: str, contexts: list[str]) -> float:
    """Fraction of answer tokens grounded in the contexts."""
    a = _tokens(answer)
    if not a:
        return 1.0
    grounded = set()
    for context in contexts:
        grounded |= _tokens(context)
    return round(len(a & grounded) / len(a), 4)


def answer_relevancy(answer: str, question: str) -> float:
    """Overlap between answer and question (relevancy proxy)."""
    a, q = _tokens(answer), _tokens(question)
    if not q:
        return 1.0
    return round(len(a & q) / len(q), 4)


def context_precision(contexts: list[str], ground_truth: str) -> float:
    """Fraction of contexts that overlap the ground truth."""
    if not contexts:
        return 0.0
    gt = _tokens(ground_truth)
    relevant = sum(1 for c in contexts if _tokens(c) & gt)
    return round(relevant / len(contexts), 4)


def context_recall(contexts: list[str], ground_truth: str) -> float:
    """Fraction of ground-truth tokens covered by contexts."""
    gt = _tokens(ground_truth)
    if not gt:
        return 1.0
    covered: set[str] = set()
    for context in contexts:
        covered |= _tokens(context)
    return round(len(gt & covered) / len(gt), 4)


@dataclass(frozen=True)
class EvalCase:
    id: str
    question: str
    answer: str
    contexts: list[str]
    ground_truth: str
    tags: tuple[str, ...] = ()


@dataclass
class RagasEvaluator:
    """Score a versioned dataset and report mean metrics."""

    cases: list[EvalCase] = field(default_factory=list)

    def score(self, case: EvalCase) -> dict[str, float]:
        return {
            "faithfulness": faithfulness(case.answer, case.contexts),
            "answer_relevancy": answer_relevancy(case.answer, case.question),
            "context_precision": context_precision(case.contexts, case.ground_truth),
            "context_recall": context_recall(case.contexts, case.ground_truth),
        }

    def evaluate(self) -> dict[str, float]:
        if not self.cases:
            return {}
        per_case = [self.score(case) for case in self.cases]
        keys = per_case[0].keys()
        return {key: round(sum(row[key] for row in per_case) / len(per_case), 4) for key in keys}


@dataclass
class OnlineEval:
    """Collect production interactions and score them (online eval)."""

    records: list[EvalCase] = field(default_factory=list)

    def log(self, case: EvalCase) -> None:
        self.records.append(case)

    def metrics(self) -> dict[str, float]:
        return RagasEvaluator(self.records).evaluate()
