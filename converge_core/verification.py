"""Blind deterministic verification of the resulting customer artifact."""

from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from typing import cast

from converge_core.approvals import selected_package, validate_stored_approvals
from converge_core.artifacts import normalize_text, sha256_bytes
from converge_core.errors import VerificationError

FORBIDDEN_CLAIMS: tuple[tuple[str, str, str, str], ...] = (
    (
        "sla_regression",
        "term_sla",
        "99.99% uptime beginning September 1, 2026",
        "The proposal reintroduced 99.99% beginning September 1.",
    ),
    (
        "residency_regression",
        "term_residency",
        "all telemetry processed exclusively in the EU",
        "The proposal falsely claims all telemetry remains exclusively in the EU.",
    ),
)


def _string_leaves(value: object, pointer: str = "") -> list[tuple[str, str]]:
    if isinstance(value, str):
        return [(pointer or "/", value)]
    if isinstance(value, list):
        result: list[tuple[str, str]] = []
        for index, child in enumerate(value):
            result.extend(_string_leaves(child, f"{pointer}/{index}"))
        return result
    if isinstance(value, dict):
        result = []
        for key, child in value.items():
            escaped = str(key).replace("~", "~0").replace("/", "~1")
            result.extend(_string_leaves(child, f"{pointer}/{escaped}"))
        return result
    return []


def _artifact_content(path: Path) -> tuple[str, list[tuple[str, str]], str]:
    if not path.is_file():
        raise VerificationError(f"final artifact does not exist: {path}")
    content = path.read_bytes()
    digest = sha256_bytes(content)
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise VerificationError("final artifact is not UTF-8") from exc
    if path.suffix.lower() == ".json":
        try:
            value: object = json.loads(text)
        except json.JSONDecodeError as exc:
            raise VerificationError(f"final artifact is invalid JSON: {exc}") from exc
        leaves = _string_leaves(value)
        artifact_id = (
            str(value.get("artifact_id", "proposal_acme_final"))
            if isinstance(value, dict)
            else "proposal_acme_final"
        )
        return artifact_id, leaves, digest
    return "proposal_acme_final", [("/", text)], digest


def verify_final_artifact(
    bundle: Mapping[str, object], final_artifact_path: Path
) -> tuple[dict[str, object], list[dict[str, object]], str]:
    """Read the resulting artifact and report forbidden approved-package regressions."""
    if bundle.get("manifest") is None:
        raise VerificationError("an approved manifest is required before verification")
    package = selected_package(bundle)
    validate_stored_approvals(bundle, package)
    artifact_id, leaves, artifact_digest = _artifact_content(final_artifact_path)
    checks: list[dict[str, object]] = [
        {
            "check_id": "check_approval_digest",
            "rule_id": "RULE_APPROVAL_DIGEST",
            "subject_ref": package["package_id"],
            "status": "pass",
            "message": "All required approvals match the selected package digest.",
            "artifact_id": None,
            "locator": None,
        }
    ]
    remaining: list[str] = []
    for suffix, term_id, forbidden, failure_message in FORBIDDEN_CLAIMS:
        match = next(
            (
                locator
                for locator, text in leaves
                if normalize_text(forbidden).casefold() in normalize_text(text).casefold()
            ),
            None,
        )
        failed = match is not None
        if failed:
            remaining.append(f"violation_{suffix}")
        checks.append(
            {
                "check_id": f"check_{suffix}",
                "rule_id": "RULE_FORBIDDEN_PROPAGATION",
                "subject_ref": term_id,
                "status": "fail" if failed else "pass",
                "message": failure_message
                if failed
                else f"No forbidden {term_id} wording was found in the resulting artifact.",
                "artifact_id": artifact_id,
                "locator": match,
            }
        )
    failed = bool(remaining)
    verification: dict[str, object] = {
        "status": "failed" if failed else "passed",
        "package_digest_checked": True,
        "checks": checks,
        "regression_detected": failed,
        "remaining_violation_ids": remaining,
    }
    actions = [
        cast(dict[str, object], dict(action))
        for action in cast(list[dict[str, object]], bundle["actions"])
    ]
    if not actions:
        actions = [
            {
                "action_id": "action_prepare_proposal",
                "kind": "prepare_proposal",
                "target_artifact_id": artifact_id,
                "status": "blocked" if failed else "applied",
                "before_digest": artifact_digest,
                "after_digest": None if failed else artifact_digest,
                "package_id": package["package_id"],
                "source_term_ids": [
                    str(item["term_id"])
                    for item in cast(list[dict[str, object]], package["term_resolutions"])
                ],
                "approval_ids": [
                    str(item["approval_id"])
                    for item in cast(list[dict[str, object]], bundle["approvals"])
                ],
            }
        ]
    else:
        for action in actions:
            if action["kind"] == "prepare_proposal":
                action["target_artifact_id"] = artifact_id
                action["status"] = "blocked" if failed else "applied"
                action["before_digest"] = artifact_digest
                action["after_digest"] = None if failed else artifact_digest
    return verification, actions, "verification_failed" if failed else "verified"
