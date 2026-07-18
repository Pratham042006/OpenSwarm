"""AgentFindingEnvelope validation and deterministic normalization."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any, cast

from converge_core.artifacts import ArtifactRegistry, validate_evidence
from converge_core.contracts import json_clone, validate_schema
from converge_core.errors import ContractError
from converge_core.ids import require_id, require_unique, run_id_from_request

EXPECTED_AGENTS: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    ("agent_product", "product", ("term_sso", "term_launch")),
    (
        "agent_reliability_security",
        "reliability_security",
        ("term_sla", "term_residency", "term_launch"),
    ),
    (
        "agent_commercial_legal",
        "commercial_legal",
        ("term_sso", "term_sla", "term_launch", "term_fee"),
    ),
    ("agent_delivery_finance", "delivery_finance", ("term_launch", "term_fee")),
)


@dataclass(frozen=True)
class ValidatedFindings:
    """Normalized finding state ready for deterministic rules."""

    run_id: str
    agents: list[dict[str, Any]]
    findings: list[dict[str, Any]]
    unknowns: list[dict[str, object]]
    errors: list[dict[str, object]]


def _issue(issue_id: str, code: str, message: str, subject_ref: str | None) -> dict[str, object]:
    return {
        "issue_id": issue_id,
        "code": code,
        "message": message,
        "subject_ref": subject_ref,
    }


def _derive_run_id(request_id: str, envelopes: Sequence[Mapping[str, object]]) -> str:
    run_ids = {
        require_id(envelope.get("run_id"), "AgentFindingEnvelope.run_id") for envelope in envelopes
    }
    if len(run_ids) > 1:
        raise ContractError("AgentFindingEnvelope run_ids do not match")
    return next(iter(run_ids), run_id_from_request(request_id))


def validate_agent_envelopes(
    request_id: str,
    envelopes: Sequence[Mapping[str, object]],
    registry: ArtifactRegistry,
    term_ids: set[str],
) -> ValidatedFindings:
    """Validate strict envelopes, evidence integrity, scope, IDs, and missing roles."""
    run_id = _derive_run_id(request_id, envelopes)
    by_agent: dict[str, dict[str, Any]] = {}
    all_findings: list[dict[str, Any]] = []
    unknowns: list[dict[str, object]] = []
    errors: list[dict[str, object]] = []
    finding_ids: list[str] = []

    for envelope_mapping in envelopes:
        validate_schema(envelope_mapping, "agent-finding.schema.json", "AgentFindingEnvelope")
        envelope = json_clone(envelope_mapping)
        agent = cast(dict[str, Any], envelope["agent"])
        agent_id = require_id(agent["agent_id"], "agent_id")
        if agent_id in by_agent:
            raise ContractError(f"duplicate agent envelope: {agent_id}")
        if envelope["run_id"] != run_id:
            raise ContractError(f"{agent_id}: run_id does not match")
        assigned = set(map(str, agent["assigned_term_ids"]))
        if not assigned <= term_ids:
            raise ContractError(f"{agent_id}: assigned unknown term IDs")

        normalized_findings: list[dict[str, Any]] = []
        for raw_finding in cast(list[dict[str, Any]], envelope["findings"]):
            finding = raw_finding
            finding_id = require_id(finding["finding_id"], "finding_id")
            finding_ids.append(finding_id)
            if finding["agent_id"] != agent_id:
                raise ContractError(f"{finding_id}: finding agent_id does not match envelope")
            if finding["term_id"] not in assigned or finding["term_id"] not in term_ids:
                raise ContractError(f"{finding_id}: finding is outside assigned term scope")
            verdict = str(finding["verdict"])
            evidence_items = cast(list[dict[str, object]], finding["evidence"])
            if verdict == "unknown":
                unknowns.append(
                    _issue(
                        f"unknown_{finding_id}",
                        "FINDING_UNKNOWN",
                        str(finding["summary"]),
                        str(finding["term_id"]),
                    )
                )
            else:
                if not evidence_items:
                    raise ContractError(f"{finding_id}: non-unknown finding lacks evidence")
                for evidence in evidence_items:
                    validate_evidence(agent_id, evidence, registry)
            normalized_findings.append(finding)
            all_findings.append(finding)
        if agent["status"] == "failed":
            errors.append(
                _issue(
                    f"error_{agent_id}",
                    "AGENT_FAILED",
                    f"{agent_id} reported a failed run",
                    agent_id,
                )
            )
            for term_id in agent["assigned_term_ids"]:
                unknowns.append(
                    _issue(
                        f"unknown_failed_{agent_id}_{term_id}",
                        "AGENT_TERM_UNKNOWN",
                        f"{term_id} remains unknown because {agent_id} failed",
                        str(term_id),
                    )
                )
        by_agent[agent_id] = {
            "agent_id": agent_id,
            "domain": agent["domain"],
            "status": agent["status"],
            "assigned_term_ids": list(agent["assigned_term_ids"]),
            "finding_ids": [item["finding_id"] for item in normalized_findings],
            "error_id": f"error_{agent_id}" if agent["status"] == "failed" else None,
        }

    require_unique(finding_ids, "findings")
    expected_ids = {item[0] for item in EXPECTED_AGENTS}
    unexpected = set(by_agent) - expected_ids
    if unexpected:
        raise ContractError(f"unexpected agent IDs: {sorted(unexpected)}")
    ordered_agents: list[dict[str, Any]] = []
    for agent_id, domain, assignments in EXPECTED_AGENTS:
        if agent_id in by_agent:
            agent = by_agent[agent_id]
            if agent["domain"] != domain:
                raise ContractError(f"{agent_id}: domain does not match registry role")
            ordered_agents.append(agent)
            continue
        error_id = f"error_missing_{agent_id}"
        ordered_agents.append(
            {
                "agent_id": agent_id,
                "domain": domain,
                "status": "failed",
                "assigned_term_ids": list(assignments),
                "finding_ids": [],
                "error_id": error_id,
            }
        )
        errors.append(
            _issue(
                error_id,
                "AGENT_OUTPUT_MISSING",
                f"No AgentFindingEnvelope was supplied for {agent_id}",
                agent_id,
            )
        )
        for term_id in assignments:
            unknowns.append(
                _issue(
                    f"unknown_missing_{agent_id}_{term_id}",
                    "AGENT_TERM_UNKNOWN",
                    f"{term_id} remains unknown because {agent_id} returned no envelope",
                    term_id,
                )
            )
    return ValidatedFindings(run_id, ordered_agents, all_findings, unknowns, errors)
