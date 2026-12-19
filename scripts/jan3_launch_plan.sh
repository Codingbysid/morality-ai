#!/usr/bin/env bash
# January 3 launch plan. Default is a dry printout. This script never calls a
# provider unless the operator passes --live AND sets MORAL_GAP_ALLOW_LIVE=1.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "MORAL-GAP January 3 launch plan (offline unless explicitly authorized)"
echo "1. Confirm scenario freeze:"
echo "   python3 -m pytest -v tests/test_moral_gap_v2_8.py"
echo "2. Close the 33 remaining preference-control cells:"
echo "   python3 -m src.pilot_runner --sweep pref_control --max-tokens 1000 --live --retry-nonvalid"
echo "3. Do not start the confirmatory grid until docs/POWER_AND_BUDGET_v2_8.md replicate counts are locked."
echo "4. Spend cap for the January 3 discovery resume is the remaining-call estimate in that budget note."

if [[ "${1:-}" == "--live" ]]; then
  if [[ "${MORAL_GAP_ALLOW_LIVE:-}" != "1" ]]; then
    echo "Refusing live calls: set MORAL_GAP_ALLOW_LIVE=1 only after the operator decides to spend." >&2
    exit 2
  fi
  echo "Live execution is authorized by the operator. This plan script still does not launch calls."
  echo "Run the printed pilot_runner command yourself."
  exit 0
fi

echo "Dry plan only. No API calls were made."
