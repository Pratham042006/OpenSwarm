"""Frozen Acme v1 facts and deterministic policy calculations."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date
from typing import Any, cast

from converge_core.artifacts import ArtifactRegistry
from converge_core.errors import ArtifactError, ContractError


@dataclass(frozen=True)
class PolicyFacts:
    """Typed values extracted from the verified Acme evidence copy."""

    sso_beta_date: date
    sso_ga_date: date
    dedicated_tier_date: date
    eu_only_date: date
    pilot_date: date
    pilot_max_users: int
    pilot_max_days: int
    production_date: date
    standard_cost: int
    expedited_cost: int
    minimum_margin_bps: int
    pilot_budget: int
    pilot_cost: int


def required_fee(delivery_cost: int, minimum_margin_bps: int) -> int:
    """Calculate ceil(cost / (1 - margin)) with integer arithmetic."""
    if delivery_cost < 0 or not 0 <= minimum_margin_bps < 10_000:
        raise ContractError("delivery cost and margin basis points are out of range")
    denominator = 10_000 - minimum_margin_bps
    numerator = delivery_cost * 10_000
    return (numerator + denominator - 1) // denominator


def _json_artifact(registry: ArtifactRegistry, artifact_id: str) -> dict[str, Any]:
    artifact = registry.artifacts.get(artifact_id)
    if artifact is None:
        raise ArtifactError(f"missing required policy artifact {artifact_id}")
    try:
        value: object = json.loads(artifact.text)
    except json.JSONDecodeError as exc:
        raise ArtifactError(f"{artifact_id}: invalid JSON") from exc
    if not isinstance(value, dict):
        raise ArtifactError(f"{artifact_id}: expected an object")
    return cast(dict[str, Any], value)


def load_policy_facts(registry: ArtifactRegistry) -> PolicyFacts:
    """Extract the bounded Acme policy inputs from digest-verified artifacts."""
    capacity = _json_artifact(registry, "delivery_capacity")
    economics = _json_artifact(registry, "services_economics")
    budget = _json_artifact(registry, "pilot_budget")
    pilot = cast(dict[str, Any], capacity["pilot"])
    production = cast(dict[str, Any], capacity["production"])
    return PolicyFacts(
        sso_beta_date=date(2026, 9, 1),
        sso_ga_date=date(2026, 9, 15),
        dedicated_tier_date=date(2026, 10, 1),
        eu_only_date=date(2026, 10, 1),
        pilot_date=date.fromisoformat(str(pilot["earliest_date"])),
        pilot_max_users=int(pilot["maximum_users"]),
        pilot_max_days=int(pilot["maximum_days"]),
        production_date=date.fromisoformat(str(production["next_standard_slot"])),
        standard_cost=int(economics["standard_delivery_cost"]),
        expedited_cost=int(economics["expedited_delivery_cost"]),
        minimum_margin_bps=int(economics["minimum_margin_bps"]),
        pilot_budget=int(budget["remaining_budget"]),
        pilot_cost=int(budget["capped_pilot_cost"]),
    )


def production_delay_days(target_date: str, production_date: date) -> int:
    """Return non-negative calendar delay from requested to supported production."""
    requested = date.fromisoformat(target_date)
    return max(0, (production_date - requested).days)
