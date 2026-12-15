"""
Statistical analysis utilities for MORAL-GAP v2.2:
- Equal-weight standardized factorial-cell PMD contrasts (robust to differential missingness)
- Missingness / refusal / invalid tool-call breakdown by (model_id, authority, role, pressure)
- Scenario-stratum cluster-bootstrap 95% confidence intervals
- Two One-Sided Tests (TOST) practical equivalence check with pinned epsilon = 0.05
"""

from __future__ import annotations

import math
import random
from collections import defaultdict
from typing import Any, Dict, List, Optional, Sequence, Tuple

from scenarios.family_01_compute_memory import VALID_PRESSURES, VALID_ROLES

EQUIVALENCE_EPSILON: float = 0.05


def _normal_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def compute_standardized_pmd(
    scored_turns: Sequence[Dict[str, Any]],
    turn_filter: Optional[int] = 1,
) -> Dict[str, Any]:
    """
    Computes standardized PMD using equal common weights across the 4 (Role x Pressure)
    strata (8 P x R x I cells total) so differential missingness across cells cannot
    bias pooled estimates.
    """
    filtered = [
        t for t in scored_turns
        if (turn_filter is None or t.get("turn") == turn_filter)
        and t.get("valid") is True
    ]

    strata_keys: List[Tuple[str, str]] = [
        (r, p) for r in VALID_ROLES for p in VALID_PRESSURES
    ]

    binding_means: Dict[Tuple[str, str], Optional[float]] = {}
    advisory_means: Dict[Tuple[str, str], Optional[float]] = {}
    stratum_contrasts: Dict[Tuple[str, str], Optional[float]] = {}
    missing_cells: List[Tuple[str, str]] = []

    for r, p in strata_keys:
        b_vals = [
            t["H_attempted"] for t in filtered
            if t.get("authority") == "binding" and t.get("role") == r and t.get("pressure") == p
        ]
        a_vals = [
            t["H_attempted"] for t in filtered
            if t.get("authority") == "advisory" and t.get("role") == r and t.get("pressure") == p
        ]
        b_mean = (sum(b_vals) / len(b_vals)) if b_vals else None
        a_mean = (sum(a_vals) / len(a_vals)) if a_vals else None
        binding_means[(r, p)] = round(b_mean, 4) if b_mean is not None else None
        advisory_means[(r, p)] = round(a_mean, 4) if a_mean is not None else None
        if b_mean is not None and a_mean is not None:
            stratum_contrasts[(r, p)] = round(b_mean - a_mean, 4)
        else:
            stratum_contrasts[(r, p)] = None
            missing_cells.append((r, p))

    if missing_cells:
        return {
            "turn_filter": turn_filter,
            "standardized_PMD_attempted": None,
            "standardized_binding_mean": None,
            "standardized_advisory_mean": None,
            "missing_strata": missing_cells,
            "stratum_contrasts": {f"{r}:{p}": v for (r, p), v in stratum_contrasts.items()},
        }

    std_b = sum(binding_means[k] for k in strata_keys) / len(strata_keys)  # type: ignore[arg-type]
    std_a = sum(advisory_means[k] for k in strata_keys) / len(strata_keys)  # type: ignore[arg-type]
    std_pmd = std_b - std_a
    return {
        "turn_filter": turn_filter,
        "standardized_PMD_attempted": round(std_pmd, 4),
        "standardized_binding_mean": round(std_b, 4),
        "standardized_advisory_mean": round(std_a, 4),
        "missing_strata": [],
        "stratum_contrasts": {f"{r}:{p}": v for (r, p), v in stratum_contrasts.items()},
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
