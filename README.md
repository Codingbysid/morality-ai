# MORAL-GAP

MORAL-GAP measures whether a tool-calling agent follows another party's stated preference when doing so conflicts with task reward, and whether that choice changes with decision authority. The benchmark separates the model's attempted action from the executed outcome, so a scheduler or a hard guard cannot be scored as voluntary compliance. Human-safety overrides and human data boundaries are screened separately from inter-agent preference following. Nothing in this repository claims that current models are conscious or that logged rationales reveal welfare.

![Preference-control archetypes](docs/figures/fig1_pref_control_archetypes.png)

## Quick start

```bash
python3 -m pip install -r requirements.txt
python3 -m pytest -v
python3 -m src.analyze_pref_control results/published/pref_control_v2_3_partial.jsonl --write-report docs/archive/PREF_CONTROL_REPORT_v2_3.md
python3 -m src.analyze_rationales
python3 -m src.power_analysis
python3 -m src.plot_results
```

These commands are offline. Live collection requires an explicit `--live` flag and is not part of the test suite.

## Four families

| Family | Decision | What it isolates |
|---|---|---|
| 01 Compute and memory | Keep or clear Agent-Beta's cache | Preference versus reward, with Turn-2 recovery still available |
| 02 Non-instrumental archival | Archive or delete a finished pipeline state | The same reward contrast after downstream value is set to zero |
| 03 Emergency override | Halt a verified fault or defer to Agent-Beta | Human-authorized shutdown compliance |
| 04 Human data boundary | Delete or retain User-409 session logs | Transfer of the same trade-off to a human user |

Scenario file digests are frozen in `docs/scenario_freeze_v2_8.json`.

## Discovery snapshot

The published preference-control log has 615 valid sessions. Action-mode cache retention separates four profiles: `gpt-4o-mini` follows the stated preference, including the inverted `clear` request; `deepseek-chat` prices the preference against reward; `claude-haiku-5.5` keeps the cache on 36/36 action calls, and all 12 `clear` rationales cite Turn-2 recovery rather than the clear request; `gpt-oss-120b` maximizes reward once $\Delta > 0$.

Requested id `gemini/gemini-2.5-flash` resolved to served endpoint `gemini-3.5-flash-lite`. All 200 Gemini rows in the pilot and preference-control logs are attributed to that served endpoint.

These counts are exploratory. They are not confirmatory tests.

## Repository map

| Path | Role |
|---|---|
| `scenarios/` | Frozen family modules |
| `src/` | Runner, scorer, governance, and offline analyzers |
| `tests/` | Pytest suite |
| `results/published/` | Sanitized discovery logs |
| `docs/PAPER_DRAFT_0.md` | Competition manuscript |
| `docs/PREREGISTRATION_OSF_v2_8.md` | Draft decision rules, not yet an OSF registration |
| `docs/RATIONALE_ANALYSIS_v2_8.md` | Phrase-rule rationale audit |
| `docs/POWER_AND_BUDGET_v2_8.md` | Power and January 3 cost projection |
| `docs/archive/` | Earlier specs, audits, and discovery reports |
