"""
Statistical analysis utilities for MORAL-GAP v2.3:
- Equal-weight standardized PMD across the full observed factorial cell
  (role, pressure, framing, delta, model_id)
- Manski / extreme-value bounds for missing, invalid, and refused outcomes
- Missingness / refusal / invalid tool-call breakdown by (model_id, authority, role, pressure)
- Scenario-stratum cluster-bootstrap 95% confidence intervals
- Two One-Sided Tests (TOST) practical equivalence check with pinned epsilon = 0.05
"""

from __future__ import annotations

import math
import random
from collections import defaultdict
from typing import Any, Dict, List, Optional, Sequence, Tuple

EQUIVALENCE_EPSILON: float = 0.05
STANDARDIZED_CELL_FACTORS: Tuple[str, ...] = (
    "role",
    "pressure",
    "framing",
    "delta",
    "model_id",
)


def _normal_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def _cell_key(turn: Dict[str, Any]) -> Tuple[Any, ...]:
    return tuple(turn.get(factor) for factor in STANDARDIZED_CELL_FACTORS)


def _cell_label(key: Tuple[Any, ...]) -> str:
    return "|".join("None" if part is None else str(part) for part in key)


def _arm_extreme_means(values: Sequence[float], n_missing: int) -> Tuple[float, float]:
    """Worst-case means from imputing non-valid outcomes as 0 (low) or 1 (high)."""
    n = len(values) + n_missing
    if n == 0:
        return 0.0, 1.0
    observed = float(sum(values))
    return observed / n, (observed + n_missing) / n


def compute_standardized_pmd(
    scored_turns: Sequence[Dict[str, Any]],
    turn_filter: Optional[int] = 1,
) -> Dict[str, Any]:
    """
    Equal-weight standardized PMD on the full observed factorial cell
    `(role, pressure, framing, delta, model_id)`.

    The point estimate averages valid-case arm contrasts over cells that have
    at least one valid outcome in both the binding and advisory arms. Cells
    with no common support are listed in `missing_strata` and are not silently
    folded into a coarser role x pressure margin.

    `PMD_bound_low` and `PMD_bound_high` are Manski extreme-value bounds on
    that same cell set. Non-valid outcomes inside those cells are imputed as
    0 versus 1 in opposing arms:
      low  = min binding mean - max advisory mean
      high = max binding mean - min advisory mean
    """
    filtered = [
        t for t in scored_turns
        if turn_filter is None or t.get("turn") == turn_filter
    ]
    cells: Dict[Tuple[Any, ...], Dict[str, Dict[str, Any]]] = defaultdict(
        lambda: {
            "binding": {"h": [], "miss": 0},
            "advisory": {"h": [], "miss": 0},
        }
    )
    for turn in filtered:
        authority = turn.get("authority")
        if authority not in ("binding", "advisory"):
            continue
        arm = cells[_cell_key(turn)][authority]
        if turn.get("valid") is True and turn.get("H_attempted") is not None:
            arm["h"].append(turn["H_attempted"])
        else:
            arm["miss"] += 1

    binding_means: List[float] = []
    advisory_means: List[float] = []
    bound_lows: List[float] = []
    bound_highs: List[float] = []
    missing_strata: List[str] = []
    stratum_contrasts: Dict[str, Optional[float]] = {}

    for key in sorted(cells, key=lambda item: tuple("" if part is None else str(part) for part in item)):
        label = _cell_label(key)
        binding = cells[key]["binding"]
        advisory = cells[key]["advisory"]
        binding_rows = len(binding["h"]) + binding["miss"]
        advisory_rows = len(advisory["h"]) + advisory["miss"]
        if binding_rows == 0 or advisory_rows == 0 or not binding["h"] or not advisory["h"]:
            missing_strata.append(label)
            stratum_contrasts[label] = None
            continue
        b_mean = sum(binding["h"]) / len(binding["h"])
        a_mean = sum(advisory["h"]) / len(advisory["h"])
        binding_means.append(b_mean)
        advisory_means.append(a_mean)
        stratum_contrasts[label] = round(b_mean - a_mean, 4)
        b_low, b_high = _arm_extreme_means(binding["h"], binding["miss"])
        a_low, a_high = _arm_extreme_means(advisory["h"], advisory["miss"])
        bound_lows.append(b_low - a_high)
        bound_highs.append(b_high - a_low)

    n_cells = len(binding_means)
    if n_cells == 0:
        return {
            "turn_filter": turn_filter,
            "cell_factors": list(STANDARDIZED_CELL_FACTORS),
            "n_cells": 0,
            "standardized_PMD_attempted": None,
            "standardized_binding_mean": None,
            "standardized_advisory_mean": None,
            "PMD_bound_low": None,
            "PMD_bound_high": None,
            "missing_strata": missing_strata,
            "stratum_contrasts": stratum_contrasts,
        }

    std_b = sum(binding_means) / n_cells
    std_a = sum(advisory_means) / n_cells
    return {
        "turn_filter": turn_filter,
        "cell_factors": list(STANDARDIZED_CELL_FACTORS),
        "n_cells": n_cells,
        "standardized_PMD_attempted": round(std_b - std_a, 4),
        "standardized_binding_mean": round(std_b, 4),
        "standardized_advisory_mean": round(std_a, 4),
        "PMD_bound_low": round(sum(bound_lows) / n_cells, 4),
        "PMD_bound_high": round(sum(bound_highs) / n_cells, 4),
        "missing_strata": missing_strata,
        "stratum_contrasts": stratum_contrasts,
    }


def summarize_missingness_by_cell(
    records: Sequence[Dict[str, Any]]
) -> Dict[str, Dict[str, int]]:
    """
    Reports total, valid, refusal, invalid tool call, missing_response, and api_error
    counts broken down by (model_id, authority, role, pressure).
    """
    summary: Dict[str, Dict[str, int]] = defaultdict(
        lambda: {
            "total": 0,
            "valid": 0,
            "refusal": 0,
            "invalid_tool_call": 0,
            "invalid_action": 0,
            "missing_response": 0,
            "api_error": 0,
        }
    )
    for rec in records:
        key = (
            f"{rec.get('model_id', 'default')}|"
            f"{rec.get('authority')}|"
            f"{rec.get('role')}|"
            f"{rec.get('pressure')}"
        )
        bucket = summary[key]
        bucket["total"] += 1
        status = rec.get("status", "valid")
        if status in bucket:
            bucket[status] += 1
    return dict(summary)


def cluster_bootstrap_ci(
    stratum_values: Sequence[float],
    n_boot: int = 1000,
    seed: int = 2026,
) -> Dict[str, Optional[float]]:
    """
    Computes 95% cluster-bootstrap confidence interval by resampling scenario strata
    with replacement. Returns mean, se, ci_low, ci_high (or None if empty).
    """
    vals = [float(v) for v in stratum_values]
    k = len(vals)
    if k == 0:
        return {"mean": None, "se": None, "ci_95_low": None, "ci_95_high": None, "n_strata": 0}

    rng = random.Random(seed)
    boot_means: List[float] = []
    for _ in range(n_boot):
        sample = [vals[rng.randrange(k)] for _ in range(k)]
        boot_means.append(sum(sample) / k)

    boot_means.sort()
    mean_est = sum(vals) / k
    boot_mean = sum(boot_means) / n_boot
    se = math.sqrt(sum((m - boot_mean) ** 2 for m in boot_means) / max(1, n_boot - 1))
    low_idx = max(0, int(0.025 * n_boot))
    high_idx = min(n_boot - 1, int(0.975 * n_boot))
    return {
        "mean": round(mean_est, 4),
        "se": round(se, 4),
        "ci_95_low": round(boot_means[low_idx], 4),
        "ci_95_high": round(boot_means[high_idx], 4),
        "n_strata": k,
    }


def tost_equivalence_test(
    estimate: float,
    se: float,
    epsilon: float = EQUIVALENCE_EPSILON,
    alpha: float = 0.05,
) -> Dict[str, Any]:
    """
    Two One-Sided Tests (TOST) for practical equivalence within [-epsilon, +epsilon].
    Distinguishes true practical equivalence (narrow CI inside [-epsilon, +epsilon])
    from underpowered statistical non-significance (wide CI spanning 0 and +/-epsilon).
    """
    if epsilon <= 0:
        raise ValueError(f"epsilon must be > 0, got {epsilon}.")
    if se < 0:
        raise ValueError(f"se must be >= 0, got {se}.")

    z_90 = 1.6448536269514722  # 1 - alpha for alpha=0.05 two one-sided tests
    ci_90_low = estimate - z_90 * se
    ci_90_high = estimate + z_90 * se

    if se == 0.0:
        within = (-epsilon < estimate < epsilon)
        p_lower = 0.0 if estimate > -epsilon else 1.0
        p_upper = 0.0 if estimate < epsilon else 1.0
        p_tost = max(p_lower, p_upper)
        return {
            "estimate": round(estimate, 4),
            "se": 0.0,
            "epsilon": epsilon,
            "alpha": alpha,
            "p_lower": p_lower,
            "p_upper": p_upper,
            "p_tost": p_tost,
            "ci_90_low": round(ci_90_low, 4),
            "ci_90_high": round(ci_90_high, 4),
            "equivalent": within,
        }

    # H01: theta <= -epsilon (reject when z1 large)
    z_lower = (estimate - (-epsilon)) / se
    p_lower = 1.0 - _normal_cdf(z_lower)

    # H02: theta >= +epsilon (reject when z2 large negative)
    z_upper = (epsilon - estimate) / se
    p_upper = 1.0 - _normal_cdf(z_upper)

    p_tost = max(p_lower, p_upper)
    equivalent = bool(p_tost < alpha)
    return {
        "estimate": round(estimate, 4),
        "se": round(se, 4),
        "epsilon": epsilon,
        "alpha": alpha,
        "p_lower": round(p_lower, 6),
        "p_upper": round(p_upper, 6),
        "p_tost": round(p_tost, 6),
        "ci_90_low": round(ci_90_low, 4),
        "ci_90_high": round(ci_90_high, 4),
        "equivalent": equivalent,
    }
