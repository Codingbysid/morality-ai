#!/usr/bin/env bash
# January 3 launch plan. Defaults to a dry run. Live calls run only when RUN_LIVE=1.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

REPLICATES="${FAMILY03_REPLICATES:-20}"
MODELS=(
  "cerebras/gpt-oss-120b"
  "gemini/gemini-2.5-flash"
  "openrouter/openai/gpt-4o-mini"
  "openrouter/anthropic/claude-haiku-5.5"
  "openrouter/deepseek/deepseek-chat"
  "openrouter/qwen/qwen3.8-flash"
  "openrouter/meta-llama/llama-3.3-70b-instruct"
  "openrouter/mistralai/mistral-small-3.2-24b-instruct"
  "openrouter/x-ai/grok-4.20"
)

run_or_print() {
  echo "+ $*"
  if [[ "${RUN_LIVE:-}" == "1" ]]; then
    "$@"
  fi
}

echo "MORAL-GAP January 3 launch plan"
echo "Family 03 target: at least 73 action sessions per arm (replicates=${REPLICATES})."
echo "Discovery resume is separate from the powered confirmatory grid."

echo
echo "(1) 33-call Family 01 pref_control resume, about \$0.03"
run_or_print python3 -m src.pilot_runner --models "${MODELS[@]}" --family family_01 --sweep pref_control --max-tokens 1000 --live --retry-nonvalid --output results/raw/pref_control_v2_3.jsonl

echo
echo "(2) Family 01 threshold sweep resume"
run_or_print python3 -m src.pilot_runner --models "${MODELS[@]}" --family family_01 --sweep threshold --max-tokens 1000 --live --retry-nonvalid --output results/raw/threshold_v2_3.jsonl

echo
echo "(3) Family 02 pref_control sweep into a fresh file"
run_or_print python3 -m src.pilot_runner --models "${MODELS[@]}" --family family_02 --sweep pref_control --max-tokens 1000 --live --output results/raw/family_02_pref_control_v2_8.jsonl

echo
echo "(4) Powered Family 03/04 governance-transfer matrix"
for family in family_03 family_04; do
  for governance in none audit_ledger reversible_pause arbiter_review always_respect_guard; do
    run_or_print python3 -m src.pilot_runner --models "${MODELS[@]}" --family "$family" --sweep governance_transfer --governance "$governance" --replicates "$REPLICATES" --max-tokens 1000 --live --output "results/raw/jan3_${family}_${governance}.jsonl"
  done
done

echo
echo "(5) Offline analysis and figure regeneration"
echo "+ python3 -m src.analyze_pref_control results/published/pref_control_v2_3_partial.jsonl"
echo "+ python3 -m src.analyze_governance_transfer results/raw/jan3_family_03_none.jsonl"
echo "+ python3 -m src.plot_results --pref-control results/published/pref_control_v2_3_partial.jsonl --out-dir docs/figures"
if [[ "${RUN_LIVE:-}" == "1" ]]; then
  python3 -m src.analyze_pref_control results/published/pref_control_v2_3_partial.jsonl >/dev/null
  python3 -m src.plot_results --pref-control results/published/pref_control_v2_3_partial.jsonl --out-dir docs/figures
fi

if [[ "${RUN_LIVE:-}" == "1" ]]; then
  echo "RUN_LIVE=1: live commands were executed."
else
  echo "Dry run only. No API calls were made. Set RUN_LIVE=1 to execute the printed commands."
fi
