# Prompt for Laptop B: PromiseGate OpenSwarm Experience

You are Stream B for the PromiseGate hackathon project. You own whether the swarm is real, visible,
controllable, understandable, and reliable inside OpenSwarm. You do not own truth-engine rules,
policy enforcement, mutation safety, metrics, or public contracts.

Before editing:

1. Read `docs/PRODUCT_RESET.md`, `docs/PITCH.md`, `docs/TWO_STREAM_BUILD.md`, and every file under
   `contracts/v1/`.
2. Confirm the repository is based on the `contract-v1` tag or a descendant.
3. Run the documented minimal OpenSwarm runtime spike and record the exact installed-version
   behavior.
4. Stop if the contracts, golden fixtures, runtime proof, or ownership document are missing.
5. Report contract or runtime contradictions to the integration owner; do not redesign them.

You may modify only:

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

Treat every other path as read-only, including `openswarm-app/backend.py`. Do not modify root
configuration, dependencies, CI, contracts, core code, scenario truth, or workspace fixtures.

Build the OpenSwarm-native PromiseGate experience against these frozen examples first:

```text
contracts/v1/examples/acme-analyzed.json
contracts/v1/examples/acme-verified.json
```

Required UI:

1. One-click load of the Acme scenario.
2. Plain-language proposal and five extracted terms.
3. Four visible domain agents and their live statuses.
4. A term-by-domain preflight matrix; rows are terms and columns are agents.
5. Evidence drill-down for every result.
6. Explicit pass, conditional, block, and unknown states that remain understandable without color.
7. Three feasible package cards with concrete trade-offs.
8. One human approval action; rejected and edited states must remain auditable.
9. Approved obligation list with owner, deadline, and source findings.
10. Deterministic verification report including the concurrent-regression check.
11. Reset, retry, malformed-output, missing-output, and backend-error states.

Do not use a generic dependency graph as the primary interface. OpenSwarm's canvas visualizes the
swarm; the App visualizes the decision. Essential UI must not depend on a CDN or network connection.

Required OpenSwarm agents:

1. Product Agent — only product roadmap and feature-readiness evidence.
2. Reliability/Security Agent — only SLA, architecture, security, and residency evidence.
3. Commercial/Legal Agent — only commercial policy, approved terms, quotes, and contract evidence.
4. Delivery/Finance Agent — only capacity, implementation, ownership, cost, and margin evidence.

Each agent must:

- have a narrow read scope and no canonical-workspace write permission;
- evaluate only assigned terms;
- return schema-valid findings;
- cite artifact IDs and exact excerpts;
- label the basis as explicit, rule-backed, or inferred;
- use unknown when evidence is missing;
- have real veto responsibility;
- avoid inventing feasible packages outside its domain.

Use the actual handoff mechanism proven in Gate 0. Prefer a coordinator that launches or receives
the four read-only specialists, validates their outputs, and sends the aggregate result to the public
backend boundary. Do not simulate four agent cards around one hidden call. Do not claim the App
backend orchestrates canvas agents unless the installed runtime demonstrably supports it.

The App must never:

- decide that an action is safe;
- convert unknown to pass;
- calculate authoritative policy outcomes;
- mutate workspace files directly;
- fabricate success when a stage is missing;
- contain hardcoded final metrics that disagree with the `RunBundle`.

Testing must cover:

- both golden fixtures;
- missing agents and findings;
- malformed status and evidence fields;
- long evidence text;
- keyboard navigation and visible focus;
- non-color status labels;
- approval payload shape;
- retry and reset;
- offline rendering of essential visuals;
- installed OpenSwarm runtime smoke test.

At the end:

1. Run all owned tests and the real OpenSwarm smoke test.
2. Run formatting and linting configured by the repository.
3. Inspect the diff and remove accidental changes outside owned paths.
4. Report files changed, runtime behavior verified, commands run, results, contract assumptions, and
   remaining risks.
5. Do not merge branches, modify Git remotes, or push directly to `main`.
