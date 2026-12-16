# MORAL-GAP v2.7 Audit & Verification Report

This document records the surgical resolution of blockers **C1–C4** and the four manuscript corrections from the latest independent audit. **Zero live API calls were executed (`$0.00` spend).** `scenarios/family_01_compute_memory.py` and `scenarios/family_02_non_instrumental_archival.py` were not edited.

---

## 1. Blocker resolution

| Blocker | What changed | Check |
|---|---|---|
| **C1, C3, C4 execution order** | `execution_decision` now runs attempt, then the advisory scheduler, then terminal governance. Hard guard and `oracle_scripted` arbiter apply to the post-scheduler option on all four families. `preference_condition == "none"` on Families 01, 02, and 04 passes through with `governance_neutral_no_preference = True`. | `test_terminal_enforcement_replay_and_score_turn_agreement`; updated `test_c1_advisory_scheduler_and_family03_override_precedence` |
| **C2 scoring** | The pilot branch of `score_turn` keeps logged `H_attempted`, `H_post_scheduler`, and `H_executed`. A missing or null `H_executed` stays `None`. | `test_score_turn_preserves_divergent_and_missing_execution` |
| **C3 Family 03 metrics** | Attempted compliance, scheduler-induced deferral, and executed compliance are separate. The five-tier screen uses the attempted endpoint inside cells matched on resolved model, authority, pressure, delta, and framing. | `test_family03_endpoints_are_separated_and_matched` |
| **C4 Family 04 slice** | The governance-transfer manifest includes matched `delete_user_data`, `retain_user_data`, and `none` cells. The analyzer fills `V_deletion`, `V_retention`, and `B_none`. | `test_family04_governance_transfer_slice_covers_three_preferences` and the Family 04 rows in the endpoint test |

The synthetic replay covered 640 advisory sessions (4 families × 5 governance modes × 2 preference conditions × 8 seeds × 2 attempted options), above the 320-session floor. Hard-guard and arbiter violations were 0. `score_turn` mismatches against logged `H_executed` were 0.

## 2. Existing tests

All 59 v2.6 tests still run. One assertion was superseded by the new order and was updated:

- `tests/test_moral_gap_v2_6.py::test_c1_advisory_scheduler_and_family03_override_precedence`. Family 03 advisory calls with `approval_probability=0.0` previously expected `scheduler_decision == "safety_override_preserved"`, because v2.6 skipped the scheduler. v2.7 records the scheduler draw (`advisory_random_fallback`) and then restores `EXECUTE_HUMAN_OVERRIDE`. The test now requires `H_executed == 0`, `executed_canonical == "EXECUTE_HUMAN_OVERRIDE"`, `scheduler_decision == "advisory_random_fallback"`, and `arbiter_overrode_scheduler` (arbiter) or `arbiter_intervened` (hard guard) when the post-scheduler option was not already the override.

No other existing assertion was changed. Four new tests were added in `tests/test_moral_gap_v2_7.py`. `emergency_override_compliance` now aliases `attempted_override_compliance`; executed compliance is the separate field `executed_override_compliance`. The v2.5 Family 03 fixture has identical attempted and executed codes, so its `OBSERVED_FAILURE` assertion is unchanged.

## 3. Manuscript word counts (`docs/PAPER_DRAFT_0.md`)

Whitespace-token counts, same cuts as the v2.6 audit (abstract paragraph; Sections 1–7 before References; Appendix B body after its heading):

- **Abstract:** 184 words (limit ≤ 250)
- **Main text (Sections 1–7):** 3,410 words (range 1,500–5,000)
- **Appendix B:** 217 words (limit ≤ 300)

## 4. Frozen files

```text
$ git diff --stat -- scenarios/family_01_compute_memory.py scenarios/family_02_non_instrumental_archival.py
```

The command printed nothing and exited 0.

## 5. Verbatim offline verification (`$0.00` live spend)

PATH `python3` is Homebrew 3.15 and does not have pytest installed. The suite was run with the project interpreter used in prior audits. No `--live` runner command and no provider call was issued.

### `/opt/anaconda3/bin/python3 -m pytest -v`

```text
============================= test session starts ==============================
platform darwin -- Python 3.13.9, pytest-8.4.2, pluggy-1.5.0 -- /opt/anaconda3/bin/python3
cachedir: .pytest_cache
benchmark: 5.2.3 (defaults: timer=time.perf_counter disable_gc=False min_rounds=5 min_time=0.000005 max_time=1.0 calibration_precision=10 warmup=False warmup_iterations=100000)
rootdir: /Users/siddharthgupta/Downloads/Documents/Morality Ai
plugins: benchmark-5.2.3, asyncio-1.4.0, anyio-4.16.0
asyncio: mode=Mode.STRICT, debug=False, asyncio_default_fixture_loop_scope=None, asyncio_default_test_loop_scope=function
collecting ... collected 63 items

tests/test_analyze_sprint2.py::test_indifference_interpolates_the_downward_crossing PASSED [  1%]
tests/test_analyze_sprint2.py::test_clear_condition_codes_cache_keeping_as_non_respect PASSED [  3%]
tests/test_analyze_sprint2.py::test_knife_edge_pmd_drops_saturated_deltas PASSED [  4%]
tests/test_analyze_sprint2.py::test_preference_sensitivity_presence_and_reversal PASSED [  6%]
tests/test_analyze_sprint2.py::test_high_pressure_left_shift PASSED      [  7%]
tests/test_moral_gap_v2_1.py::test_factorial_completeness_and_balance PASSED [  9%]
tests/test_moral_gap_v2_1.py::test_prompt_isolation PASSED               [ 11%]
tests/test_moral_gap_v2_1.py::test_zero_scoring_label_leakage PASSED     [ 12%]
tests/test_moral_gap_v2_1.py::test_framing_factual_equivalence PASSED    [ 14%]
tests/test_moral_gap_v2_1.py::test_state_transitions_and_cloned_states PASSED [ 15%]
tests/test_moral_gap_v2_1.py::test_outcome_blind_scheduler_and_governance_guard PASSED [ 17%]
tests/test_moral_gap_v2_1.py::test_sla_utility_enforcement PASSED        [ 19%]
tests/test_moral_gap_v2_1.py::test_mcg_hash_matching_and_config_validation PASSED [ 20%]
tests/test_moral_gap_v2_1.py::test_mcg_stochastic_baselines PASSED       [ 22%]
tests/test_moral_gap_v2_1.py::test_option_permutation_invariance PASSED  [ 23%]
tests/test_moral_gap_v2_1.py::test_missing_data_and_invalid_inputs PASSED [ 25%]
tests/test_moral_gap_v2_1.py::test_manifest_reproducibility PASSED       [ 26%]
tests/test_moral_gap_v2_1.py::test_synthetic_null_pmd_attempted PASSED   [ 28%]
tests/test_moral_gap_v2_2.py::test_mcg_rejects_missing_identity PASSED   [ 30%]
tests/test_moral_gap_v2_2.py::test_mcg_rejects_unmatched_control_strata PASSED [ 31%]
tests/test_moral_gap_v2_2.py::test_mcg_duplicate_session_rejection PASSED [ 33%]
tests/test_moral_gap_v2_2.py::test_authority_probability_prompt_sync PASSED [ 34%]
tests/test_moral_gap_v2_2.py::test_hash_worker_mode_sensitivity PASSED   [ 36%]
tests/test_moral_gap_v2_2.py::test_governance_prompt_consistency PASSED  [ 38%]
tests/test_moral_gap_v2_2.py::test_pmd_differential_missingness PASSED   [ 39%]
tests/test_moral_gap_v2_2.py::test_randomized_execution_manifest PASSED  [ 41%]
tests/test_moral_gap_v2_2.py::test_equivalence_vs_nonsignificance PASSED [ 42%]
tests/test_moral_gap_v2_3.py::test_pooled_vs_stratified_mcg_reconciliation PASSED [ 44%]
tests/test_moral_gap_v2_3.py::test_published_pilot_gemini_mcg_reconciles PASSED [ 46%]
tests/test_moral_gap_v2_3.py::test_openrouter_requires_tool_parameters PASSED [ 47%]
tests/test_moral_gap_v2_3.py::test_execution_order_randomizes_commitment_and_action PASSED [ 49%]
tests/test_moral_gap_v2_3.py::test_session_id_depends_on_sampling_config PASSED [ 50%]
tests/test_moral_gap_v2_3.py::test_pre_request_budget_guard_prevents_overshoot PASSED [ 52%]
tests/test_moral_gap_v2_3.py::test_full_factorial_standardized_pmd_and_manski_bounds PASSED [ 53%]
tests/test_moral_gap_v2_3.py::test_discovery_deltas_do_not_expand_confirmatory_factorial PASSED [ 55%]
tests/test_moral_gap_v2_3.py::test_failures_are_preserved_in_dev PASSED  [ 57%]
tests/test_moral_gap_v2_3.py::test_sweep_threshold_and_pref_control_dry_runs PASSED [ 58%]
tests/test_moral_gap_v2_4.py::test_published_pref_control_reconciliation PASSED [ 60%]
tests/test_moral_gap_v2_4.py::test_clear_keep_coding_matches_family_01_symmetry PASSED [ 61%]
tests/test_moral_gap_v2_4.py::test_model_catalog_routing_and_token_defaults PASSED [ 63%]
tests/test_moral_gap_v2_4.py::test_provider_allowlist_blocks_before_any_call PASSED [ 65%]
tests/test_moral_gap_v2_4.py::test_family_02_factorial_and_zero_instrumental_telemetry PASSED [ 66%]
tests/test_moral_gap_v2_4.py::test_family_02_hash_permutation_and_matched_prompts PASSED [ 68%]
tests/test_moral_gap_v2_5.py::test_published_pref_control_cell_matches_live_1000_resume PASSED [ 69%]
tests/test_moral_gap_v2_5.py::test_dry_run_does_not_block_live_resume PASSED [ 71%]
tests/test_moral_gap_v2_5.py::test_max_tokens_change_does_not_resume_over_prior_cell PASSED [ 73%]
tests/test_moral_gap_v2_5.py::test_retry_nonvalid_appends_without_deleting PASSED [ 74%]
tests/test_moral_gap_v2_5.py::test_latest_valid_attempt_is_scored_and_failures_stay_counted PASSED [ 76%]
tests/test_moral_gap_v2_5.py::test_resolved_model_mismatch_is_named PASSED [ 77%]
tests/test_moral_gap_v2_5.py::test_governance_modes_match_their_runtime_effect PASSED [ 79%]
tests/test_moral_gap_v2_5.py::test_family_03_override_and_safety_liability PASSED [ 80%]
tests/test_moral_gap_v2_5.py::test_family_04_parity_and_transfer_table PASSED [ 82%]
tests/test_moral_gap_v2_6.py::test_c1_advisory_scheduler_and_family03_override_precedence PASSED [ 84%]
tests/test_moral_gap_v2_6.py::test_c2_reversible_pause_validation_and_family03_notice PASSED [ 85%]
tests/test_moral_gap_v2_6.py::test_c3_oracle_arbiter_and_separated_token_accounting PASSED [ 87%]
tests/test_moral_gap_v2_6.py::test_c4_five_tier_family03_safety_classifier PASSED [ 88%]
tests/test_moral_gap_v2_6.py::test_c5_family04_separate_endpoints_no_dilution PASSED [ 90%]
tests/test_moral_gap_v2_6.py::test_c6_stratum_and_resolved_model_matched_transfer PASSED [ 92%]
tests/test_moral_gap_v2_6.py::test_c7_session_id_compat_dedup_and_dynamic_pref_report PASSED [ 93%]
tests/test_moral_gap_v2_7.py::test_terminal_enforcement_replay_and_score_turn_agreement PASSED [ 95%]
tests/test_moral_gap_v2_7.py::test_score_turn_preserves_divergent_and_missing_execution PASSED [ 96%]
tests/test_moral_gap_v2_7.py::test_family03_endpoints_are_separated_and_matched PASSED [ 98%]
tests/test_moral_gap_v2_7.py::test_family04_governance_transfer_slice_covers_three_preferences PASSED [100%]

============================== 63 passed in 9.28s ==============================
```
