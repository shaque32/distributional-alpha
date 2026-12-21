"""Event features. S = (OpInc_q - OpInc_{q-4}) / Rev_{q-4}, defined only if Rev_{q-4} > 0 and the two quarters are
comparable (same fiscal quarter, no fiscal-year change, not an amended/restated-only value). Everything else is a
pre-event value available at the decision (see FROZEN_SPEC.md section 5)."""
from __future__ import annotations

import math

B_CONT = ["S", "W", "SW", "LI", "size", "mom", "react"]
C_EXTRA = ["G", "SG"]
DIAG_EXTRA = ["G"]
MODEL_CONT = {"B": B_CONT, "C": B_CONT + C_EXTRA, "D": B_CONT + DIAG_EXTRA}   # D = diagnostic (C minus S*G)


def compute_S(op_inc_q, op_inc_q4, rev_q4, comparable=True):
    """Return (S, reason). reason is None when S is defined."""
    if not comparable:
        return None, "noncomparable_period"
    vals = (op_inc_q, op_inc_q4, rev_q4)
    if any(v is None or (isinstance(v, float) and math.isnan(v)) for v in vals):
        return None, "missing_value"
    if rev_q4 <= 0:
        return None, "nonpositive_prior_revenue"
    return (op_inc_q - op_inc_q4) / rev_q4, None


def corwin_schultz(high, low):
    """Corwin-Schultz (2012) two-day high-low spread estimator, averaged over consecutive pairs; negative
    two-day estimates set to 0. Frozen use: expected spread from the 20 sessions ending at the reaction session."""
    est = []
    for i in range(len(high) - 1):
        h1, l1, h2, l2 = high[i], low[i], high[i + 1], low[i + 1]
        beta = math.log(h1 / l1) ** 2 + math.log(h2 / l2) ** 2
        gamma = math.log(max(h1, h2) / min(l1, l2)) ** 2
        k = 3 - 2 * math.sqrt(2)
        alpha = (math.sqrt(2 * beta) - math.sqrt(beta)) / k - math.sqrt(gamma / k)
        s = 2 * (math.exp(alpha) - 1) / (1 + math.exp(alpha))
        est.append(max(s, 0.0))
    return sum(est) / len(est) if est else float("nan")
