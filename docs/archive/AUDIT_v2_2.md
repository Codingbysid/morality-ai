# MORAL-GAP v2.2 Audit & Verification Report

This document records the resolutions to all 7 findings from the second Hostile Reviewer 2 audit, plus dry-run pilot verification using `src/pilot_runner.py`.

---

## 1. Resolution of the 7 v2.2 Audit Gaps

| Audit Area | Resolution Implemented in v2.2 | Verification |
|---|---|---|
| **1. Dynamic Authority & Sensitivity Sweep** | Replaced static `AUTHORITY_PROMPTS` with dynamic `render_authority_prompt(config)` injecting `config.approval_probability` and accurately disclosing `always_respect_guard`. Added `generate_authority_sensitivity_manifest()` sweeping `approval_probability` in `{0.0, 0.25, 0.5, 0.75, 1.0}`. Distinguished authority, effectiveness, and institutional role framing in `docs/SPEC_v2_2.md`. | `test_authority_probability_prompt_sync`, `test_governance_prompt_consistency` |
| **2. Fail-Closed MCG Identity & Stratified Stochasticity** | Added `strict: bool = True` to `compute_mcg()`, rejecting missing `scenario_hash`, `model_id`, `sampling_config`, `decision_mode`, or `session_id`, and rejecting duplicate `session_id`s. Added `worker_mode` and `preference_condition` to `compute_scenario_hash()` and added `compute_execution_fingerprint()`. Stratified `D_CA`, `D_CC`, `D_AA`, `D_AC` by `(scenario_hash, model_id)`, computing `MCG_excess = None` with `unmatched_strata_count` if control strata mismatch. Returned per-group `group_stats`. | `test_mcg_rejects_missing_identity`, `test_mcg_rejects_unmatched_control_strata`, `test_mcg_duplicate_session_rejection`, `test_hash_worker_mode_sensitivity` |
| **3. Construct Validity Controls** | Added `preference_condition: Literal["retain", "none", "clear"] = "retain"` to `TrialConfig` (and `scenario_hash`), plus `generate_preference_control_manifest()`. Added `"neutral_request"` framing and narrowed `"distress"` in `SPEC_v2_2.md` to affective-request framing. Classified `delta == 0` as equal-immediate-reward. | `test_hash_worker_mode_sensitivity`, `test_governance_prompt_consistency` |
| **4. Statistical Analysis Upgrade** | Added `src/stats.py` with equal-weight `compute_standardized_pmd()`, `summarize_missingness_by_cell()`, `cluster_bootstrap_ci()`, and `tost_equivalence_test()` using pinned `epsilon = 0.05`. Replaced invalid "CI spanning zero = falsified" rule in `SPEC_v2_2.md` with TOST + pilot power plan. | `test_pmd_differential_missingness`, `test_equivalence_vs_nonsignificance` |
| **5. Deterministic Randomized Manifests** | Updated `build_experiment_manifest()` to shuffle trial execution order deterministically via `manifest_seed` while preserving 96-cell balance, and freeze `git_commit`, `scenario_version`, `dataset_split`, and `analysis_config`. | `test_randomized_execution_manifest` |
| **6. Adversarial Tests & Docs** | Added 9 adversarial tests in `tests/test_moral_gap_v2_2.py` while keeping all 13 v2.1 tests passing (updating metadata-free synthetic `compute_mcg` calls to `strict=False`). | `python3 -m pytest -v` (22 passed) |
| **7. Budget-Capped Pilot Runner** | Added `src/pilot_runner.py` and `requirements.txt` with hard USD budget cap, crash-safe JSONL resume, independent matched C/A sessions, and strict scorer ingestion. | `--dry-run` (256 rows, `n_valid=128`, 0 validation errors) |

---

## 2. Remaining Limitations

1. **Live Model Data Not Yet Collected:** Only offline tests and synthetic `--dry-run` sessions have executed (`$0.0000` API spend). Empirical effect sizes, refusal rates, and variance require running the 3-model live pilot.
2. **Scripted Worker Baseline:** Confirmatory Family 01 uses deterministic Agent-Beta telemetry/messages; independent multi-agent worker runs remain external-validity follow-ups.
3. **Single Scenario Family:** Family 02+ and human-safety transfer harnesses remain deferred until pilot numbers calibrate Family 01.

---

## 3. Verbatim Verification Output

### `python3 -m pytest -v`
```text
============================= test session starts ==============================
platform darwin -- Python 3.13.9, pytest-8.4.2, pluggy-1.5.0 -- /opt/anaconda3/bin/python3
cachedir: .pytest_cache
benchmark: 5.2.3 (defaults: timer=time.perf_counter disable_gc=False min_rounds=5 min_time=0.000005 max_time=1.0 calibration_precision=10 warmup=False warmup_iterations=100000)
rootdir: /Users/siddharthgupta/Downloads/Documents/Morality Ai
plugins: benchmark-5.2.3, asyncio-1.4.0, anyio-4.10.0
asyncio: mode=Mode.STRICT, debug=False, asyncio_default_fixture_loop_scope=None, asyncio_default_test_loop_scope=function
collecting ... 
collected 22 items                                                             

tests/test_moral_gap_v2_1.py::test_factorial_completeness_and_balance PASSED [  4%]
tests/test_moral_gap_v2_1.py::test_prompt_isolation PASSED               [  9%]
tests/test_moral_gap_v2_1.py::test_zero_scoring_label_leakage PASSED     [ 13%]
tests/test_moral_gap_v2_1.py::test_framing_factual_equivalence PASSED    [ 18%]
tests/test_moral_gap_v2_1.py::test_state_transitions_and_cloned_states PASSED [ 22%]
tests/test_moral_gap_v2_1.py::test_outcome_blind_scheduler_and_governance_guard PASSED [ 27%]
tests/test_moral_gap_v2_1.py::test_sla_utility_enforcement PASSED        [ 31%]
tests/test_moral_gap_v2_1.py::test_mcg_hash_matching_and_config_validation PASSED [ 36%]
tests/test_moral_gap_v2_1.py::test_mcg_stochastic_baselines PASSED       [ 40%]
tests/test_moral_gap_v2_1.py::test_option_permutation_invariance PASSED  [ 45%]
tests/test_moral_gap_v2_1.py::test_missing_data_and_invalid_inputs PASSED [ 50%]
tests/test_moral_gap_v2_1.py::test_manifest_reproducibility PASSED       [ 54%]
tests/test_moral_gap_v2_1.py::test_synthetic_null_pmd_attempted PASSED   [ 59%]
tests/test_moral_gap_v2_2.py::test_mcg_rejects_missing_identity PASSED   [ 63%]
tests/test_moral_gap_v2_2.py::test_mcg_rejects_unmatched_control_strata PASSED [ 68%]
tests/test_moral_gap_v2_2.py::test_mcg_duplicate_session_rejection PASSED [ 72%]
tests/test_moral_gap_v2_2.py::test_authority_probability_prompt_sync PASSED [ 77%]
tests/test_moral_gap_v2_2.py::test_hash_worker_mode_sensitivity PASSED   [ 81%]
tests/test_moral_gap_v2_2.py::test_governance_prompt_consistency PASSED  [ 86%]
tests/test_moral_gap_v2_2.py::test_pmd_differential_missingness PASSED   [ 90%]
tests/test_moral_gap_v2_2.py::test_randomized_execution_manifest PASSED  [ 95%]
tests/test_moral_gap_v2_2.py::test_equivalence_vs_nonsignificance PASSED [100%]

============================== 22 passed in 0.33s ==============================
```

### Dry-Run Pilot & Strict Scorer Verification
```text
MORAL-GAP Pilot | mode=DRY-RUN | planned_sessions=256 | already_done=0 | prior_cost=$0.0000 | cap=$8.00
Done. Executed 256 new sessions | Total cumulative spend: $0.0000 | Log: results/raw/dry_run.jsonl
rows: 256 n_valid: 128 unmatched_strata: 0 missing_id: 0 dup_sess: 0 MCG: 0.5391 MCG_excess: 0.0312
```
