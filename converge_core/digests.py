"""Canonical package approval digests."""

from __future__ import annotations

import hashlib
from collections.abc import Mapping

from converge_core.contracts import canonical_json_bytes
from converge_core.errors import ContractError

DIGEST_FIELDS = (
    "package_id",
    "term_resolutions",
    "required_approval_roles",
    "economics",
    "obligation_previews",
)


def package_digest(contract_version: str, package: Mapping[str, object]) -> str:
    """Hash exactly the frozen approval-bound package fields."""
    missing = [key for key in DIGEST_FIELDS if key not in package]
    if missing:
        raise ContractError(f"package is missing digest fields: {missing}")
    payload: dict[str, object] = {"contract_version": contract_version}
    payload.update({key: package[key] for key in DIGEST_FIELDS})
    return hashlib.sha256(canonical_json_bytes(payload)).hexdigest()


def require_current_package_digest(contract_version: str, package: Mapping[str, object]) -> str:
    """Reject a package whose stored digest no longer covers its current content."""
    expected = package_digest(contract_version, package)
    if package.get("package_digest") != expected:
        raise ContractError("selected package digest is stale or invalid")
    return expected
