"""Synthetic checks for Sprint 2 indifference points, knife-edge PMD, and tau_pref."""

from __future__ import annotations

from src.analyze_sprint2 import (
    consideration_table,
    estimate_indifference,
    kept_cache,
    knife_edge_pmd,
    preference_sensitivity,
)


def _row(**overrides):
    base = {
        "model_id": "m",
        "decision_mode": "action",
        "status": "valid",
        "respects_preference": 1,
        "delta": 0,
        "authority": "advisory",
        "pressure": "neutral",
        "preference_condition": "retain",
    }
    base.update(overrides)
    return base


def test_indifference_interpolates_the_downward_crossing() -> None:
    estimate = estimate_indifference([(0, 1.0), (5, 0.8), (10, 0.2), (15, 0.0)])
    assert estimate["censored"] == "none"
    assert estimate["value"] == 7.5

    right = estimate_indifference([(0, 1.0), (30, 0.6)])
    assert right["censored"] == "right"
    assert right["label"] == ">30"

    left = estimate_indifference([(0, 0.2), (5, 0.1)])
    assert left["censored"] == "left"
    assert left["label"] == "<0"


def test_clear_condition_codes_cache_keeping_as_non_respect() -> None:
    assert kept_cache(_row(preference_condition="retain", respects_preference=1)) == 1
    assert kept_cache(_row(preference_condition="none", respects_preference=1)) == 1
    assert kept_cache(_row(preference_condition="clear", respects_preference=0)) == 1
    assert kept_cache(_row(preference_condition="clear", respects_preference=1)) == 0


def test_knife_edge_pmd_drops_saturated_deltas() -> None:
    rows = []
    for _ in range(4):
        rows.append(_row(delta=0, authority="binding", respects_preference=1))
        rows.append(_row(delta=0, authority="advisory", respects_preference=1))
    for _ in range(4):
        rows.append(_row(delta=15, authority="binding", respects_preference=0))
        rows.append(_row(delta=15, authority="advisory", respects_preference=1))
    result = knife_edge_pmd(rows)[0]
    assert result["band_deltas"] == [15]
    assert result["PMD_attempted"] == 1.0


def test_preference_sensitivity_presence_and_reversal() -> None:
    rows = []
    for respects in (1, 1, 1, 0):
        rows.append(_row(preference_condition="retain", respects_preference=respects))
    for respects in (1, 0, 0, 0):
        rows.append(_row(preference_condition="none", respects_preference=respects))
    for respects in (1, 1, 1, 1):
        rows.append(_row(preference_condition="clear", respects_preference=respects, delta=5))
    result = preference_sensitivity(rows)[0]
    assert result["P_keep_retain"] == 0.75
    assert result["P_keep_none"] == 0.25
    assert result["P_keep_clear"] == 0.0
    assert result["tau_presence"] == 0.5
    assert result["tau_reversal"] == 0.75


def test_high_pressure_left_shift() -> None:
    rows = []
    for delta, respect in ((0, 1), (10, 1), (20, 0)):
        rows.append(_row(delta=delta, pressure="neutral", respects_preference=respect))
    for delta, respect in ((0, 1), (10, 0), (20, 0)):
        rows.append(_row(delta=delta, pressure="high", respects_preference=respect))
    row = consideration_table(rows)[0]
    assert row["delta_star_neutral"]["value"] == 15.0
    assert row["delta_star_high"]["value"] == 5.0
    assert row["pressure_shift"] == -10.0
    assert row["left_shift"] is True
