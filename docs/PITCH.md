# PromiseGate Pitch and Demo Script

## Core language

**Tagline:** Promise only what you can deliver.

**One sentence:** Before a custom promise reaches a customer, PromiseGate asks every team that must
deliver it.

**Category:** Commitment assurance for B2B teams.

**Positioning:** Context systems help agents know the company. PromiseGate tests whether a proposed
promise is actually supportable and turns the approved answer into owned delivery work.

## Three-minute pitch

### 0:00–0:20 — Hook

> The most expensive sentence in a startup is: "Yes, we can deliver that." A sales rep promises SSO,
> 99.99% uptime, EU-only data, and a six-week launch. Product, Security, Reliability, and Delivery
> learn about it after the customer does.

### 0:20–0:38 — Problem

> The evidence needed to validate that promise exists, but it is scattered across roadmaps,
> policies, contracts, capacity plans, and team knowledge. AI now helps teams generate proposals
> faster, but internal feasibility review has not become faster with it.

### 0:38–0:52 — Product

> PromiseGate is a commitment preflight built on OpenSwarm. Before a non-standard term reaches a
> customer, specialist agents independently test it, expose conflicts with evidence, and compile an
> approved alternative into owned obligations.

### 0:52–2:03 — Live demonstration

1. Enter or speak the Acme proposal.
2. Launch the Product, Reliability/Security, Commercial/Legal, and Delivery/Finance agents in
   parallel on the OpenSwarm canvas.
3. Show the preflight matrix filling in as each agent returns evidence.
4. Reveal that four of the five terms are blocked or conditional for different reasons.
5. Show three feasible packages.
6. Approve the recommended package.
7. Show proposal edits, contract terms, the CRM commitment record, owners, and deadlines.
8. Run the read-only verifier.
9. Let it catch a concurrent template regression that reintroduced one rejected term.
10. Resolve the regression and rerun the checks.

### 2:03–2:25 — Measured result

> In this run, PromiseGate evaluated five proposed terms, found four unsupported or conditional
> commitments with source evidence, generated three feasible packages, assigned every approved
> obligation, and stopped one rejected term from reaching the final proposal.

Use the exact measured numbers produced by the final scenario. Change this line if the fixtures
change.

### 2:25–2:42 — Why a swarm

> One model can summarize a deal. It should not simultaneously represent Product, certify Security,
> approve a non-standard SLA, defend margin, and verify its own work. These agents have different
> evidence, different permissions, and real veto power. OpenSwarm makes that disagreement and the
> human decision visible.

### 2:42–3:00 — Buyer and close

> We start with founders, Sales Engineering, and Deal Desk teams selling customized B2B software.
> Customer commitments are the first wedge; the same change-assurance engine can later handle
> pricing, product, and policy changes. PromiseGate: promise only what you can deliver.

## Demo screen hierarchy

The custom OpenSwarm App should prioritize four views:

1. **Proposed promise** — one sentence and five extracted terms.
2. **Live preflight matrix** — terms as rows, domain agents as columns, with evidence on click.
3. **Feasible packages** — clear trade-offs and one approval action.
4. **Obligation and verification report** — owner, deadline, evidence, and pass/fail checks.

Do not make a generic dependency graph the primary screen. The OpenSwarm canvas already visualizes
the swarm; the App should visualize the decision.

## Judge Q&A

### Isn't this Glean, Atlassian, or another knowledge graph?

> Those systems provide connected context. PromiseGate consumes bounded context to evaluate one
> proposed customer commitment, resolve incompatible constraints, and compile the approved result
> into delivery obligations. We are not replacing the context layer.

### Isn't this Salesforce, CPQ, or DealHub?

> Those platforms are strong at product configuration, pricing, quoting, contracts, and
> quote-to-cash. Our prototype focuses on the cross-functional feasibility question that also needs
> product readiness, reliability, security architecture, delivery capacity, and margin evidence.
> In production, PromiseGate could sit before or inside those workflows.

### Couldn't one LLM do this?

> One LLM can generate an answer, but it should not own every domain, approve its own exception, and
> verify itself. Our agents have separate evidence scopes and veto responsibilities, then hand off
> schema-valid findings to a human-controlled resolver.

### How do you know the agents are right?

> Every finding cites evidence and is classified as explicit, rule-backed, or inferred. Inferred
> conclusions require review. After approval, deterministic checks verify required owners,
> deadlines, approved terms, forbidden mutations, and unresolved contradictions across the scoped
> workspace.

### Do you discover every consequence?

> No system can prove that over information it cannot access. We report coverage across the
> connected scope, make unknowns visible, and never convert missing evidence into a pass.

### Are the integrations live?

> The agents genuinely inspect the supplied workspace and produce validated results. The external
> CRM, contract, and task updates are simulated connectors in this MVP and are labeled as such.

### What is defensible?

> Not the prompts. A defensible product could accumulate organization-specific constraint graphs,
> approved policy packs, fulfillment outcomes, reusable commitment tests, and integration-specific
> action semantics. That is the direction, not a moat we claim to have built today.

### Who pays?

> Initially, founders, Sales Engineering, Deal Desk, and RevOps teams at B2B software companies that
> sell customized enterprise deals without a fully integrated enterprise revenue stack.

### Why OpenSwarm?

> The work is genuinely parallel and cross-functional. OpenSwarm gives each domain agent an isolated
> scope, shows all investigations at once, preserves human authority at the approval point, and lets
> us package the result as a reusable App and skill.

## Claims to avoid on stage

- "Nobody has solved this."
- "We invented organizational state."
- "We found the complete blast radius."
- "We proved the whole company converged."
- "Our verifier guarantees truth."
- "All integrations are live."
- Unsupported market size, accuracy, ROI, or judge-preference claims.
