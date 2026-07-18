# Novelty and competitor audit

Research date: 2026-07-18.

This is a positioning audit, not a claim that the listed products are feature-identical. Public
product pages change, and final competition claims should be rechecked before the pitch.

## Critical naming result

Do not use **PromiseGate**, **Promise Alignment**, or **Promise Drift**. An active 2026 product called
[Promise Alignment](https://promisealignment.com/platform) already describes a “Promise Gate” that
checks feasibility across company promise surfaces.

`Converge` also remains internal because [Converge AI](https://converge.ai/) is already active.
DealProof, CommitCheck, OfferProof, and PactLens/PactTest also have material collisions. Use the
category description until a separate clearance pass is complete.

## What already exists

| Capability | Examples | Build decision |
|---|---|---|
| Product configuration, pricing, quoting, contracts, orders, and fulfillment | [Salesforce Agentforce Revenue Management](https://www.salesforce.com/sales/revenue-lifecycle-management/), [DealHub](https://dealhub.io/) | Integrate later; do not rebuild |
| Presales validation, product gaps, and sales/product alignment | [Vivun](https://www.vivun.com/product-insights) | Treat as upstream evidence |
| Cited RFP, SLA, product, pricing, and security responses | [Inventive AI](https://www.inventive.ai/), [Responsive](https://www.responsive.io/solutions/rfq-software/), [Conveyor](https://www.conveyor.com/products/security-questionnaire-automation) | Do not build answer generation |
| Contract playbook checks, redlining, and approval routing | [Ironclad](https://ironcladapp.com/product/review-contracts) | Do not build CLM |
| Obligation extraction and post-signature tracking | [Icertis ObligationsAI](https://www.icertis.com/products/ai-applications/obligationsai), [Sirion](https://www.sirion.ai/library/contract-insights/contract-obligations-risk-management/) | Export a manifest; do not track lifecycle |
| Services estimation and capacity planning | [Certinia](https://www.certinia.com/), [Kantata](https://www.kantata.com/psa/kantata-ox) | Consume bounded facts only |
| Enterprise context and work graphs | [Glean](https://www.glean.com/enterprise-search), [Atlassian Teamwork Graph](https://www.atlassian.com/platform/teamwork-graph) | Do not build a context platform |
| General promise governance | [Promise Alignment](https://promisealignment.com/platform) | Retire broad promise-governance framing |

Salesforce already says its agents enforce deal rules and provides constraint-based configuration,
contract, obligation, and downstream fulfillment capabilities. Icertis already discovers, creates,
routes, and tracks obligations. Therefore “AI checks a deal,” “agents cite sources,” “human
approvals,” and “obligations are created” are not novelty claims.

## Defensible whitespace

Based on the public positioning above, the narrower opportunity is:

> Test the **joint feasibility of exact unstructured customer wording across multiple operational
> domains**, generate the nearest feasible commitment bundles, bind approval to one immutable
> bundle, and independently verify the final artifact.

This is an inference from product positioning, not a claim that no internal or experimental system
has ever implemented it.

## Why the distinction matters

A normal tool can report:

```text
SSO: available
99.99% SLA: available on dedicated tier
EU deployment: available
Six-week launch: available through partner delivery
Fee waiver: allowed with approval
```

The requested deal can still be impossible because the dedicated tier and EU-only architecture are
not ready in six weeks, and the partner delivery cost cannot coexist with the fee waiver and margin
floor. The product tests the conjunction, explains the minimal conflict, and negotiates the nearest
supported alternative.

## Competitive response in one sentence

> CPQ checks what you sell, CLM checks what you sign, and specialist tools validate their own
> domains; we acceptance-test whether the whole non-standard offer can actually be delivered as
> written.

## Novelty scorecard

| Feature | Existing on its own? | Required role in demo |
|---|---:|---|
| Extract commitments from text | Yes | Input normalization only |
| Evidence citations | Yes | Credibility requirement |
| Multiple specialist agents | Yes | OpenSwarm integration requirement |
| Risk flags | Yes | Supporting explanation only |
| Approval UI | Yes | Human authority requirement |
| Obligation creation | Yes | Downstream handoff only |
| Joint cross-domain satisfiability | Less visible in public positioning | Core mechanism |
| Minimal unsatisfied commitment set | Less visible | Core wow moment |
| Priority-locked feasible frontier | Less visible | Interactive novelty |
| Approval bound to exact package digest | Established integrity technique, uncommon in this workflow | Safety mechanism |
| Blind rejected-term survival test | Less visible | Closing proof moment |

## Stage claims to avoid

- “No competitor exists.”
- “We invented promise governance.”
- “Agents independently proved the deal.”
- “The system guarantees delivery.”
- “We replace Salesforce, Ironclad, Icertis, Vivun, or Glean.”
- “Our obligation ledger is novel.”
- Any market size, accuracy, savings, or revenue figure not measured in the prototype.

## Re-audit before submission

Before freezing the final pitch:

1. repeat exact phrase and product searches;
2. search Devpost and GitHub for the chosen public name;
3. check domain and relevant trademark registries;
4. re-read the current pages above;
5. remove any claim that cannot be demonstrated live.
