"""CI eval gate: run the tagged suite and exit non-zero on regression.

Run as ``python -m aegis.eval_gate`` (wired into CI and ``make eval``). Blocks a
merge when the mean score drops below the threshold.
"""

from __future__ import annotations

import sys

from .agents.eval import EvalSuite
from .agents.graph import CaseGraph

MIN_MEAN = 0.95


def main() -> int:
    report = EvalSuite().run(CaseGraph())
    passed = EvalSuite.gate(report, MIN_MEAN)
    print(f"eval: mean={report.mean_score} cases={report.total} failures={report.failures}")
    print("eval: PASS" if passed else "eval: FAIL (regression)")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
