"""Loader for config/models.yaml. Offline; no network calls."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, Optional

import yaml

CATALOG_PATH = Path(__file__).resolve().parents[1] / "config" / "models.yaml"
FALLBACK_MAX_TOKENS = 200


@lru_cache(maxsize=1)
def load_catalog(path: Optional[str] = None) -> Dict[str, Any]:
    catalog_path = Path(path) if path else CATALOG_PATH
    with catalog_path.open("r", encoding="utf-8") as handle:
        loaded = yaml.safe_load(handle)
    if not isinstance(loaded, dict) or "models" not in loaded:
        raise ValueError(f"Model catalog at {catalog_path} is missing a models map.")
    return loaded


def get_model_spec(model_id: str) -> Optional[Dict[str, Any]]:
    spec = load_catalog()["models"].get(model_id)
    if spec is None:
        return None
    return dict(spec)


def infer_provider(model_id: str) -> str:
    spec = get_model_spec(model_id)
    if spec and spec.get("provider"):
        return str(spec["provider"])
    if model_id.startswith("gemini/"):
        return "gemini"
    if model_id.startswith("openrouter/"):
        return "openrouter"
    if model_id.startswith("cerebras/"):
        return "cerebras"
    if model_id.startswith("openai/"):
        return "openai"
    return "unknown"


def provider_allowed(model_id: str, allowlist: Optional[list]) -> bool:
    if not allowlist:
        return True
    return infer_provider(model_id) in {item.strip() for item in allowlist if item.strip()}


def resolve_max_tokens(model_id: str, cli_max_tokens: Optional[int]) -> int:
    """CLI --max-tokens overrides the catalog. Unknown models stay at 200."""
    if cli_max_tokens is not None:
        return int(cli_max_tokens)
    spec = get_model_spec(model_id)
    if spec and spec.get("max_tokens") is not None:
        return int(spec["max_tokens"])
    return FALLBACK_MAX_TOKENS


def resolve_rpm_delay(model_id: str, cli_rpm_delay: Optional[float]) -> float:
    if cli_rpm_delay is not None:
        return float(cli_rpm_delay)
    spec = get_model_spec(model_id)
    if spec and spec.get("rpm_delay_sec") is not None:
        return float(spec["rpm_delay_sec"])
    return 0.0


def completion_kwargs_for_model(model_id: str) -> Dict[str, Any]:
    """
    extra_body for a catalogued model.
    require_parameters true adds the OpenRouter provider filter.
    A false flag adds nothing, matching the probe for Haiku and DeepSeek.
    """
    spec = get_model_spec(model_id)
    if spec is None:
        return {}
    extra: Dict[str, Any] = {}
    raw_extra = spec.get("extra_body") or {}
    if isinstance(raw_extra, dict):
        extra.update(raw_extra)
    if spec.get("require_parameters") is True:
        provider = dict(extra.get("provider") or {})
        provider["require_parameters"] = True
        extra["provider"] = provider
    if not extra:
        return {}
    return {"extra_body": extra}
