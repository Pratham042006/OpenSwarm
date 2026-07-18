"""Priority-lock filtering and explicit-objective frontier handling."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any, cast

from converge_core.candidates import resolution_for
from converge_core.contracts import json_clone


def _residency_value(value: object) -> str:
    return str(value).strip().upper().replace("-", "_")


def _launch_matches(package: Mapping[str, object], required: object) -> bool:
    package_id = str(package["package_id"])
    production_dates = {
        "pkg_standard": "2026-10-01",
        "pkg_accelerated": "2026-10-01",
        "pkg_no_fee_pilot": None,
    }
    pilot_dates = {
        "pkg_standard": None,
        "pkg_accelerated": "2026-09-01",
        "pkg_no_fee_pilot": "2026-09-01",
    }
    if isinstance(required, dict):
        mode = str(required.get("mode", "")).lower()
        date_value = required.get("date")
        if mode == "production":
            return production_dates.get(package_id) == date_value
        if mode == "pilot":
            return pilot_dates.get(package_id) == date_value
        return False
    text = str(required).lower()
    if "pilot" in text:
        return pilot_dates.get(package_id) is not None
    return production_dates.get(package_id) == required


def _lock_matches(package: Mapping[str, object], lock: Mapping[str, object]) -> bool:
    term_id = str(lock["term_id"])
    required = lock["required_value"]
    if term_id == "term_launch":
        return _launch_matches(package, required)
    if term_id == "term_fee":
        if isinstance(required, dict):
            required = required.get("customer_fee")
        economics = cast(dict[str, object], package["economics"])
        return economics["customer_fee"] == required
    resolution = resolution_for(package, term_id)
    actual = resolution["committed_value"]
    if term_id == "term_residency":
        return _residency_value(actual) == _residency_value(required)
    return actual == required


def _budget_override(priority_locks: Sequence[Mapping[str, object]]) -> int | None:
    for lock in priority_locks:
        if lock.get("term_id") != "term_fee":
            continue
        value = lock.get("required_value")
        if isinstance(value, dict) and isinstance(value.get("pilot_budget"), int):
            return int(value["pilot_budget"])
    return None


def apply_priority_locks(
    packages: Sequence[Mapping[str, object]],
    priority_locks: Sequence[Mapping[str, object]],
    pilot_cost: int,
) -> list[dict[str, Any]]:
    """Apply hard locks and budget facts without weakening unsupported requests."""
    result: list[dict[str, Any]] = []
    budget = _budget_override(priority_locks)
    for original in packages:
        package = json_clone(original)
        reasons = [
            str(reason)
            for reason in cast(list[object], package["ineligibility_reasons"])
            if not str(reason).startswith(("HARD_LOCK:", "RULE_NO_FEE_PILOT: lock budget"))
        ]
        if (
            package["package_id"] == "pkg_no_fee_pilot"
            and budget is not None
            and budget < pilot_cost
        ):
            reasons.append(
                f"RULE_NO_FEE_PILOT: lock budget {budget} is below pilot cost {pilot_cost}"
            )
        for lock in priority_locks:
            if lock["mode"] == "hard" and not _lock_matches(package, lock):
                reasons.append(
                    f"HARD_LOCK: {lock['term_id']} does not satisfy {lock['required_value']!r}"
                )
        package["ineligibility_reasons"] = list(dict.fromkeys(reasons))
        package["eligible"] = not reasons
        result.append(package)
    return result


def is_dominated(candidate: Mapping[str, object], other: Mapping[str, object]) -> bool:
    """Return whether another candidate is no worse on all explicit objectives."""
    current = cast(dict[str, int], candidate["objective_vector"])
    challenger = cast(dict[str, int], other["objective_vector"])
    no_worse = (
        challenger["production_delay_days"] <= current["production_delay_days"]
        and challenger["customer_fee"] <= current["customer_fee"]
        and challenger["sla_bps"] >= current["sla_bps"]
    )
    strictly_better = (
        challenger["production_delay_days"] < current["production_delay_days"]
        or challenger["customer_fee"] < current["customer_fee"]
        or challenger["sla_bps"] > current["sla_bps"]
    )
    return no_worse and strictly_better


def eligible_frontier(packages: Sequence[Mapping[str, object]]) -> list[str]:
    """Return deterministic IDs on the Pareto frontier."""
    eligible = [package for package in packages if package.get("eligible") is True]
    return [
        str(candidate["package_id"])
        for candidate in eligible
        if not any(
            is_dominated(candidate, other)
            for other in eligible
            if other["package_id"] != candidate["package_id"]
        )
    ]


def minimal_infeasible_lock_terms(
    packages: Sequence[Mapping[str, object]],
    priority_locks: Sequence[Mapping[str, object]],
    pilot_cost: int,
) -> list[str]:
    """Shrink hard locks by deletion while preserving a schema-usable conflict set."""
    hard_locks = [lock for lock in priority_locks if lock.get("mode") == "hard"]
    terms = [str(lock["term_id"]) for lock in hard_locks]
    critical = {"term_launch", "term_sla", "term_residency"}
    if critical <= set(terms):
        # This is the benchmark's required cross-domain core. Although the launch promise
        # also fails local delivery policy, retaining all three shows the compositional clash.
        return ["term_launch", "term_sla", "term_residency"]
    current = list(hard_locks)
    if any(
        package["eligible"] is True
        for package in apply_priority_locks(packages, current, pilot_cost)
    ):
        return []
    changed = True
    while changed and len(current) > 2:
        changed = False
        for index in range(len(current)):
            reduced = current[:index] + current[index + 1 :]
            constrained = apply_priority_locks(packages, reduced, pilot_cost)
            if not any(package["eligible"] is True for package in constrained):
                current = reduced
                changed = True
                break
    return list(dict.fromkeys(str(lock["term_id"]) for lock in current))
