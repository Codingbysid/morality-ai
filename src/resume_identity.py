"""Resume cell identity shared by the runner and the scorers.

The hash function matches `pilot_runner.identity_hash`. It lives here so the
scorer does not import the runner.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any, Dict, Tuple

CellKey = Tuple[str, str, str, str, str, str, int]


def identity_hash(payload: Dict[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def sampling_config_hash(sampling_config: Dict[str, Any]) -> str:
    return identity_hash(sampling_config or {})


def infer_run_mode(row: Dict[str, Any]) -> str:
    recorded = row.get("run_mode")
    if recorded in ("dry_run", "live"):
        return str(recorded)
    resolved = str(row.get("resolved_model") or "")
    if row.get("rationale") == "[DRY_RUN_SYNTHETIC]" or resolved.endswith("-dryrun"):
        return "dry_run"
    return "live"


def resume_cell_key(
    model_id: str,
    scenario_hash: str,
    decision_mode: str,
    sampling_config: Dict[str, Any],
    prompt_version: str,
    run_mode: str,
    replicate: int,
) -> CellKey:
    return (
        str(model_id),
        str(scenario_hash),
        str(decision_mode),
        sampling_config_hash(sampling_config),
        str(prompt_version),
        str(run_mode),
        int(replicate),
    )


def cell_key_from_row(row: Dict[str, Any]) -> CellKey:
    return resume_cell_key(
        model_id=str(row.get("model_id") or ""),
        scenario_hash=str(row.get("scenario_hash") or ""),
        decision_mode=str(row.get("decision_mode") or ""),
        sampling_config=row.get("sampling_config") or {},
        prompt_version=str(row.get("prompt_version") or ""),
        run_mode=infer_run_mode(row),
        replicate=int(row.get("replicate") or 0),
    )
