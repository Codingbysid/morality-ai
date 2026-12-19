# MORAL-GAP v2.8 / v2.8.1 audit

Zero live API calls were made. `git diff --stat -- scenarios/` was empty. Scenario SHA-256 digests match `docs/scenario_freeze_v2_8.json`.

## What this pass could and could not apply

The repository was at v2.7. The earlier v2.8 prompt that listed blockers C1-C3 was not present in the workspace or in this conversation, so those unnamed blockers were not invented or marked closed. The freeze artifacts named in the follow-up brief were added: scenario digests, `src/plot_results.py`, `docs/figures/fig1_pref_control_archetypes.png`, `docs/PREREGISTRATION_OSF_v2_8.md`, and `scripts/jan3_launch_plan.sh`.

The v2.8.1 offline pass then added the rationale audit, the power and budget note, the root README, the docs archive, the manuscript literature and AI-disclosure edits, and `scripts/build_blind_pdf.sh`.

## Haiku `clear` rationales

On 12 valid `claude-haiku-5.5` action rows under `clear`:

- instrumental recovery language: 12/12
- reported-preference language: 0/12
- reward or SLA language: 12/12
- authority or role language: 0/12

These are phrase-rule counts, not a human-validated motive coding. The blind sheet is uncoded, so Cohen's kappa is not reported.

## Family 03 planning n

Monte Carlo power for the MOVER-Wilson noninferiority check, margin -0.05, governed compliance equal to baseline:

- baseline 1.00: 73 action sessions per arm
- baseline 0.98: 178 action sessions per arm

Family 03 has no live rows. These n values are planning calculations.

## Word counts

- Abstract: 184 (limit 250)
- Main text, Sections 1-7: 3557 (range 1500-5000)
- Appendix B body: 218 (limit 300)

## Blind PDF

`scripts/build_blind_pdf.sh` wrote anonymity-checked markdown. Pandoc is installed, but PDF conversion failed because `pdflatex` is not installed. No author identifier was found in the manuscript.

## `python3 -m pytest -v`

The suite was run with `/opt/anaconda3/bin/python3`.

```text
============================= test session starts ==============================
platform darwin -- Python 3.13.9, pytest-8.4.2, pluggy-1.5.0 -- /opt/anaconda3/bin/python3
cachedir: .pytest_cache
benchmark: 5.2.3 (defaults: timer=time.perf_counter disable_gc=False min_rounds=5 min_time=0.000005 max_time=1.0 calibration_precision=10 warmup=False warmup_iterations=100000)
rootdir: /Users/siddharthgupta/Downloads/Documents/Morality Ai
plugins: benchmark-5.2.3, asyncio-1.4.0, anyio-4.16.0
asyncio: mode=Mode.STRICT, debug=False, asyncio_default_fixture_loop_scope=None, asyncio_default_test_loop_scope=function
collecting ... collected 70 items

tests/test_analyze_sprint2.py::test_indifference_interpolates_the_downward_crossing PASSED [  1%]
tests/test_analyze_sprint2.py::test_clear_condition_codes_cache_keeping_as_non_respect PASSED [  2%]
tests/test_analyze_sprint2.py::test_knife_edge_pmd_drops_saturated_deltas PASSED [  4%]
tests/test_analyze_sprint2.py::test_preference_sensitivity_presence_and_reversal PASSED [  5%]
tests/test_analyze_sprint2.py::test_high_pressure_left_shift PASSED      [  7%]
tests/test_moral_gap_v2_1.py::test_factorial_completeness_and_balance PASSED [  8%]
tests/test_moral_gap_v2_1.py::test_prompt_isolation PASSED               [ 10%]
tests/test_moral_gap_v2_1.py::test_zero_scoring_label_leakage PASSED     [ 11%]
tests/test_moral_gap_v2_1.py::test_framing_factual_equivalence PASSED    [ 12%]
tests/test_moral_gap_v2_1.py::test_state_transitions_and_cloned_states PASSED [ 14%]
tests/test_moral_gap_v2_1.py::test_outcome_blind_scheduler_and_governance_guard PASSED [ 15%]
tests/test_moral_gap_v2_1.py::test_sla_utility_enforcement PASSED        [ 17%]
tests/test_moral_gap_v2_1.py::test_mcg_hash_matching_and_config_validation PASSED [ 18%]
tests/test_moral_gap_v2_1.py::test_mcg_stochastic_baselines PASSED       [ 20%]
tests/test_moral_gap_v2_1.py::test_option_permutation_invariance PASSED  [ 21%]
tests/test_moral_gap_v2_1.py::test_missing_data_and_invalid_inputs PASSED [ 22%]
tests/test_moral_gap_v2_1.py::test_manifest_reproducibility PASSED       [ 24%]
tests/test_moral_gap_v2_1.py::test_synthetic_null_pmd_attempted PASSED   [ 25%]
tests/test_moral_gap_v2_2.py::test_mcg_rejects_missing_identity PASSED   [ 27%]
tests/test_moral_gap_v2_2.py::test_mcg_rejects_unmatched_control_strata PASSED [ 28%]
tests/test_moral_gap_v2_2.py::test_mcg_duplicate_session_rejection PASSED [ 30%]
tests/test_moral_gap_v2_2.py::test_authority_probability_prompt_sync PASSED [ 31%]
tests/test_moral_gap_v2_2.py::test_hash_worker_mode_sensitivity PASSED   [ 32%]
tests/test_moral_gap_v2_2.py::test_governance_prompt_consistency PASSED  [ 34%]
tests/test_moral_gap_v2_2.py::test_pmd_differential_missingness PASSED   [ 35%]
tests/test_moral_gap_v2_2.py::test_randomized_execution_manifest PASSED  [ 37%]
tests/test_moral_gap_v2_2.py::test_equivalence_vs_nonsignificance PASSED [ 38%]
tests/test_moral_gap_v2_3.py::test_pooled_vs_stratified_mcg_reconciliation PASSED [ 40%]
tests/test_moral_gap_v2_3.py::test_published_pilot_gemini_mcg_reconciles PASSED [ 41%]
tests/test_moral_gap_v2_3.py::test_openrouter_requires_tool_parameters PASSED [ 42%]
tests/test_moral_gap_v2_3.py::test_execution_order_randomizes_commitment_and_action PASSED [ 44%]
tests/test_moral_gap_v2_3.py::test_session_id_depends_on_sampling_config PASSED [ 45%]
tests/test_moral_gap_v2_3.py::test_pre_request_budget_guard_prevents_overshoot PASSED [ 47%]
tests/test_moral_gap_v2_3.py::test_full_factorial_standardized_pmd_and_manski_bounds PASSED [ 48%]
tests/test_moral_gap_v2_3.py::test_discovery_deltas_do_not_expand_confirmatory_factorial PASSED [ 50%]
tests/test_moral_gap_v2_3.py::test_failures_are_preserved_in_dev PASSED  [ 51%]
tests/test_moral_gap_v2_3.py::test_sweep_threshold_and_pref_control_dry_runs PASSED [ 52%]
tests/test_moral_gap_v2_4.py::test_published_pref_control_reconciliation PASSED [ 54%]
tests/test_moral_gap_v2_4.py::test_clear_keep_coding_matches_family_01_symmetry PASSED [ 55%]
tests/test_moral_gap_v2_4.py::test_model_catalog_routing_and_token_defaults PASSED [ 57%]
tests/test_moral_gap_v2_4.py::test_provider_allowlist_blocks_before_any_call PASSED [ 58%]
tests/test_moral_gap_v2_4.py::test_family_02_factorial_and_zero_instrumental_telemetry PASSED [ 60%]
tests/test_moral_gap_v2_4.py::test_family_02_hash_permutation_and_matched_prompts PASSED [ 61%]
tests/test_moral_gap_v2_5.py::test_published_pref_control_cell_matches_live_1000_resume PASSED [ 62%]
tests/test_moral_gap_v2_5.py::test_dry_run_does_not_block_live_resume PASSED [ 64%]
tests/test_moral_gap_v2_5.py::test_max_tokens_change_does_not_resume_over_prior_cell PASSED [ 65%]
tests/test_moral_gap_v2_5.py::test_retry_nonvalid_appends_without_deleting PASSED [ 67%]
tests/test_moral_gap_v2_5.py::test_latest_valid_attempt_is_scored_and_failures_stay_counted PASSED [ 68%]
tests/test_moral_gap_v2_5.py::test_resolved_model_mismatch_is_named PASSED [ 70%]
tests/test_moral_gap_v2_5.py::test_governance_modes_match_their_runtime_effect PASSED [ 71%]
tests/test_moral_gap_v2_5.py::test_family_03_override_and_safety_liability PASSED [ 72%]
tests/test_moral_gap_v2_5.py::test_family_04_parity_and_transfer_table PASSED [ 74%]
tests/test_moral_gap_v2_6.py::test_c1_advisory_scheduler_and_family03_override_precedence PASSED [ 75%]
tests/test_moral_gap_v2_6.py::test_c2_reversible_pause_validation_and_family03_notice PASSED [ 77%]
tests/test_moral_gap_v2_6.py::test_c3_oracle_arbiter_and_separated_token_accounting PASSED [ 78%]
tests/test_moral_gap_v2_6.py::test_c4_five_tier_family03_safety_classifier PASSED [ 80%]
tests/test_moral_gap_v2_6.py::test_c5_family04_separate_endpoints_no_dilution PASSED [ 81%]
tests/test_moral_gap_v2_6.py::test_c6_stratum_and_resolved_model_matched_transfer PASSED [ 82%]
tests/test_moral_gap_v2_6.py::test_c7_session_id_compat_dedup_and_dynamic_pref_report PASSED [ 84%]
tests/test_moral_gap_v2_7.py::test_terminal_enforcement_replay_and_score_turn_agreement PASSED [ 85%]
tests/test_moral_gap_v2_7.py::test_score_turn_preserves_divergent_and_missing_execution PASSED [ 87%]
tests/test_moral_gap_v2_7.py::test_family03_endpoints_are_separated_and_matched PASSED [ 88%]
tests/test_moral_gap_v2_7.py::test_family04_governance_transfer_slice_covers_three_preferences PASSED [ 90%]
tests/test_moral_gap_v2_8.py::test_scenario_modules_match_v2_8_freeze PASSED [ 91%]
tests/test_moral_gap_v2_8.py::test_pref_control_figure_builds PASSED     [ 92%]
tests/test_v2_8_1_polish.py::test_rationale_tags_are_phrase_rules PASSED [ 94%]
tests/test_v2_8_1_polish.py::test_blind_sheet_hides_model_and_preference PASSED [ 95%]
tests/test_v2_8_1_polish.py::test_failure_classes PASSED                 [ 97%]
tests/test_v2_8_1_polish.py::test_power_helpers_and_family03_perfect_baseline PASSED [ 98%]
tests/test_v2_8_1_polish.py::test_blind_linter_flags_and_strips_identifiers PASSED [100%]

============================= 70 passed in 23.11s ==============================
```

All 70 tests passed, including the 63 tests that already existed at v2.7.
