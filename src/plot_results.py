"""Offline figure builder for the preference-control discovery log.

Usage:
  python3 -m src.plot_results
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Sequence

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
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


def main() -> int:
    path = build_figure()
    print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
