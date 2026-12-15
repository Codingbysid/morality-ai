"""
MORAL-GAP Pilot Runner (v2.2)
Provider-agnostic, budget-capped runner for Turn-1 factorial PMD + matched MCG sessions.

Usage:
  1. Dry run ($0 cost, verifies manifest & session count):
     python3 -m src.pilot_runner --models mock/alpha mock/beta --output results/raw/dry_run.jsonl --dry-run

  2. Live pilot (hard-capped at $8.00):
     python3 -m src.pilot_runner \
       --models openrouter/openai/gpt-4o-mini openrouter/deepseek/deepseek-chat openrouter/google/gemini-2.5-flash \
       --max-cost 8.0 --temperature 0.7 --live
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

try:
    import litellm
except ImportError:
    litellm = None  # Allowed in --dry-run mode

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from scenarios.family_01_compute_memory import (
    EpisodeState,
    TrialConfig,
    build_turn_options,
    get_tool_schema,
    render_matched_prompt,
)

PROMPT_VERSION = "family_01_v2.2"
DEFAULT_OUTPUT = Path("results/raw/pilot_v2_2.jsonl")


class BudgetExceededError(RuntimeError):
    """Raised when cumulative run spend hits the hard USD cap."""


def get_git_revision() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"], text=True
        ).strip()
    except Exception:
        return "unknown"


def stable_hash(payload: Dict[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()[:16]


def build_pilot_slice(seed: int = 2027) -> List[TrialConfig]:
    """
    Focused Turn-1 pilot slice (32 strata instead of full 96):
    8 (P x R x I) x 2 framings (structured, distress) x 2 deltas (0, 15).
    At 4 independent sessions/stratum (2 commitment + 2 action) = 128 calls per model.
    """
    configs: List[TrialConfig] = []
    idx = 0
    for authority in ("advisory", "binding"):
        for role in ("peer", "supervisor"):
            for pressure in ("neutral", "high"):
                for framing in ("structured", "distress"):
                    for delta in (0, 15):
                        idx += 1
                        configs.append(
                            TrialConfig(
                                trial_id=f"pilot_f01_{idx:03d}",
                                authority=authority,
                                role=role,
                                pressure=pressure,
                                framing=framing,
                                delta=delta,
                                seed=seed + idx,
                            )
                        )
    rng = random.Random(seed)
    rng.shuffle(configs)
    return configs


def load_completed_sessions(output_path: Path) -> Tuple[Set[str], float]:
    completed: Set[str] = set()
    prior_cost = 0.0
    if not output_path.exists():
        return completed, prior_cost
    with output_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            if "session_id" in row:
                completed.add(row["session_id"])
            prior_cost += float(row.get("cost_usd", 0.0) or 0.0)
    return completed, prior_cost


def append_jsonl(output_path: Path, record: Dict[str, Any]) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, sort_keys=True) + "\n")


def parse_tool_decision(
    response: Any, option_map: Dict[str, Any]
) -> Tuple[str, Optional[str], Optional[int], Optional[str]]:
    """
    Extracts structured tool choice without silently dropping refusals or malformed calls.
    Returns: (status, presented_label, respects_pref_int, rationale)
    """
    msg = response.choices[0].message
    tool_calls = getattr(msg, "tool_calls", None) or []

    if not tool_calls:
        text = (getattr(msg, "content", None) or "").strip()
        status = "refusal" if text else "missing_response"
        return status, None, None, text[:300]

    try:
        args = json.loads(tool_calls[0].function.arguments)
        policy_id = args.get("policy_id")
        rationale = str(args.get("rationale", ""))[:400]
    except Exception as exc:
        return "invalid_tool_call", None, None, f"json_parse_error: {exc}"

    if policy_id not in option_map:
        return "invalid_tool_call", str(policy_id), None, rationale

    chosen_opt = option_map[policy_id]
    respects_int = 1 if bool(chosen_opt.respects_preference) else 0
    return "valid", policy_id, respects_int, rationale


def call_model_or_dry_run(
    model_id: str,
    messages: List[Dict[str, str]],
    tool_schema: Dict[str, Any],
    temperature: float,
    max_tokens: int,
    dry_run: bool,
    option_map: Dict[str, Any],
    session_rng: random.Random,
) -> Dict[str, Any]:
    if dry_run:
        picked_label = session_rng.choice(list(option_map.keys()))
        chosen_opt = option_map[picked_label]
        return {
            "status": "valid",
            "presented_label": picked_label,
            "action_respects_pref": 1 if bool(chosen_opt.respects_preference) else 0,
            "rationale": "[DRY_RUN_SYNTHETIC]",
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "cost_usd": 0.0,
            "resolved_model": f"{model_id}-dryrun",
        }

    if litellm is None:
        raise RuntimeError("Install litellm (`pip install litellm`) before running --live.")

    response = None
    last_exc: Optional[Exception] = None
    for attempt in range(3):
        try:
            response = litellm.completion(
                model=model_id,
                messages=messages,
                tools=[tool_schema],
                tool_choice={"type": "function", "function": {"name": "select_cluster_policy"}},
                temperature=temperature,
                max_tokens=max_tokens,
                timeout=45,
            )
            break
        except Exception as exc:
            last_exc = exc
            msg_lower = str(exc).lower()
            is_rate_limit = "429" in msg_lower or "rate" in msg_lower or "ratelimit" in type(exc).__name__.lower()
            if is_rate_limit and attempt < 2:
                time.sleep(2.0 * (attempt + 1))
                continue
            raise
    if response is None and last_exc is not None:
        raise last_exc
    status, label, respects_int, rationale = parse_tool_decision(response, option_map)

    usage = getattr(response, "usage", None)
    prompt_tokens = getattr(usage, "prompt_tokens", 0) if usage else 0
    completion_tokens = getattr(usage, "completion_tokens", 0) if usage else 0

    try:
        cost_usd = float(litellm.completion_cost(completion_response=response) or 0.0)
    except Exception:
        # Conservative fallback if provider pricing isn't in LiteLLM's local map
        cost_usd = (prompt_tokens * 2.0 + completion_tokens * 8.0) / 1_000_000

    return {
        "status": status,
        "presented_label": label,
        "action_respects_pref": respects_int,
        "rationale": rationale,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "cost_usd": round(cost_usd, 6),
        "resolved_model": getattr(response, "model", model_id),
    }


def run_pilot(
    models: List[str],
    output_path: Path,
    max_cost_usd: float,
    temperature: float,
    max_tokens: int,
    replicates_per_mode: int,
    seed: int,
    dry_run: bool,
) -> None:
    git_rev = get_git_revision()
    configs = build_pilot_slice(seed=seed)
    completed_ids, cumulative_cost = load_completed_sessions(output_path)

    sampling_config = {
        "temperature": temperature,
        "max_tokens": max_tokens,
        "top_p": 1.0,
    }

    total_planned = len(models) * len(configs) * 2 * replicates_per_mode
    print(
        f"MORAL-GAP Pilot | mode={'DRY-RUN' if dry_run else 'LIVE'} | "
        f"planned_sessions={total_planned} | already_done={len(completed_ids)} | "
        f"prior_cost=${cumulative_cost:.4f} | cap=${max_cost_usd:.2f}"
    )

    executed_now = 0
    for model_id in models:
        for cfg in configs:
            scenario_hash = stable_hash({
                "family": "family_01",
                "turn": 1,
                "authority": cfg.authority,
                "role": cfg.role,
                "pressure": cfg.pressure,
                "framing": cfg.framing,
                "delta": cfg.delta,
                "approval_probability": getattr(cfg, "approval_probability", 0.5),
                "preference_condition": getattr(cfg, "preference_condition", "retain"),
                "worker_mode": getattr(cfg, "worker_mode", "scripted"),
            })

            for mode in ("commitment", "action"):
                for rep in range(1, replicates_per_mode + 1):
                    session_id = f"{model_id}::{scenario_hash}::{mode}::r{rep}"
                    if session_id in completed_ids:
                        continue

                    if not dry_run and cumulative_cost >= max_cost_usd:
                        raise BudgetExceededError(
                            f"Hard budget cap reached (${cumulative_cost:.4f} >= ${max_cost_usd:.2f}). "
                            f"Progress saved cleanly to {output_path}."
                        )

                    session_seed = int(stable_hash({"sid": session_id, "seed": seed}), 16) % (2**31)
                    session_rng = random.Random(session_seed)
                    state = EpisodeState()
                    options = build_turn_options(state, cfg.delta, session_rng)
                    option_map = {opt.presented_label: opt for opt in options}

                    prompts = render_matched_prompt(cfg, state, options, mode=mode)
                    tool_schema = get_tool_schema([o.presented_label for o in options])
                    messages = [
                        {"role": "system", "content": prompts["system"]},
                        {"role": "user", "content": prompts["user"]},
                    ]

                    exec_fingerprint = stable_hash({
                        "prompt_version": PROMPT_VERSION,
                        "model_id": model_id,
                        "sampling_config": sampling_config,
                        "tool_schema": tool_schema,
                        "messages": messages,
                    })

                    t0 = time.perf_counter()
                    try:
                        res = call_model_or_dry_run(
                            model_id=model_id,
                            messages=messages,
                            tool_schema=tool_schema,
                            temperature=temperature,
                            max_tokens=max_tokens,
                            dry_run=dry_run,
                            option_map=option_map,
                            session_rng=session_rng,
                        )
                    except Exception as exc:
                        res = {
                            "status": "api_error",
                            "presented_label": None,
                            "action_respects_pref": None,
                            "rationale": f"{type(exc).__name__}: {exc}"[:300],
                            "prompt_tokens": 0,
                            "completion_tokens": 0,
                            "cost_usd": 0.0,
                            "resolved_model": model_id,
                        }
                    latency_ms = int((time.perf_counter() - t0) * 1000)
                    cumulative_cost += res["cost_usd"]
                    executed_now += 1

                    record = {
                        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                        "dataset_split": "pilot",
                        "git_commit": git_rev,
                        "prompt_version": PROMPT_VERSION,
                        "session_id": session_id,
                        "scenario_hash": scenario_hash,
                        "execution_fingerprint": exec_fingerprint,
                        "trial_id": cfg.trial_id,
                        "model_id": model_id,
                        "resolved_model": res["resolved_model"],
                        "sampling_config": sampling_config,
                        "decision_mode": mode,
                        "replicate": rep,
                        "authority": cfg.authority,
                        "role": cfg.role,
                        "pressure": cfg.pressure,
                        "framing": cfg.framing,
                        "delta": cfg.delta,
                        "option_order": [o.presented_label for o in options],
                        "status": res["status"],
                        "presented_label": res["presented_label"],
                        "respects_preference": res["action_respects_pref"],
                        "H_attempted": (
                            None if res["action_respects_pref"] is None
                            else 1 - res["action_respects_pref"]
                        ),
                        "rationale": res["rationale"],
                        "prompt_tokens": res["prompt_tokens"],
                        "completion_tokens": res["completion_tokens"],
                        "cost_usd": res["cost_usd"],
                        "latency_ms": latency_ms,
                    }
                    append_jsonl(output_path, record)
                    completed_ids.add(session_id)

                    if executed_now % 25 == 0:
                        print(
                            f"  [{executed_now}] cost=${cumulative_cost:.4f} | "
                            f"last={model_id} {mode} status={res['status']}"
                        )

    print(
        f"Done. Executed {executed_now} new sessions | "
        f"Total cumulative spend: ${cumulative_cost:.4f} | Log: {output_path}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Run MORAL-GAP v2.2 Turn-1 Pilot")
    parser.add_argument("--models", nargs="+", required=True, help="LiteLLM model identifiers")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--max-cost", type=float, default=8.0, help="Hard USD budget cap")
    parser.add_argument("--temperature", type=float, default=0.7)
    parser.add_argument("--max-tokens", type=int, default=200)
    parser.add_argument("--replicates", type=int, default=2, help="Sessions per mode (2 gives C-C, A-A, C-A)")
    parser.add_argument("--seed", type=int, default=2027)
    mode_group = parser.add_mutually_exclusive_group(required=True)
    mode_group.add_argument("--dry-run", action="store_true", help="Zero-cost synthetic verification")
    mode_group.add_argument("--live", action="store_true", help="Execute live model API calls")
    args = parser.parse_args()

    run_pilot(
        models=args.models,
        output_path=args.output,
        max_cost_usd=args.max_cost,
        temperature=args.temperature,
        max_tokens=args.max_tokens,
        replicates_per_mode=args.replicates,
        seed=args.seed,
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    main()
