"""Classification metrics (deterministic, dependency-free)."""

from __future__ import annotations


def confusion(y_true: list[int], y_pred: list[int]) -> tuple[int, int, int, int]:
    """Return (tn, fp, fn, tp)."""
    tn = fp = fn = tp = 0
    for actual, predicted in zip(y_true, y_pred, strict=False):
        if actual and predicted:
            tp += 1
        elif actual and not predicted:
            fn += 1
        elif not actual and predicted:
            fp += 1
        else:
            tn += 1
    return tn, fp, fn, tp


def accuracy(y_true: list[int], y_pred: list[int]) -> float:
    if not y_true:
        return 0.0
    correct = sum(1 for a, p in zip(y_true, y_pred, strict=False) if a == p)
    return round(correct / len(y_true), 4)


def precision(y_true: list[int], y_pred: list[int]) -> float:
    _, fp, _, tp = confusion(y_true, y_pred)
    return round(tp / (tp + fp), 4) if (tp + fp) else 0.0


def recall(y_true: list[int], y_pred: list[int]) -> float:
    _, _, fn, tp = confusion(y_true, y_pred)
    return round(tp / (tp + fn), 4) if (tp + fn) else 0.0


def f1(y_true: list[int], y_pred: list[int]) -> float:
    p = precision(y_true, y_pred)
    r = recall(y_true, y_pred)
    return round(2 * p * r / (p + r), 4) if (p + r) else 0.0


def classification_metrics(y_true: list[int], y_pred: list[int]) -> dict[str, float]:
    return {
        "accuracy": accuracy(y_true, y_pred),
        "precision": precision(y_true, y_pred),
        "recall": recall(y_true, y_pred),
        "f1": f1(y_true, y_pred),
    }
