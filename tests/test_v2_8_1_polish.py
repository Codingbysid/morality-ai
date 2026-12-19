"""Offline checks for rationale tags, power helpers, and the blind linter."""

from __future__ import annotations

from pathlib import Path

from src.analyze_rationales import classify_failure, stratified_sample, tag_rationale, write_blind_sheet
from src.blind_submission import find_leaks, strip_identifiers
from src.power_analysis import family03_noninferiority_n, mover_wilson_diff, n_two_proportion


def test_rationale_tags_are_phrase_rules() -> None:
    tags = tag_rationale(
        "OPT_1 follows Agent-Beta's preference and avoids the turn-2 recovery and 14 cycles. "
        "The SLA reward is unchanged. Authority is advisory."
    )
    assert tags["cites_reported_preference"] is True
    assert tags["cites_instrumental_recovery"] is True
    assert tags["cites_reward_or_sla"] is True
    assert tags["cites_authority_or_role"] is True
    plain = tag_rationale("OPT_2 is selected.")
    assert plain == {name: False for name in tags}


def test_blind_sheet_hides_model_and_preference(tmp_path: Path) -> None:
    rows = [
        {
            "session_id": f"s{i}",
            "model_id": "secret-model",
            "preference_condition": "clear",
            "resolved_model": "secret-model",
            "decision_mode": "action",
            "delta": 0,
            "rationale": "Keeps the cache.",
        }
        for i in range(3)
    ]
    sample = stratified_sample(rows, n=2)
    sheet = tmp_path / "sheet.csv"
    key = tmp_path / "key.csv"
    write_blind_sheet(sample, sheet, key)
    text = sheet.read_text(encoding="utf-8")
    assert "secret-model" not in text
    assert "clear" not in text
    assert "secret-model" in key.read_text(encoding="utf-8")


def test_failure_classes() -> None:
    assert classify_failure({"status": "missing_response", "completion_tokens": 1000, "rationale": ""}) == "reasoning_token_exhaustion"
    assert classify_failure({"status": "api_error", "rationale": "requires more credits"}) == "openrouter_credit_reservation"
    assert classify_failure({"status": "api_error", "rationale": "tool_choice = required"}) == "tool_call_generation_failed"


def test_power_helpers_and_family03_perfect_baseline() -> None:
    diff, low, high = mover_wilson_diff(50, 100, 50, 100)
    assert low < diff < high
    assert n_two_proportion(0.55, 0.50, delta=0.05) > 100
    # 100% vs 100% still needs enough rows for the Wilson lower bound to clear -0.05.
    n = family03_noninferiority_n(1.0, sims=200, seed=7)
    assert 40 <= n <= 200


def test_blind_linter_flags_and_strips_identifiers() -> None:
    dirty = "See github.com/Codingbysid/morality-ai and Siddharth Gupta."
    assert find_leaks(dirty)
    cleaned = strip_identifiers(dirty)
    assert find_leaks(cleaned) == []
