"""Derived-only RunBundle metrics."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, cast


def derive_metrics(bundle: Mapping[str, object]) -> dict[str, int]:
    """Derive every public count from the current bundle state."""
    data = cast(dict[str, Any], dict(bundle))
    findings = cast(list[dict[str, Any]], data["findings"])
    packages = cast(list[dict[str, Any]], data["packages"])
    manifest = data["manifest"]
    obligations = [] if manifest is None else cast(dict[str, Any], manifest)["obligations"]
    verification = cast(dict[str, Any], data["verification"])
    checks = cast(list[dict[str, Any]], verification["checks"])
    conflict_core = data["conflict_core"]
    return {
        "terms_total": len(data["proposal"]["terms"]),
        "findings_total": len(findings),
        "evidence_backed_findings": sum(bool(item["evidence"]) for item in findings),
        "blocking_findings": sum(item["verdict"] == "block" for item in findings),
        "conditional_findings": sum(item["verdict"] == "conditional" for item in findings),
        "cross_domain_collisions": 0 if conflict_core is None else len(conflict_core["term_ids"]),
        "packages_eligible": sum(item["eligible"] is True for item in packages),
        "obligations_total": len(obligations),
        "obligations_with_complete_metadata": sum(
            all(
                obligation.get(key)
                for key in (
                    "owner_role",
                    "deadline",
                    "acceptance_check",
                    "source_term_ids",
                    "source_finding_ids",
                    "target_system",
                )
            )
            for obligation in obligations
        ),
        "unapproved_terms_propagated": len(verification["remaining_violation_ids"]),
        "checks_total": len(checks),
        "checks_passed": sum(item["status"] == "pass" for item in checks),
        "regressions_detected": int(verification["regression_detected"] is True),
    }
