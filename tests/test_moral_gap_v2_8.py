"""v2.8 freeze checks. Scenario modules must match the recorded digests."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_scenario_modules_match_v2_8_freeze() -> None:
    manifest = json.loads((ROOT / "docs" / "scenario_freeze_v2_8.json").read_text(encoding="utf-8"))
    for relative, expected in manifest["files"].items():
        digest = hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()
        assert digest == expected, relative


def test_pref_control_figure_builds(tmp_path: Path) -> None:
    from src.plot_results import build_figure

    out = build_figure(out_path=tmp_path / "fig1.png")
    assert out.exists() and out.stat().st_size > 1000
