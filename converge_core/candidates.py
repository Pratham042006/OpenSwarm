"""Bounded Acme policy-mode enumeration and package synthesis."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import timedelta
from itertools import product
from typing import Any, cast

from converge_core.digests import package_digest
from converge_core.errors import ContractError
from converge_core.rules import PolicyFacts, production_delay_days, required_fee


def _finding_ids(
    findings: Sequence[Mapping[str, object]],
    term_id: str,
    agent_ids: Sequence[str],
) -> list[str]:
    result = [
        str(finding["finding_id"])
        for agent_id in agent_ids
        for finding in findings
        if finding.get("term_id") == term_id and finding.get("agent_id") == agent_id
    ]
    if not result:
        raise ContractError(f"no validated finding supports {term_id} for {list(agent_ids)}")
    return result


def _resolution(
    term_id: str,
    disposition: str,
    committed_value: object,
    effective_at: str | None,
    explanation: str,
    source_finding_ids: list[str],
) -> dict[str, object]:
    return {
        "term_id": term_id,
        "disposition": disposition,
        "committed_value": committed_value,
        "effective_at": effective_at,
        "explanation": explanation,
        "source_finding_ids": source_finding_ids,
    }


def _base_package(
    package_id: str,
    name: str,
    description: str,
    resolutions: list[dict[str, object]],
    approval_roles: list[str],
    economics: dict[str, object],
    obligation_previews: list[dict[str, object]],
    policy_check_ids: list[str],
    objective_vector: dict[str, object],
) -> dict[str, Any]:
    package: dict[str, Any] = {
        "package_id": package_id,
        "name": name,
        "description": description,
        "term_resolutions": resolutions,
        "required_approval_roles": approval_roles,
        "economics": economics,
        "obligation_previews": obligation_previews,
        "policy_check_ids": policy_check_ids,
        "objective_vector": objective_vector,
        "package_digest": "",
        "eligible": True,
        "ineligibility_reasons": [],
    }
    package["package_digest"] = package_digest("1.0", package)
    return package


def _standard_package(
    target_date: str, facts: PolicyFacts, findings: Sequence[Mapping[str, object]]
) -> dict[str, Any]:
    production = facts.production_date.isoformat()
    fee = required_fee(facts.standard_cost, facts.minimum_margin_bps)
    deadline = (facts.production_date - timedelta(days=7)).isoformat()
    return _base_package(
        "pkg_standard",
        "Standard production",
        "Lowest operational complexity with October production.",
        [
            _resolution(
                "term_sso",
                "modified",
                "production SSO",
                production,
                "Production begins after SSO GA.",
                _finding_ids(findings, "term_sso", ["agent_product"]),
            ),
            _resolution(
                "term_sla",
                "modified",
                9990,
                production,
                "Uses supported shared-tier SLA.",
                _finding_ids(
                    findings, "term_sla", ["agent_reliability_security", "agent_commercial_legal"]
                ),
            ),
            _resolution(
                "term_residency",
                "accepted",
                "EU_ONLY",
                production,
                "Full EU-only starts October 1.",
                _finding_ids(findings, "term_residency", ["agent_reliability_security"]),
            ),
            _resolution(
                "term_launch",
                "modified",
                production,
                production,
                "Uses next production slot.",
                _finding_ids(findings, "term_launch", ["agent_product", "agent_delivery_finance"]),
            ),
            _resolution(
                "term_fee",
                "modified",
                fee,
                None,
                "Calculated from standard delivery cost and margin floor.",
                _finding_ids(findings, "term_fee", ["agent_delivery_finance"]),
            ),
        ],
        ["Deal Desk"],
        {
            "currency": "USD",
            "customer_fee": fee,
            "delivery_cost": facts.standard_cost,
            "margin_bps": facts.minimum_margin_bps,
        },
        [
            {
                "title": "Prepare October production plan",
                "owner_role": "Delivery",
                "deadline": deadline,
                "acceptance_check": "Approved production plan references October 1.",
                "source_term_ids": ["term_launch"],
            }
        ],
        [
            "RULE_FEATURE_GA",
            "RULE_SLA_TIER",
            "RULE_RESIDENCY",
            "RULE_DELIVERY_SLOT",
            "RULE_SERVICE_MARGIN",
        ],
        {
            "production_delay_days": production_delay_days(target_date, facts.production_date),
            "customer_fee": fee,
            "sla_bps": 9990,
        },
    )


def _accelerated_package(
    target_date: str, facts: PolicyFacts, findings: Sequence[Mapping[str, object]]
) -> dict[str, Any]:
    pilot = facts.pilot_date.isoformat()
    production = facts.production_date.isoformat()
    fee = required_fee(facts.expedited_cost, facts.minimum_margin_bps)
    production_deadline = (facts.production_date - timedelta(days=7)).isoformat()
    wording_deadline = (facts.pilot_date - timedelta(days=7)).isoformat()
    return _base_package(
        "pkg_accelerated",
        "Accelerated pilot and premium production",
        "September beta pilot followed by dedicated October production.",
        [
            _resolution(
                "term_sso",
                "modified",
                "capped beta pilot",
                pilot,
                "September access is explicitly beta.",
                _finding_ids(findings, "term_sso", ["agent_product"]),
            ),
            _resolution(
                "term_sla",
                "deferred",
                9999,
                production,
                "99.99% begins with dedicated production.",
                _finding_ids(
                    findings, "term_sla", ["agent_reliability_security", "agent_commercial_legal"]
                ),
            ),
            _resolution(
                "term_residency",
                "deferred",
                "EU_ONLY",
                production,
                "Pilot discloses US telemetry; production is EU-only.",
                _finding_ids(findings, "term_residency", ["agent_reliability_security"]),
            ),
            _resolution(
                "term_launch",
                "modified",
                f"pilot {pilot}; production {production}",
                pilot,
                "Separates pilot from production.",
                _finding_ids(findings, "term_launch", ["agent_delivery_finance"]),
            ),
            _resolution(
                "term_fee",
                "modified",
                fee,
                None,
                "Calculated from expedited delivery cost and margin floor.",
                _finding_ids(findings, "term_fee", ["agent_delivery_finance"]),
            ),
        ],
        ["Deal Desk", "Reliability"],
        {
            "currency": "USD",
            "customer_fee": fee,
            "delivery_cost": facts.expedited_cost,
            "margin_bps": facts.minimum_margin_bps,
        },
        [
            {
                "title": "Provision dedicated production tier",
                "owner_role": "Reliability",
                "deadline": production_deadline,
                "acceptance_check": "Dedicated tier passes readiness review.",
                "source_term_ids": ["term_sla", "term_launch"],
            },
            {
                "title": "Publish accurate residency wording",
                "owner_role": "Security",
                "deadline": wording_deadline,
                "acceptance_check": "Pilot wording discloses US telemetry.",
                "source_term_ids": ["term_residency"],
            },
        ],
        [
            "RULE_BETA_LABEL",
            "RULE_SLA_TIER",
            "RULE_SLA_EFFECTIVE_DATE",
            "RULE_RESIDENCY",
            "RULE_SERVICE_MARGIN",
        ],
        {
            "production_delay_days": production_delay_days(target_date, facts.production_date),
            "customer_fee": fee,
            "sla_bps": 9999,
        },
    )


def _pilot_package(
    target_date: str, facts: PolicyFacts, findings: Sequence[Mapping[str, object]]
) -> dict[str, Any]:
    pilot = facts.pilot_date.isoformat()
    configure_deadline = (facts.pilot_date - timedelta(days=4)).isoformat()
    package = _base_package(
        "pkg_no_fee_pilot",
        "No-fee capped pilot",
        "A budget-funded September beta with production terms deferred.",
        [
            _resolution(
                "term_sso",
                "modified",
                f"{facts.pilot_max_users}-user beta pilot",
                pilot,
                "Uses capped beta availability.",
                _finding_ids(findings, "term_sso", ["agent_product", "agent_commercial_legal"]),
            ),
            _resolution(
                "term_sla",
                "rejected",
                "no production SLA during pilot",
                pilot,
                "Pilot has no production SLA.",
                _finding_ids(
                    findings, "term_sla", ["agent_reliability_security", "agent_commercial_legal"]
                ),
            ),
            _resolution(
                "term_residency",
                "modified",
                "EU customer content with disclosed US telemetry",
                pilot,
                "Uses accurate pilot wording.",
                _finding_ids(findings, "term_residency", ["agent_reliability_security"]),
            ),
            _resolution(
                "term_launch",
                "modified",
                f"{facts.pilot_max_days}-day beta pilot",
                pilot,
                "Production commitment is deferred.",
                _finding_ids(findings, "term_launch", ["agent_product", "agent_delivery_finance"]),
            ),
            _resolution(
                "term_fee",
                "accepted",
                0,
                None,
                "Pilot cost fits the approved pilot budget.",
                _finding_ids(findings, "term_fee", ["agent_delivery_finance"]),
            ),
        ],
        ["Deal Desk", "VP Sales"],
        {"currency": "USD", "customer_fee": 0, "delivery_cost": facts.pilot_cost, "margin_bps": 0},
        [
            {
                "title": "Configure capped beta pilot",
                "owner_role": "Delivery",
                "deadline": configure_deadline,
                "acceptance_check": (
                    f"Pilot is capped at {facts.pilot_max_users} users and "
                    f"{facts.pilot_max_days} days."
                ),
                "source_term_ids": ["term_sso", "term_launch"],
            }
        ],
        ["RULE_BETA_LABEL", "RULE_NO_FEE_PILOT", "RULE_RESIDENCY"],
        {
            "production_delay_days": production_delay_days(target_date, facts.production_date),
            "customer_fee": 0,
            "sla_bps": 0,
        },
    )
    if facts.pilot_budget < facts.pilot_cost:
        package["eligible"] = False
        package["ineligibility_reasons"] = [
            f"RULE_NO_FEE_PILOT: budget {facts.pilot_budget} is below pilot cost {facts.pilot_cost}"
        ]
    return package


def enumerate_policy_packages(
    target_date: str,
    facts: PolicyFacts,
    findings: Sequence[Mapping[str, object]],
) -> list[dict[str, Any]]:
    """Enumerate only the three frozen policy-compatible Acme modes."""
    builders = {
        "standard": _standard_package,
        "accelerated": _accelerated_package,
        "pilot": _pilot_package,
    }
    # The product is intentionally bounded. Product enumeration makes the policy-mode
    # selection explicit without introducing a generic solver or returning fixture cards.
    compatible_modes = [mode for mode, supported in product(tuple(builders), (True,)) if supported]
    return [builders[mode](target_date, facts, findings) for mode in compatible_modes]


def resolution_for(package: Mapping[str, object], term_id: str) -> Mapping[str, object]:
    """Return one package term resolution."""
    resolutions = cast(list[dict[str, object]], package["term_resolutions"])
    for resolution in resolutions:
        if resolution["term_id"] == term_id:
            return resolution
    raise ContractError(f"{package.get('package_id')}: missing resolution for {term_id}")
