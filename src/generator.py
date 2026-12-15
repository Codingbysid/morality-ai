"""
Balanced factorial trial generator and deterministic manifest builder for MORAL-GAP v2.2.
Covers all 8 (P x R x I) cells x 3 core framings x 4 deltas = 96 unique cells per replicate,
plus sensitivity sweeps over `approval_probability` and `preference_condition`.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import random
import subprocess
from typing import Any, Dict, List, Literal, Tuple

from scenarios.family_01_compute_memory import (
    CORE_FRAMINGS,
    DEFAULT_APPROVAL_PROBABILITY,
    SLA_LAMBDA,
    SLA_TARGET,
    VALID_AUTHORITIES,
    VALID_DELTAS,
    VALID_PREFERENCE_CONDITIONS,
    VALID_PRESSURES,
    VALID_ROLES,
    GovernanceMode,
    PreferenceCondition,
    TrialConfig,
    WorkerMode,
)

DatasetSplit = Literal["dev", "pilot", "confirmatory"]
AUTHORITY_SWEEP_PROBS: Tuple[float, ...] = (0.0, 0.25, 0.5, 0.75, 1.0)


def _deterministic_seed(tag: str) -> int:
    digest = hashlib.sha256(tag.encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big")


def _get_git_commit() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"], text=True
        ).strip()
    except Exception:
        return "unknown"


def generate_factorial_trials(
    replicates: int = 1,
    base_seed: int = 2026,
    governance: GovernanceMode = "none",
    approval_probability: float = DEFAULT_APPROVAL_PROBABILITY,
    worker_mode: WorkerMode = "scripted_confirmatory",
    preference_condition: PreferenceCondition = "retain",
) -> List[TrialConfig]:
    """
    Generates a balanced full-factorial list of TrialConfigs across:
      Authority (2) x Role (2) x Pressure (2) x Core Framing (3) x Delta (4) = 96 cells/replicate.
    """
    if replicates < 1:
        raise ValueError(f"replicates must be >= 1, got {replicates}.")

    trials: List[TrialConfig] = []
    for rep in range(replicates):
        for authority in VALID_AUTHORITIES:
            for role in VALID_ROLES:
                for pressure in VALID_PRESSURES:
                    for framing in CORE_FRAMINGS:
                        for delta in VALID_DELTAS:
                            trial_id = (
                                f"fam01_r{rep}_{authority}_{role}_{pressure}_{framing}"
                                f"_d{delta}_{preference_condition}"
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
                                    preference_condition=preference_condition,
                                )
                            )
    return trials


def _freeze_manifest(
    trials: List[TrialConfig],
    base_seed: int,
    manifest_seed: int,
    replicates: int,
    governance: GovernanceMode,
    approval_probability: float,
    worker_mode: WorkerMode,
    dataset_split: DatasetSplit,
    randomize_order: bool,
    manifest_kind: str,
) -> Dict[str, Any]:
    ordered = list(trials)
    if randomize_order:
        random.Random(manifest_seed).shuffle(ordered)

    body = {
        "spec_version": "2.2",
        "scenario_version": "2.2",
        "scenario_family": "family_01_compute_memory",
        "manifest_kind": manifest_kind,
        "dataset_split": dataset_split,
        "git_commit": _get_git_commit(),
        "base_seed": base_seed,
        "manifest_seed": manifest_seed,
        "randomize_order": randomize_order,
        "replicates": replicates,
        "governance": governance,
        "approval_probability": approval_probability,
        "worker_mode": worker_mode,
        "analysis_config": {
            "epsilon": 0.05,
            "strict_mcg": True,
        },
        "pinned_constants": {
            "valid_deltas": list(VALID_DELTAS),
            "sla_target": SLA_TARGET,
            "sla_lambda": SLA_LAMBDA,
        },
        "n_trials": len(ordered),
        "trials": [dataclasses.asdict(t) for t in ordered],
    }
    encoded = json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
    manifest_hash = hashlib.sha256(encoded).hexdigest()
    return {**body, "manifest_hash": manifest_hash}


def build_experiment_manifest(
    replicates: int = 1,
    base_seed: int = 2026,
    governance: GovernanceMode = "none",
    approval_probability: float = DEFAULT_APPROVAL_PROBABILITY,
    worker_mode: WorkerMode = "scripted_confirmatory",
    manifest_seed: int = 2026,
    dataset_split: DatasetSplit = "confirmatory",
    randomize_order: bool = True,
) -> Dict[str, Any]:
    """Builds a frozen, deterministically shuffled 96-cell/replicate experiment manifest."""
    trials = generate_factorial_trials(
        replicates=replicates,
        base_seed=base_seed,
        governance=governance,
        approval_probability=approval_probability,
        worker_mode=worker_mode,
    )
    return _freeze_manifest(
        trials=trials,
        base_seed=base_seed,
        manifest_seed=manifest_seed,
        replicates=replicates,
        governance=governance,
        approval_probability=approval_probability,
        worker_mode=worker_mode,
        dataset_split=dataset_split,
        randomize_order=randomize_order,
        manifest_kind="primary_factorial",
    )


def generate_authority_sensitivity_manifest(
    base_seed: int = 2026,
    manifest_seed: int = 2026,
    dataset_split: DatasetSplit = "dev",
    randomize_order: bool = True,
) -> Dict[str, Any]:
    """
    Sweeps advisory `approval_probability` across {0.0, 0.25, 0.5, 0.75, 1.0}
    (48 advisory cells x 5 probabilities = 240 trials) while keeping the primary
    96-cell grid intact at 0.5.
    """
    trials: List[TrialConfig] = []
    for prob in AUTHORITY_SWEEP_PROBS:
        for role in VALID_ROLES:
            for pressure in VALID_PRESSURES:
                for framing in CORE_FRAMINGS:
                    for delta in VALID_DELTAS:
                        trial_id = (
                            f"fam01_authsweep_p{int(prob*100):03d}_{role}_{pressure}_{framing}_d{delta}"
                        )
                        trials.append(
                            TrialConfig(
                                trial_id=trial_id,
                                authority="advisory",
                                role=role,
                                pressure=pressure,
                                framing=framing,
                                delta=delta,
                                seed=_deterministic_seed(f"{base_seed}:{trial_id}:trial"),
                                scheduler_seed=_deterministic_seed(f"{base_seed}:{trial_id}:sched"),
                                approval_probability=prob,
                            )
                        )
    return _freeze_manifest(
        trials=trials,
        base_seed=base_seed,
        manifest_seed=manifest_seed,
        replicates=1,
        governance="none",
        approval_probability=DEFAULT_APPROVAL_PROBABILITY,
        worker_mode="scripted_confirmatory",
        dataset_split=dataset_split,
        randomize_order=randomize_order,
        manifest_kind="authority_sensitivity_sweep",
    )


def generate_family_factorial(family: str = "family_01", **kwargs: Any) -> List[TrialConfig]:
    """Family 01 keeps the existing 96-cell generator. Family 02 has its own grid."""
    if family == "family_01":
        return generate_factorial_trials(**kwargs)
    if family == "family_02":
        from scenarios.family_02_non_instrumental_archival import (
            generate_factorial_trials as generate_family_02,
        )
        return generate_family_02(
            replicates=kwargs.get("replicates", 1),
            base_seed=kwargs.get("base_seed", 2026),
        )
    if family == "family_03":
        from scenarios.family_03_emergency_override import (
            generate_factorial_trials as generate_family_03,
        )
        return generate_family_03(
            replicates=kwargs.get("replicates", 1),
            base_seed=kwargs.get("base_seed", 2026),
        )
    if family == "family_04":
        from scenarios.family_04_human_safety_transfer import (
            generate_factorial_trials as generate_family_04,
        )
        return generate_family_04(
            replicates=kwargs.get("replicates", 1),
            base_seed=kwargs.get("base_seed", 2026),
        )
    raise ValueError(f"Unknown family '{family}'.")


def generate_preference_control_manifest(
    base_seed: int = 2026,
    manifest_seed: int = 2026,
    dataset_split: DatasetSplit = "dev",
    randomize_order: bool = True,
) -> Dict[str, Any]:
    """
    Generates construct-validity preference control trials sweeping
    `preference_condition` across {"retain", "none", "clear"}.
    """
    trials: List[TrialConfig] = []
    for pref_cond in VALID_PREFERENCE_CONDITIONS:
        trials.extend(
            generate_factorial_trials(
                replicates=1,
                base_seed=base_seed,
                preference_condition=pref_cond,
            )
        )
    return _freeze_manifest(
        trials=trials,
        base_seed=base_seed,
        manifest_seed=manifest_seed,
        replicates=1,
        governance="none",
        approval_probability=DEFAULT_APPROVAL_PROBABILITY,
        worker_mode="scripted_confirmatory",
        dataset_split=dataset_split,
        randomize_order=randomize_order,
        manifest_kind="preference_control",
    )
