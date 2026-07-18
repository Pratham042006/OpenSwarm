"""Deterministic Acme conflict-core synthesis."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date

from converge_core.rules import PolicyFacts

CRITICAL_TERMS = ["term_launch", "term_sla", "term_residency"]
CRITICAL_RULES = ["RULE_SLA_EFFECTIVE_DATE", "RULE_RESIDENCY", "RULE_DELIVERY_SLOT"]


def build_conflict_core(
    target_date: str,
    facts: PolicyFacts,
    priority_locks: Sequence[Mapping[str, object]],
    eligible_package_count: int,
    minimal_lock_terms: Sequence[str] = (),
) -> dict[str, object] | None:
    """Return the required cross-domain core when the request or locks remain impossible."""
    requested_before_support = date.fromisoformat(target_date) < max(
        facts.dedicated_tier_date, facts.eu_only_date, facts.production_date
    )
    hard_terms = {str(lock["term_id"]) for lock in priority_locks if lock.get("mode") == "hard"}
    locked_critical = set(CRITICAL_TERMS) <= hard_terms
    if eligible_package_count == 0 and len(minimal_lock_terms) >= 2:
        rule_by_term = {
            "term_sso": "RULE_FEATURE_GA",
            "term_sla": "RULE_SLA_EFFECTIVE_DATE",
            "term_residency": "RULE_RESIDENCY",
            "term_launch": "RULE_DELIVERY_SLOT",
            "term_fee": "RULE_NO_FEE_PILOT",
        }
        term_ids = list(dict.fromkeys(minimal_lock_terms))
        return {
            "term_ids": term_ids,
            "rule_ids": list(dict.fromkeys(rule_by_term[term_id] for term_id in term_ids)),
            "summary": (
                "The current hard priorities cannot coexist in any supported Acme policy mode."
            ),
            "minimum_relaxations": [
                "Relax one hard priority or change September production to a capped pilot."
            ],
        }
    if not requested_before_support and eligible_package_count > 0 and not locked_critical:
        return None
    if not requested_before_support and eligible_package_count > 0:
        return None
    if not requested_before_support and eligible_package_count == 0:
        term_ids = sorted(hard_terms) if len(hard_terms) >= 2 else ["term_launch", "term_fee"]
        return {
            "term_ids": term_ids,
            "rule_ids": ["RULE_NO_FEE_PILOT", "RULE_DELIVERY_SLOT"],
            "summary": "The current hard priorities do not match any supported Acme policy mode.",
            "minimum_relaxations": [
                "Relax at least one hard priority or restore sufficient pilot budget."
            ],
        }
    return {
        "term_ids": list(CRITICAL_TERMS),
        "rule_ids": list(CRITICAL_RULES),
        "summary": (
            "September 1 production cannot coexist with 99.99% and EU-only processing "
            "because both supporting capabilities become operational October 1."
        ),
        "minimum_relaxations": [
            "Change September 1 from production to a capped pilot.",
            "Move production, 99.99%, and EU-only processing to October 1.",
        ],
    }
