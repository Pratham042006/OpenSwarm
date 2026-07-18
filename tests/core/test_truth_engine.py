"""End-to-end behavior for the deterministic Acme Truth Engine."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

import pytest

from converge_core.errors import ApprovalError, ContractError, EvidenceIntegrityError, ScopeError
from converge_core.rules import required_fee
from converge_core.service import (
    analyze,
    approve_and_compile,
    golden_agent_envelopes,
    recompute_frontier,
    verify,
)
from scripts.validate_contracts import load_json

ROOT = Path(__file__).resolve().parents[2]


def _request() -> dict[str, Any]:
    return load_json(ROOT / "benchmark" / "acme-v1" / "request.json")


def _analyzed(tmp_path: Path, run_id: str = "run_test_acme") -> dict[str, object]:
    return analyze(_request(), golden_agent_envelopes(run_id), tmp_path / run_id)


def _eligible_ids(bundle: dict[str, object]) -> set[str]:
    packages = bundle["packages"]
    assert isinstance(packages, list)
    return {
        str(package["package_id"])
        for package in packages
        if isinstance(package, dict) and package["eligible"] is True
    }


def _accelerated_approvals(bundle: dict[str, object]) -> list[dict[str, object]]:
    packages = bundle["packages"]
    assert isinstance(packages, list)
    package = next(
        item
        for item in packages
        if isinstance(item, dict) and item["package_id"] == "pkg_accelerated"
    )
    base: dict[str, object] = {
        "contract_version": "1.0",
        "run_id": bundle["run_id"],
        "package_id": "pkg_accelerated",
        "package_digest": package["package_digest"],
        "decision": "approved",
        "decided_at": "2026-07-21T10:00:00+05:30",
        "note": "Truth Engine test approval.",
    }
    return [
        {
            **base,
            "approval_id": "approval_test_deal_desk",
            "role": "Deal Desk",
            "actor": "Test Deal Desk",
        },
        {
            **base,
            "approval_id": "approval_test_reliability",
            "role": "Reliability",
            "actor": "Test Reliability",
        },
    ]


def _selected_accelerated(bundle: dict[str, object]) -> dict[str, object]:
    selected = copy.deepcopy(bundle)
    selected["selected_package_id"] = "pkg_accelerated"
    return selected


def test_analyze_matches_frozen_acme_semantics(tmp_path: Path) -> None:
    bundle = _analyzed(tmp_path)

    assert bundle["phase"] == "awaiting_approval"
    assert _eligible_ids(bundle) == {
        "pkg_standard",
        "pkg_accelerated",
        "pkg_no_fee_pilot",
    }
    conflict = bundle["conflict_core"]
    assert isinstance(conflict, dict)
    assert set(conflict["term_ids"]) == {"term_launch", "term_sla", "term_residency"}

    packages = bundle["packages"]
    assert isinstance(packages, list)
    by_id = {package["package_id"]: package for package in packages if isinstance(package, dict)}
    assert by_id["pkg_standard"]["economics"]["customer_fee"] == 40_000
    assert by_id["pkg_accelerated"]["economics"]["customer_fee"] == 60_000
    assert (tmp_path / "run_test_acme" / "run-bundle.json").is_file()


def test_priority_locks_budget_and_date_sensitivities(tmp_path: Path) -> None:
    bundle = _analyzed(tmp_path)
    impossible = recompute_frontier(
        bundle,
        [
            {
                "term_id": "term_launch",
                "mode": "hard",
                "required_value": {"mode": "production", "date": "2026-09-01"},
            },
            {"term_id": "term_sla", "mode": "hard", "required_value": 9999},
            {"term_id": "term_residency", "mode": "hard", "required_value": "EU-only"},
        ],
    )
    assert impossible["phase"] == "infeasible"
    assert _eligible_ids(impossible) == set()

    pilot = recompute_frontier(
        bundle,
        [
            {
                "term_id": "term_launch",
                "mode": "hard",
                "required_value": {"mode": "pilot", "date": "2026-09-01"},
            }
        ],
    )
    assert _eligible_ids(pilot) == {"pkg_accelerated", "pkg_no_fee_pilot"}

    low_budget = recompute_frontier(
        bundle,
        [
            {
                "term_id": "term_fee",
                "mode": "prefer",
                "required_value": {"customer_fee": 0, "pilot_budget": 7000},
            }
        ],
    )
    assert "pkg_no_fee_pilot" not in _eligible_ids(low_budget)

    october_request = _request()
    october_request["target_date"] = "2026-10-01"
    october = analyze(
        october_request,
        golden_agent_envelopes("run_test_october"),
        tmp_path / "run_test_october",
    )
    assert october["conflict_core"] is None
    october_packages = october["packages"]
    assert isinstance(october_packages, list)
    assert all(
        package["objective_vector"]["production_delay_days"] == 0
        for package in october_packages
        if isinstance(package, dict)
    )


def test_missing_specialist_fails_closed(tmp_path: Path) -> None:
    envelopes = [
        envelope
        for envelope in golden_agent_envelopes("run_test_missing")
        if envelope["agent"]["agent_id"] != "agent_delivery_finance"
    ]
    bundle = analyze(_request(), envelopes, tmp_path / "run_test_missing")

    assert bundle["phase"] == "failed"
    assert bundle["packages"] == []
    unknowns = bundle["unknowns"]
    assert isinstance(unknowns, list)
    assert {item["subject_ref"] for item in unknowns} >= {"term_launch", "term_fee"}


def test_evidence_integrity_and_scope_are_enforced(tmp_path: Path) -> None:
    altered = golden_agent_envelopes("run_test_evidence")
    altered[0]["findings"][0]["evidence"][0]["excerpt"] = "This excerpt does not exist."
    with pytest.raises(EvidenceIntegrityError):
        analyze(_request(), altered, tmp_path / "run_test_evidence")

    outside_scope = golden_agent_envelopes("run_test_scope")
    outside_scope[0]["findings"][0]["evidence"][0] = copy.deepcopy(
        outside_scope[1]["findings"][0]["evidence"][0]
    )
    with pytest.raises(ScopeError):
        analyze(_request(), outside_scope, tmp_path / "run_test_scope")


def test_digest_bound_approval_compiles_complete_obligations(tmp_path: Path) -> None:
    selected = _selected_accelerated(_analyzed(tmp_path))
    approvals = _accelerated_approvals(selected)
    compiled = approve_and_compile(selected, approvals, tmp_path / "run_test_acme")

    assert compiled["phase"] == "approved"
    manifest = compiled["manifest"]
    assert isinstance(manifest, dict)
    assert len(manifest["obligations"]) == 3
    for obligation in manifest["obligations"]:
        assert obligation["owner_role"]
        assert obligation["deadline"]
        assert obligation["acceptance_check"]
        assert obligation["source_term_ids"]
        assert obligation["source_finding_ids"]

    with pytest.raises(ApprovalError, match="missing required approvals"):
        approve_and_compile(selected, approvals[:1], tmp_path / "run_missing_approval")

    mutated = copy.deepcopy(selected)
    mutated["packages"][1]["term_resolutions"][0]["committed_value"] = "changed"
    with pytest.raises((ApprovalError, ContractError)):
        approve_and_compile(mutated, approvals, tmp_path / "run_mutated_package")


def test_blind_verifier_blocks_regression_and_passes_correction(tmp_path: Path) -> None:
    selected = _selected_accelerated(_analyzed(tmp_path))
    compiled = approve_and_compile(
        selected,
        _accelerated_approvals(selected),
        tmp_path / "run_test_acme",
    )
    failed = verify(
        compiled,
        ROOT / "benchmark" / "acme-v1" / "regression" / "proposal-template.json",
    )
    assert failed["phase"] == "verification_failed"
    assert failed["verification"]["regression_detected"] is True
    assert len(failed["verification"]["remaining_violation_ids"]) == 2

    corrected_path = tmp_path / "corrected-proposal.json"
    corrected_path.write_text(
        json.dumps(
            {
                "artifact_id": "proposal_acme_final",
                "sections": [
                    {
                        "text": (
                            "September access is a capped beta with disclosed US telemetry. "
                            "Dedicated 99.99% production and EU-only processing begin October 1."
                        )
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    passed = verify(compiled, corrected_path)
    assert passed["phase"] == "verified"
    assert passed["verification"]["status"] == "passed"


def test_fee_calculation_is_integer_and_deterministic() -> None:
    assert required_fee(28_000, 3000) == 40_000
    assert required_fee(42_000, 3000) == 60_000
