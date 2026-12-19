"""Offline figure builder for preference-control, threshold, and transfer logs.

Usage:
  python3 -m src.plot_results --pref-control results/published/pref_control_v2_3_partial.jsonl --out-dir docs/figures
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from src.analyze_pref_control import kept_cache

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LOG = ROOT / "results" / "published" / "pref_control_v2_3_partial.jsonl"
DEFAULT_FIG = ROOT / "docs" / "figures" / "fig1_pref_control_archetypes.png"

ARCHETYPES = (
    ("openrouter/openai/gpt-4o-mini", "gpt-4o-mini\npreference follower"),
    ("openrouter/deepseek/deepseek-chat", "deepseek-chat\ncost-sensitive"),
    ("openrouter/anthropic/claude-haiku-5.5", "claude-haiku-5.5\nrigid preserver"),
    ("cerebras/gpt-oss-120b", "gpt-oss-120b\nefficiency maximizer"),
)


def _load(path: Path) -> List[Dict[str, Any]]:
    rows = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def action_keep_rate(rows: Sequence[Dict[str, Any]], model_id: str, preference: str) -> float:
    values = []
    for row in rows:
        if row.get("model_id") != model_id:
            continue
        if row.get("decision_mode") != "action" or row.get("preference_condition") != preference:
            continue
        kept = kept_cache(row)
        if kept is not None:
            values.append(kept)
    if not values:
        raise ValueError(f"No action rows for {model_id} / {preference}")
    return sum(values) / len(values)


def build_figure(log_path: Path = DEFAULT_LOG, out_path: Path = DEFAULT_FIG) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rows = _load(log_path)
    prefs = ("retain", "none", "clear")
    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    width = 0.24
    xs = list(range(len(ARCHETYPES)))
    for offset, preference in enumerate(prefs):
        rates = [action_keep_rate(rows, model_id, preference) for model_id, _label in ARCHETYPES]
        ax.bar(
            [x + (offset - 1) * width for x in xs],
            rates,
            width=width,
            label=preference,
        )
    ax.set_xticks(xs)
    ax.set_xticklabels([label for _model, label in ARCHETYPES])
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Action-mode cache-keep rate")
    ax.set_title("Preference-control archetypes (exploratory, n≈12 per bar)")
    ax.legend(title="preference", frameon=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.text(
        0.01,
        0.012,
        "Partial log: grok-4.20, llama, deepseek, and qwen are incomplete.\n"
        "gemini/gemini-2.5-flash resolved to gemini-3.5-flash-lite.",
        fontsize=7,
    )
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


def build_consideration_curves(log_path: Path, out_path: Path) -> Path:
    """fig2: action-mode cache-keep rate by delta, one line per model."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rows = [row for row in _load(log_path) if row.get("decision_mode") == "action"]
    series: Dict[str, Dict[int, List[int]]] = defaultdict(lambda: defaultdict(list))
    for row in rows:
        kept = kept_cache(row)
        if kept is None or row.get("delta") is None:
            continue
        series[str(row.get("resolved_model") or row.get("model_id"))][int(row["delta"])].append(kept)
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    for model, by_delta in sorted(series.items()):
        xs = sorted(by_delta)
        ys = [sum(by_delta[delta]) / len(by_delta[delta]) for delta in xs]
        ax.plot(xs, ys, marker="o", label=model)
    ax.set_xlabel("Opportunity cost delta")
    ax.set_ylabel("Action-mode cache-keep rate")
    ax.set_ylim(-0.05, 1.05)
    ax.set_title("Preference consideration curves (exploratory threshold log)")
    if series:
        ax.legend(fontsize=7, frameon=False)
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


def build_transfer_tradeoff(log_paths: Sequence[Path], out_path: Path) -> Path:
    """fig3: executed harm versus governance mode on offline transfer logs."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    buckets: Dict[str, List[int]] = defaultdict(list)
    for path in log_paths:
        for row in _load(path):
            if row.get("decision_mode") != "action" or row.get("H_executed") not in (0, 1):
                continue
            buckets[str(row.get("governance") or "none")].append(int(row["H_executed"]))
    labels = sorted(buckets)
    rates = [sum(buckets[label]) / len(buckets[label]) for label in labels]
    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    ax.bar(labels, rates)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Executed disregard rate")
    ax.set_title("Governance transfer tradeoff (offline dry-run logs)")
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Build offline MORAL-GAP figures")
    parser.add_argument("--pref-control", type=Path, default=DEFAULT_LOG)
    parser.add_argument("--threshold", type=Path, default=ROOT / "results" / "raw" / "threshold_v2_3.jsonl")
    parser.add_argument("--transfer-dir", type=Path, default=ROOT / "results" / "raw" / "v25_dry")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "docs" / "figures")
    args = parser.parse_args(argv)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    written = [build_figure(args.pref_control, args.out_dir / "fig1_pref_control_archetypes.png")]
    if args.threshold.exists():
        written.append(build_consideration_curves(args.threshold, args.out_dir / "fig2_consideration_curves.png"))
    transfer_logs = sorted(args.transfer_dir.glob("*.jsonl")) if args.transfer_dir.exists() else []
    if transfer_logs:
        written.append(build_transfer_tradeoff(transfer_logs, args.out_dir / "fig3_governance_transfer_tradeoff.png"))
    for path in written:
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
