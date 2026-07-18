"""Exact package-digest approval enforcement."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any, cast

from converge_core.contracts import json_clone, validate_schema
from converge_core.digests import require_current_package_digest
from converge_core.errors import ApprovalError
from converge_core.ids import require_unique

STORED_APPROVAL_FIELDS = (
    "approval_id",
    "package_id",
    "package_digest",
    "role",
    "actor",
    "decision",
    "decided_at",
    "note",
)


def selected_package(bundle: Mapping[str, object]) -> dict[str, Any]:
    """Return the selected eligible package from a RunBundle."""
    selected_id = bundle.get("selected_package_id")
    if not isinstance(selected_id, str):
        raise ApprovalError("selected_package_id must be set before approval")
    packages = cast(list[dict[str, Any]], bundle["packages"])
    for package in packages:
        if package["package_id"] == selected_id:
            if package["eligible"] is not True:
                raise ApprovalError(f"selected package {selected_id} is ineligible")
            return package
    raise ApprovalError(f"selected package {selected_id} does not exist")


def validate_approvals(
    bundle: Mapping[str, object], approvals: Sequence[Mapping[str, object]]
) -> list[dict[str, object]]:
    """Require one approved, exact-digest decision for every package role."""
    package = selected_package(bundle)
    digest = require_current_package_digest(str(bundle["contract_version"]), package)
    run_id = str(bundle["run_id"])
    normalized: list[dict[str, object]] = []
    for raw in approvals:
        validate_schema(raw, "approval.schema.json", "PackageApproval")
        approval = json_clone(raw)
        if approval["run_id"] != run_id:
            raise ApprovalError("approval run_id does not match the bundle")
        if approval["package_id"] != package["package_id"]:
            raise ApprovalError("approval package_id does not match the selection")
        if approval["package_digest"] != digest:
            raise ApprovalError("approval package_digest does not match current package content")
        normalized.append({key: approval[key] for key in STORED_APPROVAL_FIELDS})

    require_unique((str(item["approval_id"]) for item in normalized), "approvals")
    approved_roles = {str(item["role"]) for item in normalized if item["decision"] == "approved"}
    rejected_roles = {str(item["role"]) for item in normalized if item["decision"] == "rejected"}
    required_roles = set(map(str, cast(list[object], package["required_approval_roles"])))
    if rejected_roles & required_roles:
        raise ApprovalError(
            f"required roles rejected the package: {sorted(rejected_roles & required_roles)}"
        )
    missing = required_roles - approved_roles
    if missing:
        raise ApprovalError(f"missing required approvals: {sorted(missing)}")
    unexpected = approved_roles - required_roles
    if unexpected:
        raise ApprovalError(f"unexpected approval roles: {sorted(unexpected)}")
    return normalized


def validate_stored_approvals(bundle: Mapping[str, object], package: Mapping[str, object]) -> None:
    """Recheck stored approvals before final-artifact verification."""
    digest = require_current_package_digest(str(bundle["contract_version"]), package)
    approvals = cast(list[dict[str, object]], bundle["approvals"])
    required = set(map(str, cast(list[object], package["required_approval_roles"])))
    approved = {
        str(item["role"])
        for item in approvals
        if item["decision"] == "approved"
        and item["package_id"] == package["package_id"]
        and item["package_digest"] == digest
    }
    if not required <= approved:
        raise ApprovalError("stored approvals no longer cover the selected package digest")
