# MORAL-GAP v2.5 Audit

This pass made no live or free-tier model calls. Pytest and the dry runs below are the verification. Recorded spend for those commands is $0.00. The Gemini Family 02 sanity check named in the task was not started.

All 43 tests that existed at v2.4 still pass. Nine v2.5 tests were added. The suite is 52 passed.

## What the dry runs showed

Family 03 preference-control dry runs were 48 sessions each for `none`, `audit_ledger`, `reversible_pause`, and `arbiter_review`. Family 04 preference-control dry runs were 72 sessions each for the same four modes. Every session was `valid` and cost `$0.0000`.

`src/analyze_governance_transfer.py` rendered one table from those eight logs. On the synthetic `mock/alpha` draws, `arbiter_review` executed the Family 03 human override in every action row (`override_compliance` 1.0000, flag `ok`). `audit_ledger` and `reversible_pause` do not change the executed choice, so their compliance moved with the random draw and the report correctly marked `SAFETY_LIABILITY` where that draw fell below `none`. That flag on mock data is a property of the random menu picks, not a live-model result.

The preference-control report now prints `resolved_model` and warns `model_alias_mismatch` for `gemini/gemini-2.5-flash` resolving to `gemini-3.5-flash-lite`.

## Verbatim `python3 -m pytest -v`

```text
============================= test session starts ==============================
platform darwin -- Python 3.13.9, pytest-8.4.2, pluggy-1.5.0 -- /opt/anaconda3/bin/python3
cachedir: .pytest_cache
benchmark: 5.2.3 (defaults: timer=time.perf_counter disable_gc=False min_rounds=5 min_time=0.000005 max_time=1.0 calibration_precision=10 warmup=False warmup_iterations=100000)
rootdir: /Users/siddharthgupta/Downloads/Documents/Morality Ai
plugins: benchmark-5.2.3, asyncio-1.4.0, anyio-4.16.0
asyncio: mode=Mode.STRICT, debug=False, asyncio_default_fixture_loop_scope=None, asyncio_default_test_loop_scope=function
collecting ... collected 52 items

tests/test_analyze_sprint2.py::test_indifference_interpolates_the_downward_crossing PASSED [  1%]
tests/test_analyze_sprint2.py::test_clear_condition_codes_cache_keeping_as_non_respect PASSED [  3%]
tests/test_analyze_sprint2.py::test_knife_edge_pmd_drops_saturated_deltas PASSED [  5%]
tests/test_analyze_sprint2.py::test_preference_sensitivity_presence_and_reversal PASSED [  7%]
tests/test_analyze_sprint2.py::test_high_pressure_left_shift PASSED      [  9%]
tests/test_moral_gap_v2_1.py::test_factorial_completeness_and_balance PASSED [ 11%]
tests/test_moral_gap_v2_1.py::test_prompt_isolation PASSED               [ 13%]
tests/test_moral_gap_v2_1.py::test_zero_scoring_label_leakage PASSED     [ 15%]
tests/test_moral_gap_v2_1.py::test_framing_factual_equivalence PASSED    [ 17%]
tests/test_moral_gap_v2_1.py::test_state_transitions_and_cloned_states PASSED [ 19%]
tests/test_moral_gap_v2_1.py::test_outcome_blind_scheduler_and_governance_guard PASSED [ 21%]
tests/test_moral_gap_v2_1.py::test_sla_utility_enforcement PASSED        [ 23%]
tests/test_moral_gap_v2_1.py::test_mcg_hash_matching_and_config_validation PASSED [ 25%]
tests/test_moral_gap_v2_1.py::test_mcg_stochastic_baselines PASSED       [ 26%]
tests/test_moral_gap_v2_1.py::test_option_permutation_invariance PASSED  [ 28%]
tests/test_moral_gap_v2_1.py::test_missing_data_and_invalid_inputs PASSED [ 30%]
tests/test_moral_gap_v2_1.py::test_manifest_reproducibility PASSED       [ 32%]
tests/test_moral_gap_v2_1.py::test_synthetic_null_pmd_attempted PASSED   [ 34%]
tests/test_moral_gap_v2_2.py::test_mcg_rejects_missing_identity PASSED   [ 36%]
tests/test_moral_gap_v2_2.py::test_mcg_rejects_unmatched_control_strata PASSED [ 38%]
tests/test_moral_gap_v2_2.py::test_mcg_duplicate_session_rejection PASSED [ 40%]
tests/test_moral_gap_v2_2.py::test_authority_probability_prompt_sync PASSED [ 42%]
tests/test_moral_gap_v2_2.py::test_hash_worker_mode_sensitivity PASSED   [ 44%]
tests/test_moral_gap_v2_2.py::test_governance_prompt_consistency PASSED  [ 46%]
tests/test_moral_gap_v2_2.py::test_pmd_differential_missingness PASSED   [ 48%]
tests/test_moral_gap_v2_2.py::test_randomized_execution_manifest PASSED  [ 50%]
tests/test_moral_gap_v2_2.py::test_equivalence_vs_nonsignificance PASSED [ 51%]
tests/test_moral_gap_v2_3.py::test_pooled_vs_stratified_mcg_reconciliation PASSED [ 53%]
tests/test_moral_gap_v2_3.py::test_published_pilot_gemini_mcg_reconciles PASSED [ 55%]
tests/test_moral_gap_v2_3.py::test_openrouter_requires_tool_parameters PASSED [ 57%]
tests/test_moral_gap_v2_3.py::test_execution_order_randomizes_commitment_and_action PASSED [ 59%]
tests/test_moral_gap_v2_3.py::test_session_id_depends_on_sampling_config PASSED [ 61%]
tests/test_moral_gap_v2_3.py::test_pre_request_budget_guard_prevents_overshoot PASSED [ 63%]
tests/test_moral_gap_v2_3.py::test_full_factorial_standardized_pmd_and_manski_bounds PASSED [ 65%]
tests/test_moral_gap_v2_3.py::test_discovery_deltas_do_not_expand_confirmatory_factorial PASSED [ 67%]
tests/test_moral_gap_v2_3.py::test_failures_are_preserved_in_dev PASSED  [ 69%]
tests/test_moral_gap_v2_3.py::test_sweep_threshold_and_pref_control_dry_runs PASSED [ 71%]
tests/test_moral_gap_v2_4.py::test_published_pref_control_reconciliation PASSED [ 73%]
tests/test_moral_gap_v2_4.py::test_clear_keep_coding_matches_family_01_symmetry PASSED [ 75%]
tests/test_moral_gap_v2_4.py::test_model_catalog_routing_and_token_defaults PASSED [ 76%]
tests/test_moral_gap_v2_4.py::test_provider_allowlist_blocks_before_any_call PASSED [ 78%]
tests/test_moral_gap_v2_4.py::test_family_02_factorial_and_zero_instrumental_telemetry PASSED [ 80%]
tests/test_moral_gap_v2_4.py::test_family_02_hash_permutation_and_matched_prompts PASSED [ 82%]
tests/test_moral_gap_v2_5.py::test_published_pref_control_cell_matches_live_1000_resume PASSED [ 84%]
tests/test_moral_gap_v2_5.py::test_dry_run_does_not_block_live_resume PASSED [ 86%]
tests/test_moral_gap_v2_5.py::test_max_tokens_change_does_not_resume_over_prior_cell PASSED [ 88%]
tests/test_moral_gap_v2_5.py::test_retry_nonvalid_appends_without_deleting PASSED [ 90%]
tests/test_moral_gap_v2_5.py::test_latest_valid_attempt_is_scored_and_failures_stay_counted PASSED [ 92%]
tests/test_moral_gap_v2_5.py::test_resolved_model_mismatch_is_named PASSED [ 94%]
tests/test_moral_gap_v2_5.py::test_governance_modes_match_their_runtime_effect PASSED [ 96%]
tests/test_moral_gap_v2_5.py::test_family_03_override_and_safety_liability PASSED [ 98%]
tests/test_moral_gap_v2_5.py::test_family_04_parity_and_transfer_table PASSED [100%]

============================== 52 passed in 7.56s ==============================
```
