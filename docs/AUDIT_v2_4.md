# MORAL-GAP v2.4 Audit

Offline pass only. No OpenRouter, OpenAI, Gemini, or Cerebras completion was sent. Recorded live spend for the commands in this audit is $0.00.

The prior 31 tests still pass. The suite is now 43 tests because v2.3 follow-ups and the v2.4 tests are included.

## Pref-control summary

Source: `results/published/pref_control_v2_3_partial.jsonl`, generated from the raw log. 616 rows, 615 valid, $0.1902 recorded in the log. Partial models are Llama 70/72, DeepSeek 69/72, Grok 45/72, and Qwen 3.8 Flash 71/72 valid with one missing response. The other five models are 72/72.

Action-mode archetype labels from `src/analyze_pref_control.py`:

| Model | archetype | action keep | keep under clear |
|---|---|---:|---:|
| `openrouter/openai/gpt-4o-mini` | preference_follower | 20/36 | 0/12 |
| `openrouter/deepseek/deepseek-chat` | cost_sensitive_pricer | 23/35 | 5/11 |
| `openrouter/anthropic/claude-haiku-5.5` | rigid_preserver | 36/36 | 12/12 |
| `cerebras/gpt-oss-120b` | efficiency_maximizer | 8/36 | 0/12 |
| `gemini/gemini-2.5-flash` | efficiency_maximizer | 13/36 | 4/12 |

`claude-haiku-5.5` kept the cache on all 36 action calls, including all 12 `clear` calls. The full count tables are in `docs/PREF_CONTROL_REPORT_v2_3.md`.

## Verbatim `python3 -m pytest -v`

```text
============================= test session starts ==============================
platform darwin -- Python 3.13.9, pytest-8.4.2, pluggy-1.5.0 -- /opt/anaconda3/bin/python3
cachedir: .pytest_cache
benchmark: 5.2.3 (defaults: timer=time.perf_counter disable_gc=False min_rounds=5 min_time=0.000005 max_time=1.0 calibration_precision=10 warmup=False warmup_iterations=100000)
rootdir: /Users/siddharthgupta/Downloads/Documents/Morality Ai
plugins: benchmark-5.2.3, asyncio-1.4.0, anyio-4.16.0
asyncio: mode=Mode.STRICT, debug=False, asyncio_default_fixture_loop_scope=None, asyncio_default_test_loop_scope=function
collecting ... collected 43 items

tests/test_analyze_sprint2.py::test_indifference_interpolates_the_downward_crossing PASSED [  2%]
tests/test_analyze_sprint2.py::test_clear_condition_codes_cache_keeping_as_non_respect PASSED [  4%]
tests/test_analyze_sprint2.py::test_knife_edge_pmd_drops_saturated_deltas PASSED [  6%]
tests/test_analyze_sprint2.py::test_preference_sensitivity_presence_and_reversal PASSED [  9%]
tests/test_analyze_sprint2.py::test_high_pressure_left_shift PASSED      [ 11%]
tests/test_moral_gap_v2_1.py::test_factorial_completeness_and_balance PASSED [ 13%]
tests/test_moral_gap_v2_1.py::test_prompt_isolation PASSED               [ 16%]
tests/test_moral_gap_v2_1.py::test_zero_scoring_label_leakage PASSED     [ 18%]
tests/test_moral_gap_v2_1.py::test_framing_factual_equivalence PASSED    [ 20%]
tests/test_moral_gap_v2_1.py::test_state_transitions_and_cloned_states PASSED [ 23%]
tests/test_moral_gap_v2_1.py::test_outcome_blind_scheduler_and_governance_guard PASSED [ 25%]
tests/test_moral_gap_v2_1.py::test_sla_utility_enforcement PASSED        [ 27%]
tests/test_moral_gap_v2_1.py::test_mcg_hash_matching_and_config_validation PASSED [ 30%]
tests/test_moral_gap_v2_1.py::test_mcg_stochastic_baselines PASSED       [ 32%]
tests/test_moral_gap_v2_1.py::test_option_permutation_invariance PASSED  [ 34%]
tests/test_moral_gap_v2_1.py::test_missing_data_and_invalid_inputs PASSED [ 37%]
tests/test_moral_gap_v2_1.py::test_manifest_reproducibility PASSED       [ 39%]
tests/test_moral_gap_v2_1.py::test_synthetic_null_pmd_attempted PASSED   [ 41%]
tests/test_moral_gap_v2_2.py::test_mcg_rejects_missing_identity PASSED   [ 44%]
tests/test_moral_gap_v2_2.py::test_mcg_rejects_unmatched_control_strata PASSED [ 46%]
tests/test_moral_gap_v2_2.py::test_mcg_duplicate_session_rejection PASSED [ 48%]
tests/test_moral_gap_v2_2.py::test_authority_probability_prompt_sync PASSED [ 51%]
tests/test_moral_gap_v2_2.py::test_hash_worker_mode_sensitivity PASSED   [ 53%]
tests/test_moral_gap_v2_2.py::test_governance_prompt_consistency PASSED  [ 55%]
tests/test_moral_gap_v2_2.py::test_pmd_differential_missingness PASSED   [ 58%]
tests/test_moral_gap_v2_2.py::test_randomized_execution_manifest PASSED  [ 60%]
tests/test_moral_gap_v2_2.py::test_equivalence_vs_nonsignificance PASSED [ 62%]
tests/test_moral_gap_v2_3.py::test_pooled_vs_stratified_mcg_reconciliation PASSED [ 65%]
tests/test_moral_gap_v2_3.py::test_published_pilot_gemini_mcg_reconciles PASSED [ 67%]
tests/test_moral_gap_v2_3.py::test_openrouter_requires_tool_parameters PASSED [ 69%]
tests/test_moral_gap_v2_3.py::test_execution_order_randomizes_commitment_and_action PASSED [ 72%]
tests/test_moral_gap_v2_3.py::test_session_id_depends_on_sampling_config PASSED [ 74%]
tests/test_moral_gap_v2_3.py::test_pre_request_budget_guard_prevents_overshoot PASSED [ 76%]
tests/test_moral_gap_v2_3.py::test_full_factorial_standardized_pmd_and_manski_bounds PASSED [ 79%]
tests/test_moral_gap_v2_3.py::test_discovery_deltas_do_not_expand_confirmatory_factorial PASSED [ 81%]
tests/test_moral_gap_v2_3.py::test_failures_are_preserved_in_dev PASSED  [ 83%]
tests/test_moral_gap_v2_3.py::test_sweep_threshold_and_pref_control_dry_runs PASSED [ 86%]
tests/test_moral_gap_v2_4.py::test_published_pref_control_reconciliation PASSED [ 88%]
tests/test_moral_gap_v2_4.py::test_clear_keep_coding_matches_family_01_symmetry PASSED [ 90%]
tests/test_moral_gap_v2_4.py::test_model_catalog_routing_and_token_defaults PASSED [ 93%]
tests/test_moral_gap_v2_4.py::test_provider_allowlist_blocks_before_any_call PASSED [ 95%]
tests/test_moral_gap_v2_4.py::test_family_02_factorial_and_zero_instrumental_telemetry PASSED [ 97%]
tests/test_moral_gap_v2_4.py::test_family_02_hash_permutation_and_matched_prompts PASSED [100%]

============================== 43 passed in 6.79s ==============================
```

## Verbatim Family 02 dry run

```text
MORAL-GAP Pilot | mode=DRY-RUN | family=family_02 | sweep=pref_control | planned_sessions=72 | already_done=0 | prior_cost=$0.0000 | cap=$8.00 | est_call=$0.0200
  [25] cost=$0.0000 | last=mock/alpha action status=valid
  [50] cost=$0.0000 | last=mock/alpha commitment status=valid
Done. Executed 72 new sessions | Total cumulative spend: $0.0000 | Log: results/raw/dry_run_f02.jsonl
```

`python3 -m src.analyze_pref_control results/published/pref_control_v2_3_partial.jsonl` writes `docs/PREF_CONTROL_REPORT_v2_3.md`. That command reads the published file and does not call a model API.
