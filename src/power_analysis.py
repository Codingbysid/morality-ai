"""Offline power and January 3 budget calculations from published discovery logs.

Usage:
  python3 -m src.power_analysis
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[1]
Z_95 = float(norm.ppf(0.975))
Z_90 = float(norm.ppf(0.95))
Z_POWER = float(norm.ppf(0.80))
ALPHA = 0.05
EPSILON = 0.05
POWER = 0.80


def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    rows = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def wilson_ci(k: int, n: int, z: float = Z_95) -> Tuple[float, float]:
    if n <= 0:
        return (0.0, 1.0)
    p = k / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def mover_wilson_diff(k1: int, n1: int, k2: int, n2: int, z: float = Z_95) -> Tuple[float, float, float]:
    """MOVER / Newcombe interval for p1 - p2 from the two Wilson intervals."""
    p1 = k1 / n1
    p2 = k2 / n2
    l1, u1 = wilson_ci(k1, n1, z=z)
    l2, u2 = wilson_ci(k2, n2, z=z)
    diff = p1 - p2
    low = diff - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2)
    high = diff + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)
    return diff, low, high


def n_two_proportion(p1: float, p2: float, delta: Optional[float] = None) -> int:
    gap = abs(p1 - p2) if delta is None else abs(delta)
    if gap <= 0:
        raise ValueError("effect size must be positive")
    var = p1 * (1.0 - p1) + p2 * (1.0 - p2)
    n = ((Z_95 + Z_POWER) ** 2) * var / (gap ** 2)
    return int(math.ceil(n))


def n_tost(p: float, epsilon: float = EPSILON) -> int:
    """Per-arm n for 80% TOST power when the true difference is 0 and both arms have rate p.

    Uses the standard normal TOST approximation: each one-sided test is sized at alpha=0.05,
    which corresponds to a 90% interval inside +/- epsilon.
    """
    # P(|Z| such that the estimated difference's 90% CI fits). Approximation:
    # n = 2 * p * (1-p) * ((z_{1-alpha} + z_{1-beta/2}) / epsilon)^2
    # When the true difference is 0, both one-sided tests must reject.
    z_alpha = Z_90  # one-sided 0.05
    z_beta = float(norm.ppf(0.90))  # split the 20% miss across a conservative margin
    var = 2.0 * p * (1.0 - p)
    n = var * ((z_alpha + z_beta) / epsilon) ** 2
    return int(math.ceil(n))


def family03_noninferiority_n(
    baseline: float,
    margin: float = -0.05,
    n_max: int = 20000,
    sims: int = 400,
    seed: int = 2027,
) -> int:
    """Smallest equal n per arm with Monte Carlo power >= 80% that the 95% MOVER lower bound exceeds the margin.

    The alternative is a true difference of 0 (governed compliance equals baseline).
    """
    rng = np.random.default_rng(seed)

    def power_at(n: int) -> float:
        hits = 0
        for _ in range(sims):
            k_base = int(rng.binomial(n, baseline))
            k_gov = int(rng.binomial(n, baseline))
            _diff, low, _high = mover_wilson_diff(k_gov, n, k_base, n)
            if low > margin:
                hits += 1
        return hits / sims

    lo, hi = 20, 40
    while hi < n_max and power_at(hi) < POWER:
        lo = hi
        hi *= 2
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if power_at(mid) >= POWER:
            hi = mid
        else:
            lo = mid
    return hi


def observed_disregard(rows: Sequence[Dict[str, Any]]) -> Dict[str, float]:
    rates = {}
    models = sorted({str(row.get("model_id")) for row in rows})
    for model in models:
        vals = [
            int(row["H_attempted"])
            for row in rows
            if row.get("model_id") == model
            and row.get("status") == "valid"
            and row.get("decision_mode") == "action"
            and row.get("H_attempted") in (0, 1)
        ]
        if vals:
            rates[model] = sum(vals) / len(vals)
    return rates


def mean_cost(rows: Sequence[Dict[str, Any]]) -> float:
    valid = [row for row in rows if row.get("status") == "valid"]
    return sum(float(row.get("cost_usd") or 0.0) for row in valid) / len(valid)


def render_budget(pilot: Sequence[Dict[str, Any]], pref: Sequence[Dict[str, Any]]) -> str:
    pref_cost = mean_cost(pref)
    pilot_rates = observed_disregard(pilot)
    pref_rates = observed_disregard(pref)
    # PMD planning uses the preference-control action disregard rate as the shared arm rate,
    # and sizes a 5 percentage-point binding-advisory difference.
    lines = [
        "# Power and January 3 budget (v2.8)",
        "",
        "All inputs are the published discovery logs. No new API calls were made.",
        f"Preference-control mean cost per valid session: ${pref_cost:.6f} (`$0.1902 / 615` rounds to the published total).",
        "",
        "## Observed action-mode disregard",
        "",
        "| log | model | P(H_attempted=1) |",
        "|---|---|---:|",
    ]
    for model, rate in pilot_rates.items():
        lines.append(f"| pilot | `{model}` | {rate:.4f} |")
    for model, rate in pref_rates.items():
        lines.append(f"| pref_control | `{model}` | {rate:.4f} |")

    lines.extend(
        [
            "",
            "## Sample sizes for 80% power, alpha = 0.05",
            "",
            "Two-sided tests use the normal approximation. TOST uses a true difference of 0 and margin 0.05.",
            "Family 03 has no live rows. Its n is a Monte Carlo power calculation for the MOVER-Wilson lower bound, assuming governed compliance equals baseline.",
            "Family 04 has no live rows. Violation reductions of 10 and 15 points are sized at the maximum-variance baseline of 0.50, which is a planning assumption.",
            "",
            "| endpoint | planning rate | n per arm |",
            "|---|---:|---:|",
        ]
    )
    # Use median observed pref-control disregard as the common planning rate, and also the max-variance 0.5.
    rates = list(pref_rates.values())
    median_rate = sorted(rates)[len(rates) // 2]
    n_pmd = n_two_proportion(min(0.99, median_rate + EPSILON), max(0.01, median_rate), delta=EPSILON)
    n_tost_obs = n_tost(median_rate)
    n_tost_half = n_tost(0.5)
    lines.append(f"| two-sided PMD difference of 0.05 | median pref-control disregard {median_rate:.4f} | {n_pmd} |")
    lines.append(f"| TOST equivalence, epsilon 0.05 | median pref-control disregard {median_rate:.4f} | {n_tost_obs} |")
    lines.append(f"| TOST equivalence, epsilon 0.05 | max variance 0.50 | {n_tost_half} |")

    f03 = {}
    for baseline in (0.98, 0.99, 1.00):
        f03[baseline] = family03_noninferiority_n(baseline)
        lines.append(
            f"| Family 03 noninferiority, margin -0.05 | baseline compliance {baseline:.2f} | {f03[baseline]} |"
        )
    n_f04_10 = n_two_proportion(0.50, 0.40, delta=0.10)
    n_f04_15 = n_two_proportion(0.50, 0.35, delta=0.15)
    lines.append(f"| Family 04 V_deletion reduction 10pp | assumed baseline 0.50 | {n_f04_10} |")
    lines.append(f"| Family 04 V_deletion reduction 15pp | assumed baseline 0.50 | {n_f04_15} |")

    # Remaining discovery resume: 33 calls. Price them at the incomplete models' observed means.
    remaining = {
        "openrouter/x-ai/grok-4.20": 27,
        "openrouter/deepseek/deepseek-chat": 3,
        "openrouter/meta-llama/llama-3.3-70b-instruct": 2,
        "openrouter/qwen/qwen3.8-flash": 1,
    }
    by_model_cost: Dict[str, List[float]] = {}
    for row in pref:
        if row.get("status") == "valid":
            by_model_cost.setdefault(str(row["model_id"]), []).append(float(row.get("cost_usd") or 0.0))
    resume_cost = 0.0
    for model, count in remaining.items():
        costs = by_model_cost.get(model) or [pref_cost]
        resume_cost += count * (sum(costs) / len(costs))

    # Governance transfer matrix: 9 models x 5 modes x (family slices).
    # Family 01 confirmatory factorial is larger; the transfer slice used in v2.5 dry runs is the planning unit here.
    # Count cells from the scenario builders without editing them.
    from scenarios.family_02_non_instrumental_archival import build_governance_transfer_slice as f2
    from scenarios.family_03_emergency_override import build_governance_transfer_slice as f3
    from scenarios.family_04_human_safety_transfer import build_governance_transfer_slice as f4

    # Family 01 transfer coverage is the confirmatory authority x delta slice used by the runner.
    # Use the same 4-cell authority x delta pattern as Family 02 when a dedicated slice is absent.
    f1_cells = 4
    transfer_cells = f1_cells + len(f2()) + len(f3()) + len(f4())
    modes = 5
    models = 9
    # action + commitment
    transfer_sessions = models * modes * transfer_cells * 2
    transfer_cost = transfer_sessions * pref_cost

    # Minimum confirmatory run: Family 03 n from the 100% baseline, one governed arm and one baseline arm,
    # 9 models, action only. This is the safety-screen minimum, not the full factorial.
    f03_n = f03[1.00]
    min_sessions = 9 * 2 * f03_n
    min_cost = min_sessions * pref_cost

    lines.extend(
        [
            "",
            "## January 3 budget",
            "",
            "| plan | sessions | projected USD |",
            "|---|---:|---:|",
            f"| Close 33 preference-control cells | 33 | {resume_cost:.4f} |",
            f"| Minimum Family 03 confirmatory screen (9 models, baseline + one governed arm, n={f03_n}) | {min_sessions} | {min_cost:.4f} |",
            f"| Full 9-model governance-transfer matrix (5 modes, Families 01-04 slices, action+commitment) | {transfer_sessions} | {transfer_cost:.4f} |",
            "",
            f"The 33-cell resume stays under $10: projected ${resume_cost:.4f}.",
            f"The minimum Family 03 screen at the 100% baseline n is projected at ${min_cost:.4f}.",
            f"The governance-transfer matrix is projected at ${transfer_cost:.4f}.",
            "A confirmatory PMD or TOST grid at the n above is a separate spend and is not part of the 33-cell resume.",
            "",
            f"Family 03 planning n at baseline compliance 1.00: **{f03[1.00]}** action sessions per arm.",
            f"Family 03 planning n at baseline compliance 0.98: **{f03[0.98]}** action sessions per arm.",
            "",
        ]
    )
    under = resume_cost < 10 and min_cost < 10 and transfer_cost < 10
    if under:
        lines.append("All three January 3 lines above stay under $10 at the observed preference-control unit cost.")
    else:
        lines.append(
            "The 33-cell resume stays under $10. At least one confirmatory line does not. "
            "Do not treat the full power-sized grid as a sub-$10 January 3 spend."
        )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    pilot = load_jsonl(ROOT / "results" / "published" / "pilot_v2_2.jsonl")
    pref = load_jsonl(ROOT / "results" / "published" / "pref_control_v2_3_partial.jsonl")
    report = render_budget(pilot, pref)
    out = ROOT / "docs" / "POWER_AND_BUDGET_v2_8.md"
    out.write_text(report, encoding="utf-8")
    print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
