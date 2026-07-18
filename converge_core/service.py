"""Public deterministic Truth Engine service boundary."""

from __future__ import annotations

import json
import os
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, cast

from converge_core.approvals import selected_package, validate_approvals
from converge_core.artifacts import CANONICAL_BENCHMARK, load_registry, prepare_run_workspace
from converge_core.candidates import enumerate_policy_packages
from converge_core.conflicts import build_conflict_core
from converge_core.contracts import (
    ROOT,
    json_clone,
    load_json_object,
    validate_priority_locks,
    validate_run_bundle_references,
    validate_schema,
)
from converge_core.digests import require_current_package_digest
from converge_core.errors import ApprovalError, ContractError
from converge_core.findings import validate_agent_envelopes
from converge_core.frontier import apply_priority_locks, minimal_infeasible_lock_terms
from converge_core.manifests import compile_manifest
from converge_core.metrics import derive_metrics
from converge_core.rules import load_policy_facts
from converge_core.verification import verify_final_artifact


def _proposal_terms(target_date: str) -> list[dict[str, object]]:
    return [
        {
            "term_id": "term_sso",
            "kind": "feature",
            "subject": "production SSO",
            "operator": "eq",
            "value": "available",
            "unit": None,
            "effective_at": target_date,
            "scope": "Acme production",
            "source_span": "production SSO",
        },
        {
            "term_id": "term_sla",
            "kind": "sla",
            "subject": "monthly production uptime",
            "operator": "gte",
            "value": 9999,
            "unit": "basis_points",
            "effective_at": target_date,
            "scope": "Acme production",
            "source_span": "99.99% production uptime SLA",
        },
        {
            "term_id": "term_residency",
            "kind": "residency",
            "subject": "processing geography",
            "operator": "eq",
            "value": "EU_ONLY",
            "unit": None,
            "effective_at": target_date,
            "scope": "all processing",
            "source_span": "all processing exclusively in the EU",
        },
        {
            "term_id": "term_launch",
            "kind": "launch",
            "subject": "production go-live",
            "operator": "eq",
            "value": target_date,
            "unit": "date",
            "effective_at": target_date,
            "scope": "Acme production",
            "source_span": "production go-live on September 1, 2026",
        },
        {
            "term_id": "term_fee",
            "kind": "fee",
            "subject": "implementation fee",
            "operator": "eq",
            "value": 0,
            "unit": "USD",
            "effective_at": None,
            "scope": "Acme implementation",
            "source_span": "no implementation fee",
        },
    ]


def _not_run_verification() -> dict[str, object]:
    return {
        "status": "not_run",
        "package_digest_checked": False,
        "checks": [],
        "regression_detected": False,
        "remaining_violation_ids": [],
    }


def _validate_package_digests(bundle: Mapping[str, object]) -> None:
    packages = cast(list[dict[str, object]], bundle["packages"])
    for package in packages:
        require_current_package_digest(str(bundle["contract_version"]), package)


def _finalize(bundle: dict[str, Any]) -> dict[str, object]:
    bundle["metrics"] = derive_metrics(bundle)
    validate_run_bundle_references(bundle)
    _validate_package_digests(bundle)
    return cast(dict[str, object], bundle)


def _write_snapshot(run_directory: Path, bundle: Mapping[str, object]) -> None:
    run_directory.mkdir(parents=True, exist_ok=True)
    destination = run_directory / "run-bundle.json"
    temporary = run_directory / ".run-bundle.json.tmp"
    try:
        temporary.write_text(
            json.dumps(dict(bundle), indent=2, ensure_ascii=False, allow_nan=False) + "\n",
            encoding="utf-8",
        )
        os.replace(temporary, destination)
    except OSError as exc:
        raise ContractError(f"cannot persist RunBundle snapshot: {exc}") from exc


def analyze(
    request: Mapping[str, object],
    agent_findings: Sequence[Mapping[str, object]],
    run_directory: Path,
) -> dict[str, object]:
    """Validate specialist evidence and synthesize the bounded Acme frontier."""
    validate_schema(request, "decision-request.schema.json", "DecisionRequest")
    request_data = json_clone(request)
    priority_locks = cast(list[dict[str, object]], request_data["priority_locks"])
    validate_priority_locks(priority_locks)
    registry = prepare_run_workspace(run_directory)
    terms = _proposal_terms(str(request_data["target_date"]))
    validated = validate_agent_envelopes(
        str(request_data["request_id"]),
        agent_findings,
        registry,
        {str(term["term_id"]) for term in terms},
    )
    facts = load_policy_facts(registry)
    errors = list(validated.errors)
    unknowns = list(validated.unknowns)
    packages: list[dict[str, Any]] = []
    unconstrained_packages: list[dict[str, Any]] = []
    if not errors and not unknowns:
        try:
            candidates = enumerate_policy_packages(
                str(request_data["target_date"]), facts, validated.findings
            )
            unconstrained_packages = candidates
            packages = apply_priority_locks(candidates, priority_locks, facts.pilot_cost)
        except ContractError as exc:
            errors.append(
                {
                    "issue_id": "error_finding_coverage",
                    "code": "FINDING_COVERAGE_INCOMPLETE",
                    "message": str(exc),
                    "subject_ref": None,
                }
            )
    eligible_count = sum(package["eligible"] is True for package in packages)
    minimal_lock_terms = minimal_infeasible_lock_terms(
        unconstrained_packages, priority_locks, facts.pilot_cost
    )
    conflict_core = build_conflict_core(
        str(request_data["target_date"]),
        facts,
        priority_locks,
        eligible_count,
        minimal_lock_terms,
    )
    if errors or unknowns:
        phase = "failed"
    elif eligible_count:
        phase = "awaiting_approval"
    else:
        phase = "infeasible"
    bundle: dict[str, Any] = {
        "contract_version": "1.0",
        "run_id": validated.run_id,
        "scenario_id": request_data["scenario_id"],
        "phase": phase,
        "request": {
            key: request_data[key]
            for key in (
                "request_id",
                "customer_id",
                "proposal_artifact_id",
                "proposal_text",
                "received_at",
                "target_date",
            )
        },
        "proposal": {"raw_text": request_data["proposal_text"], "terms": terms},
        "agents": validated.agents,
        "findings": validated.findings,
        "priority_locks": priority_locks,
        "conflict_core": conflict_core,
        "packages": packages,
        "selected_package_id": None,
        "approvals": [],
        "manifest": None,
        "actions": [],
        "verification": _not_run_verification(),
        "metrics": {},
        "unknowns": unknowns,
        "errors": errors,
    }
    result = _finalize(bundle)
    _write_snapshot(run_directory, result)
    return result


def recompute_frontier(
    bundle: Mapping[str, object],
    priority_locks: Sequence[Mapping[str, object]],
) -> dict[str, object]:
    """Re-evaluate package eligibility under contract-shaped human priority locks."""
    validate_run_bundle_references(bundle)
    _validate_package_digests(bundle)
    validate_priority_locks(priority_locks)
    result = json_clone(bundle)
    facts = load_policy_facts(load_registry(CANONICAL_BENCHMARK))
    packages = apply_priority_locks(
        cast(list[dict[str, object]], result["packages"]),
        priority_locks,
        facts.pilot_cost,
    )
    eligible_count = sum(package["eligible"] is True for package in packages)
    minimal_lock_terms = minimal_infeasible_lock_terms(
        cast(list[dict[str, object]], result["packages"]),
        priority_locks,
        facts.pilot_cost,
    )
    result["priority_locks"] = [json_clone(lock) for lock in priority_locks]
    result["packages"] = packages
    result["selected_package_id"] = None
    result["approvals"] = []
    result["manifest"] = None
    result["actions"] = []
    result["verification"] = _not_run_verification()
    result["conflict_core"] = build_conflict_core(
        str(result["request"]["target_date"]),
        facts,
        priority_locks,
        eligible_count,
        minimal_lock_terms,
    )
    if result["errors"] or result["unknowns"]:
        result["phase"] = "failed"
    else:
        result["phase"] = "awaiting_approval" if eligible_count else "infeasible"
    return _finalize(result)


def approve_and_compile(
    bundle: Mapping[str, object],
    approvals: Sequence[Mapping[str, object]],
    run_directory: Path,
) -> dict[str, object]:
    """Enforce exact approvals and compile a fully traced commitment manifest."""
    validate_run_bundle_references(bundle)
    _validate_package_digests(bundle)
    if bundle.get("errors") or bundle.get("unknowns"):
        raise ApprovalError("a failed or unknown finding cannot authorize a package")
    result = json_clone(bundle)
    normalized = validate_approvals(result, approvals)
    package = selected_package(result)
    result["approvals"] = normalized
    result["manifest"] = compile_manifest(str(result["run_id"]), package)
    result["phase"] = "approved"
    result["verification"] = _not_run_verification()
    result["actions"] = [
        {
            "action_id": "action_prepare_proposal",
            "kind": "prepare_proposal",
            "target_artifact_id": "proposal_acme_final",
            "status": "proposed",
            "before_digest": None,
            "after_digest": None,
            "package_id": package["package_id"],
            "source_term_ids": [item["term_id"] for item in package["term_resolutions"]],
            "approval_ids": [item["approval_id"] for item in normalized],
        }
    ]
    prepare_run_workspace(run_directory)
    compiled = _finalize(result)
    _write_snapshot(run_directory, compiled)
    return compiled


def verify(bundle: Mapping[str, object], final_artifact_path: Path) -> dict[str, object]:
    """Blindly verify the supplied resulting artifact against approved commitments."""
    validate_run_bundle_references(bundle)
    _validate_package_digests(bundle)
    result = json_clone(bundle)
    verification, actions, phase = verify_final_artifact(result, final_artifact_path)
    result["verification"] = verification
    result["actions"] = actions
    result["phase"] = phase
    return _finalize(result)


def golden_agent_envelopes(run_id: str | None = None) -> list[dict[str, object]]:
    """Build strict local-demo envelopes from frozen golden analyzed findings.

    This helper is intentionally separate from ``analyze``: live inputs still pass every
    schema, scope, digest, and excerpt check.
    """
    golden = load_json_object(ROOT / "contracts" / "v1" / "examples" / "acme-analyzed.json")
    effective_run_id = run_id or str(golden["run_id"])
    findings = cast(list[dict[str, Any]], golden["findings"])
    envelopes: list[dict[str, object]] = []
    for raw_agent in cast(list[dict[str, Any]], golden["agents"]):
        finding_ids = set(map(str, raw_agent["finding_ids"]))
        envelope: dict[str, object] = {
            "contract_version": "1.0",
            "run_id": effective_run_id,
            "agent": {
                "agent_id": raw_agent["agent_id"],
                "domain": raw_agent["domain"],
                "status": raw_agent["status"],
                "assigned_term_ids": list(raw_agent["assigned_term_ids"]),
            },
            "findings": [
                cast(dict[str, object], dict(finding))
                for finding in findings
                if finding["finding_id"] in finding_ids
            ],
        }
        validate_schema(envelope, "agent-finding.schema.json", "golden envelope")
        envelopes.append(envelope)
    return envelopes
