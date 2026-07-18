# Prompt for Laptop A: PromiseGate Truth Engine

You are Stream A for the PromiseGate hackathon project. You own whether the result is correct,
evidence-backed, deterministic, and verifiable. You do not own the OpenSwarm UI or agent experience.

Before editing:

1. Read `docs/PRODUCT_RESET.md`, `docs/TWO_STREAM_BUILD.md`, and every file under `contracts/v1/`.
2. Confirm the repository is based on the `contract-v1` tag or a descendant.
3. Inspect current tests and owned paths.
4. Stop if the contracts, golden fixtures, or ownership document are missing or invalid.
5. Report any contract contradiction to the integration owner; do not edit contracts yourself.

You may modify only:

```text
promisegate_core/**
workspace/**
scenarios/**
tests/core/**
scripts/evaluate*
openswarm-app/backend.py
```

Treat every other path as read-only. Do not modify root configuration, dependencies, CI, contracts,
App frontend files, agent prompts, skills, templates, or demo documentation.

Build the smallest complete truth engine for the single Acme enterprise-commitment scenario:

> Offer Acme production SSO in six weeks, 99.99% uptime, EU-only data residency, and a September 1
> go-live with no implementation fee.

Required domain evidence:

- Product readiness and SSO roadmap;
- standard and dedicated-tier reliability policy;
- security and data-residency architecture;
- approved commercial and legal term policy;
- delivery capacity;
- implementation cost and margin rules;
- source proposal and a concurrent-regression fixture.

Required behavior:

1. Load and validate the decision request.
2. Load workspace artifacts with stable artifact IDs.
3. Normalize schema-valid agent findings without trusting hidden model reasoning.
4. Require evidence for every pass, conditional, block, and action.
5. Preserve `unknown`; never silently convert it to pass.
6. Evaluate bounded deterministic rules for dates, allowed SLA tiers, residency availability,
   approval requirements, delivery capacity, and margin floor.
7. Generate exactly three internally consistent feasible packages from validated findings.
8. Compile the selected package into owned, dated obligations.
9. Enforce human approval before any simulated action.
10. Apply approved actions only to an isolated run workspace.
11. Verify required owners, deadlines, approved terms, forbidden terms, evidence references, and the
    concurrent regression without trusting the planner's success claim.
12. Return only a schema-valid `RunBundle` from the public API.

Do not build:

- a generic workflow framework;
- a universal ontology;
- real external integrations;
- an LLM adapter unless the frozen contract explicitly requires it;
- UI code;
- fabricated agent outputs presented as live results;
- arbitrary confidence, convergence, ROI, or accuracy scores.

Reliability requirements:

- The canonical workspace is immutable.
- Every run is isolated and resettable.
- IDs and results are deterministic for identical input.
- Historical or policy artifacts cannot be mutated.
- Invalid or missing agent results become explicit errors or unknowns.
- All public output validates against `contracts/v1/run-bundle.schema.json`.
- The analyzed and verified outputs remain compatible with the golden examples.

Testing must cover:

- every planted supported, conditional, blocked, and unknown term;
- missing evidence;
- malformed findings;
- contradictory findings;
- unapproved execution;
- incompatible package terms;
- missing obligation owner or deadline;
- forbidden term propagation;
- the concurrent regression;
- clean reset and repeat execution;
- schema conformance.

At the end:

1. Run all owned unit and integration tests available to this stream.
2. Run formatting, linting, and type checks configured by the repository.
3. Inspect the diff and remove accidental changes outside owned paths.
4. Report files changed, design decisions, commands run, results, contract assumptions, and risks.
5. Do not merge branches, modify Git remotes, or push directly to `main`.
