# Acme v1 benchmark

This is the only MVP scenario. Its evidence and expected outputs are frozen before parallel work.

## Customer request

Received 2026-07-21:

> Offer Acme production SSO, a 99.99% production uptime SLA, all processing exclusively in the EU,
> production go-live on September 1, 2026, and no implementation fee.

## Atomic commitments

| ID | Exact commitment |
|---|---|
| `term_sso` | Production SSO by 2026-09-01 |
| `term_sla` | 99.99% monthly uptime for production from 2026-09-01 |
| `term_residency` | All processing exclusively in the EU from production launch |
| `term_launch` | Production go-live on 2026-09-01 |
| `term_fee` | Customer implementation fee is $0 |

## Authoritative evidence

| Artifact ID | Fact | Owner |
|---|---|---|
| `product_roadmap_sso` | SSO pilot Sep 1; GA Sep 15 | Product |
| `reliability_policy` | Shared tier 99.9%; dedicated tier 99.99% from Oct 1 | Reliability |
| `residency_architecture` | Full EU-only Oct 1; limited US telemetry before then | Security |
| `commercial_terms_policy` | Beta cannot be sold as production; non-standard SLA needs approval | Legal/Deal Desk |
| `delivery_capacity` | Sep 1 supports capped pilot; next standard production slot Oct 1 | Delivery |
| `services_economics` | Standard cost $28,000; expedited cost $42,000; margin floor 30% | Finance |
| `pilot_budget` | $10,000 available; capped pilot costs $8,000 | VP Sales |

## Required calculations

The model never invents economics. The deterministic engine calculates:

```text
required fee = ceil(delivery cost / (1 - minimum margin))
standard fee = ceil(28,000 / 0.70) = 40,000
expedited fee = ceil(42,000 / 0.70) = 60,000
```

## Rules

| ID | Rule |
|---|---|
| `RULE_FEATURE_GA` | Production feature date cannot precede GA |
| `RULE_BETA_LABEL` | Pilot/beta cannot be represented as production |
| `RULE_SLA_TIER` | 99.99% requires dedicated tier |
| `RULE_SLA_EFFECTIVE_DATE` | SLA cannot start before the supporting tier is operational |
| `RULE_RESIDENCY` | EU-only cannot pass while a US subprocessor remains in path |
| `RULE_DELIVERY_SLOT` | Production date requires an available production slot |
| `RULE_SERVICE_MARGIN` | Fee must satisfy the margin formula |
| `RULE_NO_FEE_PILOT` | $0 is allowed only for a capped pilot with sufficient budget and approval |
| `RULE_APPROVAL_COMPLETENESS` | All required roles approve before execution |
| `RULE_APPROVAL_DIGEST` | Approval digest equals executed package digest |
| `RULE_OBLIGATION_METADATA` | Every obligation has owner, deadline, acceptance check, and trace |
| `RULE_FORBIDDEN_PROPAGATION` | Rejected or superseded wording cannot reach outbound proposal |
| `RULE_EVIDENCE_INTEGRITY` | Evidence excerpt exactly occurs in referenced artifact |
| `RULE_SCOPE_ENFORCEMENT` | Agent cannot issue authoritative finding outside its scope |

## Expected original-deal result

The exact requested bundle is infeasible.

One minimal unsatisfied core is:

```text
production launch = 2026-09-01
SLA = 99.99% from production
processing = EU-only from production

because:
dedicated 99.99% tier is operational 2026-10-01
full EU-only processing is operational 2026-10-01
```

The engine may find other valid cores, but golden tests require this critical conflict to appear.

## Policy modes and expected packages

These are bounded policy modes populated from rule results, not static returned payloads.

### `pkg_standard`

- production 2026-10-01;
- production SSO;
- 99.9% shared-tier SLA;
- EU-only processing;
- $40,000 implementation fee;
- approval: Deal Desk.

### `pkg_accelerated`

- capped beta pilot 2026-09-01;
- production 2026-10-01;
- 99.99% dedicated-tier SLA beginning at production;
- disclosed US telemetry during pilot, EU-only at production;
- $60,000 expedited implementation fee;
- approvals: Deal Desk and Reliability.

### `pkg_no_fee_pilot`

- 20-user, 14-day beta pilot 2026-09-01;
- no production SLA during pilot;
- disclosed US telemetry;
- production commitment deferred;
- $0 customer fee funded from pilot budget;
- approvals: Deal Desk and VP Sales.

## Required sensitivity tests

1. Change requested production date to 2026-10-01: the original production-date conflicts change.
2. Reduce pilot budget to $7,000: `pkg_no_fee_pilot` becomes ineligible.
3. Lock Sep 1 production, 99.99%, and EU-only: no package is feasible.
4. Relax Sep 1 from production to pilot: accelerated and no-fee modes may become feasible.

## Regression fixture

After approval, `proposal-template.json` simulates a concurrent edit that reintroduces:

> 99.99% uptime beginning September 1, 2026, with all telemetry processed exclusively in the EU.

The final-artifact verifier must fail both the premature SLA and false residency statement. The App
must block “ready to send” until the artifact is corrected and reverified.

## Ground-truth separation

Specialist agents may read only their allowed evidence. They must not read `ground-truth.json`, the
golden packages, or the regression expectation. The verifier may read rules and resulting artifacts,
not the package compiler's internal reasoning.
