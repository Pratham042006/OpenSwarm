# Product specification

## 1. Product definition

### Category

**Pre-signature compositional deal assurance**

### Plain-language description

**Acceptance testing for non-standard enterprise offers.**

### Core job

Before a proposal, order form, email, or contract redline is sent to a customer, determine whether
the exact bundle of promised product, SLA, security, delivery, and commercial terms can be fulfilled
together under current evidence and policy.

### Product sentence

The product decomposes an offer into atomic commitments, asks separately scoped domain agents for
evidence and constraints, calculates the smallest cross-domain conflict and a frontier of minimally
changed feasible packages, binds human approval to the exact selected package, and verifies the
final customer artifact against that approval.

## 2. Problem statement

Enterprise deals are validated through fragmented controls. CPQ checks configured products and
prices. Security tools validate approved answers. Legal reviews clauses. Presales identifies product
gaps. Services teams assess capacity and delivery cost. The customer-facing offer combines terms
from all of these domains.

Individually plausible commitments can become impossible when combined. A six-week implementation
may be possible only through a paid partner; a 99.99% SLA may require a dedicated architecture that
cannot be ready in six weeks; full EU-only processing may not coexist with a current telemetry path;
and waiving implementation fees may violate the margin floor required by the accelerated delivery
plan.

Many teams therefore lack one pre-signature test of whether the **exact commitment bundle** is
jointly deliverable. Cross-domain collisions are often found during late contract review,
implementation handoff, or onboarding, when renegotiation is expensive and trust has already been
damaged.

### One-sentence problem

**A deal can pass every team's local check and still fail as a whole.**

## 3. Solution statement

The product reads exact customer wording and creates typed commitments. Four OpenSwarm specialist
agents independently inspect only the evidence within their authority. Each returns source-backed
findings, hard constraints, conditional alternatives, preconditions, validity dates, and the
required human owner.

A deterministic engine then:

1. validates evidence integrity and scope;
2. tests whether all requested commitments can coexist;
3. returns an unsatisfied core when the requested deal is impossible;
4. synthesizes policy-defined alternatives using real calculations;
5. removes dominated alternatives to produce a feasible frontier;
6. recomputes when the human locks a priority such as date, residency, reliability, or cost;
7. binds approval to a canonical SHA-256 package digest;
8. compiles the approved package into an exact commitment manifest and owned obligations; and
9. compares the final customer-facing artifact to the approved manifest, blocking any rejected or
   altered promise that survived.

The AI gathers and explains evidence. Deterministic rules decide feasibility. A human decides which
trade-off is commercially authorized.

## 4. Novelty-bearing mechanism

The product must visibly prove all of these. Removing any one makes the demo easier to dismiss as an
existing category with extra agents.

### 4.1 Compositional failure

Each requested capability exists somewhere, but the complete bundle is impossible. The UI must show
the cross-domain collision, not only a list of red flags.

### 4.2 Minimal unsatisfied core

The engine identifies the smallest set of commitments and constraints that cannot coexist. Example:

```text
Locked: September 1 production + 99.99% + EU-only
Conflict:
- dedicated reliability tier becomes operational October 1
- EU-only processing becomes operational October 1
Minimum relaxation:
- change September 1 from production to a capped pilot, or
- move production to October 1
```

### 4.3 Feasible frontier

Alternatives must be derived from rules and evidence, not three static JSON cards. The engine may
enumerate the bounded Acme option space with standard-library code and remove dominated packages.
It must not build a general optimization framework.

At least two inputs must change eligibility:

- changing the production target to October 1;
- reducing available pilot budget from $10,000 to $7,000.

### 4.4 Priority-locked renegotiation

The user can mark specific outcomes as hard:

- fastest usable access;
- EU-only processing;
- 99.99% production SLA;
- zero customer implementation fee.

The engine recomputes and must be allowed to return **no feasible package**. Unknown or impossible
must never be presented as safe.

### 4.5 Digest-bound approval

Approval covers one exact package, not a package name. If any term, economics field, approval role,
or obligation preview changes, the digest changes and the old approval is invalid.

### 4.6 Blind final-artifact verification

The verifier compares the approved manifest with the resulting proposal and obligations. It does not
trust the package compiler's success claim or use a second LLM as proof. A planted concurrent edit
must reintroduce a rejected term and be blocked.

## 5. Users and trigger

### First users

- founders selling customized B2B software;
- Sales Engineering leaders;
- Deal Desk and RevOps teams;
- delivery leaders approving non-standard implementation promises.

### Trigger

Immediately before a non-standard proposal, order form, custom term, or contract redline is sent to
the customer.

### Initial value proposition

**Test the whole non-standard deal before the customer receives it.**

## 6. Functional requirements

| ID | Requirement | Acceptance evidence |
|---|---|---|
| FR-01 | Parse exact proposal wording into five typed commitments | Source spans are retained |
| FR-02 | Run four actual, separately scoped OpenSwarm specialists | Four child agent results are visible |
| FR-03 | Validate every finding against the agent scope and artifact registry | Out-of-scope finding fails |
| FR-04 | Require exact excerpts and artifact digests for non-unknown findings | Altered excerpt fails |
| FR-05 | Detect joint infeasibility and return a minimal conflict set | Frozen Acme conflict matches ground truth |
| FR-06 | Generate rule-derived eligible alternatives | Date and budget mutations change eligibility |
| FR-07 | Recompute the frontier under human priority locks | Impossible locks produce no package |
| FR-08 | Require complete role approvals for the exact package digest | Missing role or digest mismatch blocks execution |
| FR-09 | Compile owner, deadline, acceptance check, and trace for every obligation | Missing metadata fails verification |
| FR-10 | Detect forbidden terms in the final proposal | Planted regression is always caught |
| FR-11 | Reset to canonical Acme state | Reset completes without modifying fixtures |
| FR-12 | Render all states without depending on color | Keyboard and text labels pass UI tests |

## 7. Non-functional requirements

- Deterministic policy output for identical normalized findings.
- No network dependency on the critical demo path.
- Canonical benchmark data is immutable.
- Generated runs live only under `runs/<run_id>/`.
- Every public payload validates against `contracts/v1/`.
- Missing or malformed agent output is visible, never silently repaired.
- Essential App state is recoverable after refresh.
- The complete live path runs successfully three times after reset.
- The three-minute pitch path leaves at least 30 seconds of buffer.

## 8. Out of scope

Do not build:

- RFP or security-questionnaire generation;
- CPQ, catalogs, pricing engines, billing, or order fulfillment;
- CLM, redlining, clause libraries, or post-signature obligation tracking;
- enterprise search, RAG infrastructure, context graphs, or vector databases;
- services resource planning;
- CRM, Jira, Slack, or contract-system writes in the MVP;
- generic workflow, approval, agent, or ontology frameworks;
- authentication, multitenancy, or external cloud hosting;
- arbitrary confidence, ROI, risk, or convergence scores;
- a second business scenario before the Acme path is reliable.

## 9. Measured demo outputs

Only scenario-derived facts may appear:

- commitments extracted;
- findings backed by exact evidence;
- blocking and conditional findings;
- cross-domain collisions;
- eligible packages under the current locks;
- required approvals;
- obligations with complete metadata;
- unapproved claims found in the final artifact;
- deterministic checks passed.

Do not present scenario counts as production accuracy or business ROI.

## 10. Product claims

Use:

- evidence-backed;
- independently scoped;
- jointly feasible under the supplied constraints;
- human-approved;
- simulated connectors representing production integrations;
- “the prototype detected...”

Avoid:

- first, only, or nobody else does this;
- guarantee, fully verified, or legally/security approved;
- one source of truth, nervous system, or organizational operating system;
- replace CPQ/CLM/RFP/PSA/CRM;
- all integrations are live;
- AI consensus proves feasibility.

## 11. Definition of MVP done

The MVP is done only when a clean installed OpenSwarm instance can import the release dashboard,
run four real specialist agents, send their validated result to the native App, let a human select
and approve an exact package, generate the commitment manifest, detect the planted regression, and
rerun from reset three consecutive times without hand-editing files.
