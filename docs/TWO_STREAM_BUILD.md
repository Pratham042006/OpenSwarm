# Two-Laptop Build Plan

## Principle

Two laptops should use two independent clones of the same GitHub repository. They must not edit a
shared physical directory or sync source through Drive or Dropbox.

After a short serial foundation phase:

- **Stream A owns correctness:** scenario data, evidence extraction, rules, package generation,
  obligations, mutation simulation, verification, and evaluation.
- **Stream B owns the OpenSwarm experience:** real agent configuration, coordinator handoffs, the App
  interface, approval UX, reset/recovery, and the demo.

The only bridge is a versioned, schema-validated `RunBundle`.

## Gate 0: serial work before the split

Do not start both models from an empty repository. Complete and merge these items first.

### 1. Runtime proof

Against the exact installed OpenSwarm version, prove the smallest possible flow:

1. Import and run a repository-backed App.
2. Confirm `index.html`, `schema.json`, `meta.json`, and optional `backend.py` behavior.
3. Confirm whether the App backend can import a sibling Python package.
4. Run one agent against a scoped workspace and obtain structured JSON.
5. Prove the supported handoff from agent/coordinator output into the App.
6. Prove the human approval mechanism.
7. Confirm whether external CDN assets work; essential visuals should not require them.
8. Reset and rerun the spike.

OpenSwarm's documentation confirms Apps and optional Python backends, but it does not prove that an
App backend can orchestrate separate canvas agents. The product must not fake agent execution inside
`backend.py`.

### 2. Freeze the Acme scenario

Create the proposal, domain evidence, three feasible packages, required obligations, forbidden
terms, and the concurrent regression fixture. Freeze the exact expected result.

### 3. Freeze contracts

Create:

```text
contracts/v1/
├── decision-request.schema.json
├── agent-finding.schema.json
├── approval-request.schema.json
├── run-bundle.schema.json
└── examples/
    ├── acme-analyzed.json
    └── acme-verified.json
```

Both examples must validate in CI. Tag the merge commit `contract-v1`.

### 4. Establish the skeleton

```text
.
├── contracts/                 # Integration owner; read-only to both streams
├── promisegate_core/          # Stream A
├── workspace/                 # Stream A
├── scenarios/                 # Stream A
├── tests/core/                # Stream A
├── openswarm-app/
│   ├── backend.py             # Stream A: public adapter only
│   ├── index.html             # Stream B
│   ├── app.js                 # Stream B
│   ├── styles.css             # Stream B
│   ├── schema.json            # Stream B, frozen input shape
│   ├── meta.json              # Stream B
│   └── SKILL.md               # Stream B
├── agents/                    # Stream B
├── skills/                    # Stream B
├── templates/                 # Stream B
├── tests/app/                 # Stream B
├── tests/integration/         # Integration owner
├── docs/demo/                 # Stream B
├── docs/ownership.md          # Integration owner
└── .github/                   # Integration owner
```

Root files, dependency configuration, CI, contracts, and shared formatting config are owned only by
the integration owner after the split.

## Public contract

### Decision request

```json
{
  "contract_version": "1.0",
  "scenario_id": "acme-enterprise-commitment",
  "proposal_text": "Offer Acme production SSO in six weeks...",
  "structured_override": null
}
```

### RunBundle outline

```json
{
  "contract_version": "1.0",
  "run_id": "run_acme_001",
  "phase": "awaiting_approval",
  "proposal": {
    "raw_text": "...",
    "terms": []
  },
  "agents": [],
  "findings": [],
  "packages": [],
  "selected_package_id": null,
  "obligations": [],
  "actions": [],
  "metrics": {},
  "verification": null,
  "unknowns": [],
  "errors": []
}
```

Valid phases:

```text
analyzing
awaiting_approval
approved
executing
verifying
verified
partially_verified
failed
```

Every finding must include:

```text
finding_id
agent_id
term_id
status: pass | conditional | block | unknown
claim
evidence_ref
evidence_excerpt
basis: explicit | rule | inferred
severity
required_change
approval_owner
```

Every obligation must include:

```text
obligation_id
approved_term_id
title
owner
deadline
source_finding_ids
status
```

Rules:

- IDs are stable and deterministic within a run.
- Unknown is never converted to pass.
- UI color, animation, and coordinates do not belong in engine output.
- Hidden model reasoning does not belong in the contract.
- Compatible changes are optional additions.
- Breaking changes require `contracts/v2/`.
- Both streams run schema conformance tests.

### Public Python boundary

The App adapter imports only an interface equivalent to:

```python
def analyze(request: Mapping[str, object], run_directory: Path) -> dict[str, object]: ...

def approve_and_execute(
    run_id: str,
    approval: Mapping[str, object],
    run_directory: Path,
) -> dict[str, object]: ...
```

Both functions return a schema-valid `RunBundle`. Stream B must never import internal classifiers,
rules, fixture loaders, or mutation helpers.

## Stream A: Truth Engine

### Owned paths

```text
promisegate_core/**
workspace/**
scenarios/**
tests/core/**
scripts/evaluate*
openswarm-app/backend.py
```

`contracts/**` is read-only.

### Deliverables

1. Realistic Acme proposal and separate domain evidence.
2. Ground truth for supported, conditional, blocked, and unknown terms.
3. Deterministic artifact loading and evidence references.
4. Schema validation and normalization of agent findings.
5. Rule-backed conflict evaluation.
6. Three deterministic feasible packages assembled from validated findings.
7. Obligation compilation with owners and deadlines.
8. Approval enforcement and isolated simulated mutation.
9. Read-only verification against declared invariants.
10. Transparent metrics and a public API returning `RunBundle`.

### Definition of done

- The engine runs without OpenSwarm or a browser.
- Every block and action cites evidence.
- Inferred findings require review.
- The selected package contains no mutually incompatible terms.
- Unapproved terms cannot execute.
- Every required obligation has an owner and deadline.
- The concurrent proposal regression is detected.
- The workspace resets deterministically.
- Analyzed and verified outputs match the frozen contract.

## Stream B: OpenSwarm Product Experience

### Owned paths

```text
openswarm-app/index.html
openswarm-app/app.js
openswarm-app/styles.css
openswarm-app/schema.json
openswarm-app/meta.json
openswarm-app/SKILL.md
agents/**
skills/**
templates/**
tests/app/**
docs/demo/**
```

`contracts/**`, `promisegate_core/**`, `workspace/**`, `scenarios/**`, and
`openswarm-app/backend.py` are read-only.

### Deliverables

1. App UI built first against the two golden `RunBundle` fixtures.
2. Proposed-promise and extracted-term view.
3. Live term-by-domain preflight matrix with evidence drill-down.
4. Feasible-package comparison and one clear approval action.
5. Obligation and deterministic verification report.
6. Four real domain-agent instructions with narrow scopes and output contracts.
7. Coordinator instructions that validate and aggregate findings without inventing missing results.
8. Human approval, reset, retry, and degraded/error states.
9. OpenSwarm-native installation and demo instructions.

### Definition of done

- The UI renders analyzed and verified golden fixtures without engine access.
- Essential visuals work without a network or CDN.
- The four domain agents run in parallel or via a supported coordinator/subagent pattern.
- Agent findings validate against the frozen schema.
- The UI cannot mark an action safe or mutate workspace data directly.
- Missing output appears as unknown or error.
- The real OpenSwarm runtime can run and reset the demo three times.
- No Vercel, Render, separate API server, or other deployment is required.

## Git strategy

### Branches

```text
main
integration
stream/truth-engine
stream/openswarm-experience
```

Both stream branches start from the tagged `contract-v1` commit. Each laptop has its own clone.

### Ownership rules

1. No direct pushes to `main`.
2. Only one integration owner merges into `integration`.
3. Each model edits only its owned paths.
4. No repository-wide cleanup, formatting, or file moves from stream branches.
5. Dependency changes and contract changes are separate integration-owner commits.
6. Commit small vertical slices and push frequently.
7. Rebase or merge `integration` only at declared gates, not continuously during active edits.
8. Use `CODEOWNERS` or `docs/ownership.md` to encode the boundary.

## Parallel milestones

### Milestone 1

Stream A:

- workspace and ground truth;
- loader and rules;
- analyzed real `RunBundle`.

Stream B:

- complete visual shell;
- preflight matrix;
- package and obligation screens using golden fixtures.

### Integration Gate 1

Replace the analyzed fixture with Stream A output. Stream B should require no mapping rewrite. If it
does, the contract was incomplete.

### Milestone 2

Stream A:

- approval enforcement;
- simulated actions;
- verifier and metrics;
- verified `RunBundle`.

Stream B:

- agent scopes and prompts;
- coordinator handoff;
- approval round trip;
- reset and error handling.

### Integration Gate 2

Prove the native flow:

```text
Proposal input
→ parallel OpenSwarm domain agents
→ schema validation
→ truth-engine package generation
→ human approval
→ isolated simulated actions
→ deterministic verification
→ final App report
```

No manual copying between stages.

### Reliability Gate

Run the complete demo three times from a clean reset:

- same critical findings each time;
- zero unapproved terms propagated;
- concurrent regression caught;
- invalid agent JSON fails visibly;
- essential UI works offline;
- total live flow fits the pitch window.

## Scope deliberately excluded

- live Salesforce, Stripe, Jira, Slack, or contract writes;
- enterprise-wide indexing;
- a universal ontology;
- production authentication and tenancy;
- generic rule-builder UI;
- resumable distributed transactions;
- model fine-tuning;
- multiple full scenarios;
- a separate hosted service;
- decorative confidence and ROI scores.

## Integration owner checklist

- Freeze the product and scenario before code.
- Prove the actual OpenSwarm runtime contract.
- Freeze and tag `contract-v1`.
- Create both stream branches from the same commit.
- Enforce path ownership.
- Merge only at Gate 1 and Gate 2.
- Freeze features after the reliability gate and spend remaining time on pitch delivery.
