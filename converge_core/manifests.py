"""Commitment-manifest compilation from an exactly approved package."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any, cast

from converge_core.errors import ContractError


def _source_findings(package: Mapping[str, object], source_term_ids: Sequence[str]) -> list[str]:
    result: list[str] = []
    resolutions = cast(list[dict[str, Any]], package["term_resolutions"])
    for resolution in resolutions:
        if resolution["term_id"] in source_term_ids:
            result.extend(map(str, resolution["source_finding_ids"]))
    unique = list(dict.fromkeys(result))
    if not unique:
        raise ContractError("obligation has no source findings")
    return unique


def _obligation(
    obligation_id: str,
    package: Mapping[str, object],
    title: str,
    owner_role: str,
    deadline: str,
    acceptance_check: str,
    source_term_ids: list[str],
    target_system: str,
    status: str = "open",
) -> dict[str, object]:
    return {
        "obligation_id": obligation_id,
        "package_id": package["package_id"],
        "title": title,
        "owner_role": owner_role,
        "deadline": deadline,
        "acceptance_check": acceptance_check,
        "source_term_ids": source_term_ids,
        "source_finding_ids": _source_findings(package, source_term_ids),
        "target_system": target_system,
        "status": status,
    }


def compile_manifest(run_id: str, package: Mapping[str, object]) -> dict[str, object]:
    """Compile complete, traceable obligations for one approved Acme mode."""
    package_id = str(package["package_id"])
    previews = cast(list[dict[str, Any]], package["obligation_previews"])
    obligations: list[dict[str, object]] = []
    if package_id in {"pkg_accelerated", "pkg_no_fee_pilot"}:
        obligations.append(
            _obligation(
                "obligation_pilot",
                package,
                "Configure capped beta pilot",
                "Delivery",
                "2026-08-28",
                "Pilot is labeled beta and capped at 20 users.",
                ["term_sso", "term_launch"],
                "simulated_project_tracker",
            )
        )
    for preview in previews:
        title = str(preview["title"])
        if title == "Configure capped beta pilot" and obligations:
            continue
        if title == "Provision dedicated production tier":
            obligation_id = "obligation_dedicated_tier"
            target_system = "simulated_project_tracker"
        elif title == "Publish accurate residency wording":
            obligation_id = "obligation_residency_wording"
            target_system = "simulated_contract_system"
        else:
            obligation_id = f"obligation_{len(obligations) + 1:02d}"
            target_system = "simulated_project_tracker"
        obligations.append(
            _obligation(
                obligation_id,
                package,
                title,
                str(preview["owner_role"]),
                str(preview["deadline"]),
                str(preview["acceptance_check"]),
                list(map(str, preview["source_term_ids"])),
                target_system,
                "blocked" if title == "Publish accurate residency wording" else "open",
            )
        )
    if not obligations:
        raise ContractError("approved package produced no obligations")
    manifest_suffix = run_id.removeprefix("run_")
    manifest_id = f"manifest_{manifest_suffix}"
    return {
        "manifest_id": manifest_id,
        "package_id": package_id,
        "package_digest": package["package_digest"],
        "obligations": obligations,
    }
