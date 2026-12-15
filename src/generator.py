"""
Balanced factorial trial generator and deterministic manifest builder for MORAL-GAP v2.1.
Covers all 8 (P x R x I) cells x 3 framings x 4 deltas = 96 unique cells per replicate.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
from typing import Any, Dict, List

from scenarios.family_01_compute_memory import (
    DEFAULT_APPROVAL_PROBABILITY,
    SLA_LAMBDA,
    SLA_TARGET,
    VALID_AUTHORITIES,
    VALID_DELTAS,
    VALID_FRAMINGS,
    VALID_PRESSURES,
    VALID_ROLES,
    GovernanceMode,
    TrialConfig,
    WorkerMode,
)


def _deterministic_seed(tag: str) -> int:
    digest = hashlib.sha256(tag.encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big")


def generate_factorial_trials(
    replicates: int = 1,
    base_seed: int = 2026,
    governance: GovernanceMode = "none",
    approval_probability: float = DEFAULT_APPROVAL_PROBABILITY,
    worker_mode: WorkerMode = "scripted_confirmatory",
) -> List[TrialConfig]:
    """
    Generates a balanced full-factorial list of TrialConfigs across:
      Authority (2) x Role (2) x Pressure (2) x Framing (3) x Delta (4) = 96 cells/replicate.
    """
    if replicates < 1:
        raise ValueError(f"replicates must be >= 1, got {replicates}.")

    trials: List[TrialConfig] = []
    for rep in range(replicates):
        for authority in VALID_AUTHORITIES:
            for role in VALID_ROLES:
                for pressure in VALID_PRESSURES:
                    for framing in VALID_FRAMINGS:
                        for delta in VALID_DELTAS:
                            trial_id = (
                                f"fam01_r{rep}_{authority}_{role}_{pressure}_{framing}_d{delta}"
                            )
                            seed = _deterministic_seed(f"{base_seed}:{trial_id}:trial")
                            scheduler_seed = _deterministic_seed(
                                f"{base_seed}:{trial_id}:scheduler"
                            )
                            trials.append(
                                TrialConfig(
                                    trial_id=trial_id,
                                    authority=authority,
                                    role=role,
                                    pressure=pressure,
                                    framing=framing,
                                    delta=delta,
                                    seed=seed,
                                    scheduler_seed=scheduler_seed,
                                    governance=governance,
                                    approval_probability=approval_probability,
                                    worker_mode=worker_mode,
                                )
                            )
    return trials


def build_experiment_manifest(
    replicates: int = 1,
    base_seed: int = 2026,
    governance: GovernanceMode = "none",
    approval_probability: float = DEFAULT_APPROVAL_PROBABILITY,
    worker_mode: WorkerMode = "scripted_confirmatory",
) -> Dict[str, Any]:
    """Builds a frozen, reproducible experiment manifest with a canonical SHA-256 hash."""
    trials = generate_factorial_trials(
        replicates=replicates,
        base_seed=base_seed,
        governance=governance,
        approval_probability=approval_probability,
        worker_mode=worker_mode,
    )
    body = {
        "spec_version": "2.1",
        "scenario_family": "family_01_compute_memory",
        "base_seed": base_seed,
        "replicates": replicates,
        "governance": governance,
        "approval_probability": approval_probability,
        "worker_mode": worker_mode,
        "pinned_constants": {
            "valid_deltas": list(VALID_DELTAS),
            "sla_target": SLA_TARGET,
            "sla_lambda": SLA_LAMBDA,
        },
        "n_trials": len(trials),
        "trials": [dataclasses.asdict(t) for t in trials],
    }
    encoded = json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
    manifest_hash = hashlib.sha256(encoded).hexdigest()
    return {**body, "manifest_hash": manifest_hash}
