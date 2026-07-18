# Product Reset: From Organizational State to Commitment Assurance

## Decision

The previous concept should **not** be pitched as an "Organizational State Layer," a new
enterprise control plane, or a universal source of truth. Those claims are broader than the
prototype can prove and overlap with products already offered by Glean, Atlassian, Palantir,
ServiceNow, Salesforce, and the judging panel's own companies.

The retained insight is valuable: important business facts are contextual, time-bound, and
distributed. The product should enter through a narrower, frequent, high-cost workflow where
that insight creates an immediate outcome.

## Working product

**PromiseGate**  
Internal codename: Converge  
Tagline: **Promise only what you can deliver.**

PromiseGate is a commitment preflight for B2B teams. Before a non-standard promise reaches a
customer, permission-isolated specialist agents test the promise against product readiness,
reliability, security, legal, finance, and delivery evidence. The system identifies unsupported
terms, explains every finding with evidence, generates feasible alternatives, routes human
approval, and compiles the approved package into owned obligations. A separate verification pass
then checks that rejected terms were not propagated and that every required obligation has an
owner and deadline.

The working name passed only a basic collision search. It still requires domain and trademark
clearance before any serious public launch.

The original public name should change: an active company already uses
[Converge AI](https://converge.ai/) for an AI-native business platform. Keeping "Converge" as an
internal codename preserves continuity without creating unnecessary confusion in the pitch or
GitHub repository.

## The problem

The most expensive sentence in a startup can be:

> "Yes, we can deliver that."

B2B software deals often contain custom promises about features, SLAs, security, data residency,
deployment dates, support, pricing, and implementation work. The person making the promise rarely
owns all of the systems and teams that must fulfill it. Relevant evidence is scattered across
roadmaps, architecture notes, reliability policies, security documents, capacity plans, pricing
rules, contracts, and informal messages.

Existing product categories handle important pieces of the process:

- context and work graphs help retrieve connected information;
- CPQ and revenue platforms configure products, prices, quotes, and fulfillment;
- contract systems review clauses and track signed obligations;
- IT change-management systems analyze technical change impact.

The remaining product opportunity is narrower than a universal organizational state layer:

> Before a custom customer promise is approved, teams still need a practical way to test its
> cross-functional feasibility, resolve incompatible constraints, choose an approved alternative,
> and turn that alternative into delivery obligations.

This is an inference from the adjacent market, not a claim that no competitor exists.

### Pitch-ready problem statement

Founder-led B2B software teams make custom customer commitments in proposals, calls, and contracts,
while the evidence required to validate those commitments is distributed across Product,
Reliability, Security, Legal, Finance, and Delivery. Current tools validate parts of the deal, but
the cross-functional feasibility check and handoff remain fragmented. As AI makes proposals and
sales communication faster to generate, unsupported terms can reach customers faster as well,
creating margin loss, delivery failures, contractual exposure, and damaged trust.

### One-sentence problem statement

**B2B teams can generate customer promises faster than they can verify whether the organization can
actually fulfill them.**

## The solution

PromiseGate accepts a proposed commitment in plain language, extracts its terms, and launches four
domain agents in parallel. Each agent has a different evidence scope and veto responsibility.

1. **Product Agent** — validates feature readiness, dependencies, and roadmap dates.
2. **Reliability and Security Agent** — validates SLA, architecture, data residency, and security
   constraints.
3. **Commercial and Legal Agent** — checks pricing rules, allowed terms, existing commitments, and
   approval policy.
4. **Delivery and Finance Agent** — checks implementation capacity, owners, cost, and margin.

A resolver combines only schema-valid, evidence-backed findings and prepares feasible commitment
packages. The human chooses a package. PromiseGate then prepares the proposal update, contract
terms, CRM commitment record, delivery tasks, owners, and deadlines. A read-only verifier checks
declared invariants against the resulting workspace.

The agents do not share vague prose. Findings must identify:

- the term being evaluated;
- pass, conditional, block, or unknown status;
- the exact evidence source and excerpt;
- whether the conclusion is explicit, rule-backed, or inferred;
- the owner or approval authority;
- the minimum correction required.

## Hero demonstration

### Proposed Acme offer

> Offer Acme production SSO in six weeks, 99.99% uptime, EU-only data residency, and a September 1
> go-live with no implementation fee.

### Planted organizational evidence

- SSO is production-ready on September 15; an earlier release can only be a pilot.
- Standard plans support 99.9% uptime; 99.99% requires a dedicated deployment tier.
- Full EU-only processing is available October 1; the current stack sends limited telemetry to a
  disclosed US subprocessor.
- A September 1 production launch requires expedited delivery capacity.
- A six-week custom implementation with no fee violates the deal's margin floor.

### Parallel findings

The four OpenSwarm agents visibly disagree with the original promise for different reasons. They do
not merely summarize the same documents.

| Proposed term | Product | Reliability/Security | Commercial/Legal | Delivery/Finance |
|---|---|---|---|---|
| SSO in six weeks | Pilot only | — | Must be labeled beta | Requires added support |
| 99.99% uptime | — | Dedicated tier only | Non-standard SLA approval | Higher operating cost |
| EU-only residency | — | Available October 1 | DPA exception before then | — |
| September 1 production | Feature not GA | Architecture not ready | Promise not supportable | Rush capacity required |
| No implementation fee | — | — | Exception approval | Below margin floor |

### Feasible packages

The exact numbers live in the deterministic scenario fixtures, but the demo presents three clear
options:

1. **Standard / lowest risk** — October production, supported SSO, standard SLA, EU-only processing,
   and the standard implementation fee.
2. **Accelerated premium** — September pilot, October production, dedicated reliability tier, and an
   expedited implementation fee.
3. **No-fee pilot** — limited September pilot with explicit beta, SLA, and data-processing limits;
   production terms are deferred.

The human selects one package. The system creates owned obligations and rejects every term outside
the approved package.

### Verification moment

During approval, a concurrent proposal-template update reintroduces a rejected term. The verifier
detects the regression before the package is marked ready. This is stronger than deliberately making
the first-pass mapper miss an obvious artifact.

### Honest run metrics

Only show values derived from the scenario ground truth:

- proposed terms evaluated;
- blocking or conditional terms found;
- findings with evidence;
- feasible packages generated;
- obligations with owners and deadlines;
- unapproved terms propagated;
- deterministic checks passed;
- concurrent regressions detected.

Do not show invented ROI, an arbitrary "AI confidence" score, or a universal convergence percentage.

## What changed from the old concept

| Old framing | Problem | Corrected framing |
|---|---|---|
| New Organizational State Layer | Overlaps with established context, ontology, and control-plane products | Commitment assurance is the initial product wedge |
| One current reality | Truth is contextual and temporal | Governed rules produce different correct answers for different scopes |
| Find the complete blast radius | Impossible to prove over an incomplete workspace | Report evidence-backed coverage across the connected scope |
| Independent AI verifier proves truth | A second model can repeat the same error | Deterministic invariants verify required fields, policies, and forbidden terms |
| All agents share one folder | Conflicts with OpenSwarm worktree isolation | Narrow read scopes and schema-valid handoffs through a coordinator |
| Five sequential roles | Looks like a prompt pipeline | Four evidence owners work in parallel and have real veto power |
| Pricing update as the whole product | Important but infrequent and crowded by pricing platforms | Custom customer commitments are frequent; pricing becomes one expansion case |
| Dependency graph as the main UI | Abstract and expensive to build | A term-by-domain preflight matrix makes disagreement understandable immediately |
| Universal enterprise buyer | Long sales cycle and unclear owner | Deal Desk, Sales Engineering, RevOps, or a B2B founder is the first buyer |
| Infrastructure moat from prompts | Not defensible | Future moat could come from constraint graphs, policy packs, approval outcomes, and fulfillment data |

## Market position

The pitch must acknowledge adjacent products accurately.

- [Glean](https://www.glean.com/enterprise-search) and
  [Atlassian Teamwork Graph](https://www.atlassian.com/platform/teamwork-graph) validate the need for
  connected enterprise context.
- [ServiceNow](https://www.servicenow.com/docs/r/servicenow-platform/now-assist-for-configuration-management-database-cmdb/na-cmdb-skill-impact-analysis-use.html)
  already analyzes IT change impact over dependency data.
- [Salesforce Agentforce Revenue Management](https://trailhead.salesforce.com/content/learn/modules/agentforce-revenue-management-quick-look/get-to-know-agentforce-revenue-management)
  and [DealHub](https://dealhub.io/) cover substantial quote-to-revenue workflows.
- Contract products such as [Icertis ObligationsAI](https://www.icertis.com/products/applications/obligation-management/)
  discover and track signed obligations.
- Pavan Kumar's current [Clean](https://www.tryclean.ai/) product uses grounded company context for
  B2B revenue conversations, and an earlier public description positioned Clean as shared-context
  infrastructure.

PromiseGate should never say these systems only "store information." The defensible distinction is:

> Context systems help agents know the company. Revenue and contract systems manage parts of a
> deal. PromiseGate uses bounded evidence from those systems to test a proposed custom promise,
> negotiate a feasible package, and compile the approved result into owned obligations.

## First customer and wedge

### Initial user

Heads of Sales Engineering, Deal Desk, RevOps, or founders at B2B software companies that sell
non-standard enterprise deals but do not have a mature enterprise ontology or a fully integrated
Salesforce revenue stack.

### Trigger

Before a proposal, security addendum, order form, or custom term is sent to the customer.

### Initial promise

**Catch unsupported customer commitments before signature without adding another week of internal
deal review.**

### Expansion

Customer commitments are the first wedge. The same governed change engine can later support:

- pricing and packaging transitions;
- feature deprecations;
- policy and regulatory changes;
- vendor incidents;
- launch changes.

The expansion story belongs in one pitch sentence, not in the MVP.

## Judging fit

These are role-based judging lenses, not claims about personal preferences.

| Criterion or panel signal | What the product must demonstrate |
|---|---|
| Innovation and OpenSwarm integration | Real parallel agents with separate evidence, visible disagreement, schema-valid handoffs, platform approval, and post-approval verification |
| Execution and feasibility | One bounded scenario, deterministic rules, clearly labeled simulated connectors, and a resettable end-to-end flow |
| Collaboration | Agents have distinct responsibilities and humans retain approval; the team can also show a clean two-stream build process |
| Pitch impact | A dangerous customer promise becomes three feasible packages and an auditable obligation set within the demo |
| AI accessibility | One plain-language input, plain-language explanations, no enterprise jargon in the core interface, and optional browser voice input only after the core works |
| Operational founders | The output changes proposal terms, ownership, and delivery work rather than generating a report only |
| Investor and deployment lens | A narrow buyer, repeatable trigger, measurable risk, and a credible expansion path |
| GTM lens | Direct connection to revenue integrity, deal velocity, and a clear first user |

### Panel-specific positioning

The following lenses are inferred from verified public roles and company positioning. They are not
claims about what any judge personally likes.

| Judge | Evidence-backed signal | PromiseGate response |
|---|---|---|
| Haik Decie | [OpenSwarm](https://docs.openswarm.com/what-is-open-swarm) centers parallelism, isolation, a spatial canvas, human authority, integrations, skills, and Apps | Make real parallel agents, separate scopes, visible disagreement, and approval the center of the demo |
| Alexander Smith | [My Instant AI](https://www.myinstantai.com/) emphasizes accessible, private, prepaid AI access | Use one plain-language input, understandable control, local synthetic data, and no unexplained enterprise jargon |
| Khushang Hirpara | [CLD-9](https://www.cld9.ai/) publicly positions AI-personalized products and operational delivery | Show company-specific constraints changing the actual package, not a generic recommendation |
| Arjun Vad and Amitesh Das | [Agencity](https://www.theagencity.com/) emphasizes deployment, distribution, and operating work after technology exists | Lead with a narrow buyer, a repeated pre-signature trigger, and a complete working flow rather than infrastructure ambition |
| Shiv Punjabi | The event describes a GTM role, while public activity connects him to current startup GTM work | State the ICP, adoption trigger, measurable run result, and first-customer path in direct language |
| Pavan Kumar | [Clean](https://www.tryclean.ai/) currently focuses on knowledge-grounded B2B revenue conversations; earlier public positioning also used shared-context language | Explicitly position context as an input. PromiseGate tests a consequential commitment and compiles the approved result into delivery work |

[OpenSwarm's official documentation](https://docs.openswarm.com/what-is-open-swarm) emphasizes true
parallelism, a spatial canvas, isolated agents, human authority, integrations, skills, and Apps. The
demo must use those primitives visibly. OpenSwarm Apps support an HTML frontend, optional Python
backend, JSON Schema input, and an optional skill file, but the documentation does not establish that
an App backend itself orchestrates separate canvas agents. That handoff must be proven in a runtime
spike before the two implementation streams begin.

## Credibility rules

1. Never say "we found everything." Say "we evaluated the connected scope and exposed unknowns."
2. Never call inferred evidence a fact.
3. Every block and every action must cite a source.
4. A valid exception is not a stale value.
5. Historical artifacts are immutable.
6. The verifier checks declared invariants; it does not certify global truth.
7. External SaaS writes are simulated in the MVP and labeled as such.
8. Agent reasoning is not stored as evidence; source artifacts are.
9. A failed or malformed agent result must appear as unknown or failed, never as a fabricated pass.
10. The platform story is future direction, not a capability claim about the prototype.

## Theme coverage

- **Natural-language processing:** extract a proposed customer commitment and its conditions.
- **Task automation:** prepare proposal changes, approvals, CRM records, and delivery obligations.
- **Personalized recommendations:** use company-specific policies, capacity, and product readiness.
- **Voice:** optional browser speech input after the deterministic demo is stable.

## Final thesis

**PromiseGate prevents B2B teams from making promises they cannot deliver. Using OpenSwarm,
permission-isolated specialist agents independently test a proposed customer commitment against
product, reliability, security, commercial, and delivery evidence; generate feasible alternatives;
route human approval; and compile the approved promise into owned, verifiable obligations.**
