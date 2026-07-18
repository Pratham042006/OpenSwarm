# Architecture

## Design principle

AI is used where language and distributed evidence matter. Deterministic code is used where safety,
integrity, economics, and repeatability matter.

```mermaid
flowchart LR
    P["Exact proposal wording"] --> X["Commitment extractor"]
    X --> O["OpenSwarm coordinator"]
    O --> A1["Product agent"]
    O --> A2["Reliability and Security agent"]
    O --> A3["Commercial and Legal agent"]
    O --> A4["Delivery and Finance agent"]
    A1 --> V["Schema and evidence validator"]
    A2 --> V
    A3 --> V
    A4 --> V
    V --> C["Joint-feasibility compiler"]
    C --> F["Minimal conflict and feasible frontier"]
    F --> H["Human package decision"]
    H --> D["Digest-bound approval"]
    D --> M["Commitment manifest and obligations"]
    M --> R["Blind final-artifact verifier"]
    R --> U["OpenSwarm App proof view"]
```

## Component boundaries

### OpenSwarm coordinator

- launches four read-only specialist subagents in parallel;
- gives each an artifact allowlist and term assignments;
- validates basic JSON shape;
- passes specialist outputs into the Truth Engine;
- uses the native AppAgent path to load the resulting bundle into the selected App.

It does not decide policy, approve a package, or write customer systems.

### Specialist agents

- inspect only their permitted evidence;
- return typed findings with exact excerpts;
- expose hard constraints, conditional alternatives, missing evidence, and required owners;
- use `unknown` when proof is absent;
- never create the final package outside their domain.

### Truth Engine (`converge_core`)

- validates contract, ID, scope, digest, and evidence integrity;
- evaluates the frozen Acme rules;
- calculates economics;
- finds the bounded minimal unsatisfied core;
- enumerates policy-mode candidates and removes infeasible/dominated packages;
- enforces approval completeness and digest equality;
- compiles the approved commitment manifest and obligation previews;
- runs deterministic verification.

It has no LLM dependency and runs without OpenSwarm or a browser.

### Native OpenSwarm App

- renders the exact proposal and terms;
- shows live role status and evidence findings;
- shows the conflict core and feasible frontier;
- accepts human-only priority locks and package selection;
- displays approval requirements, obligations, and verification checks;
- exposes safe state-ingestion and inspection controls through `OPENSWARM_APP`.

The App does not determine safe policy outcomes or silently repair malformed output.

## Run lifecycle

```text
created
-> extracting
-> collecting_findings
-> compiling
-> awaiting_priorities (optional)
-> awaiting_approval
-> approved
-> compiling_manifest
-> verifying
-> verified | verification_failed | infeasible | failed
```

Every phase writes a schema-valid RunBundle snapshot under `runs/<run_id>/`. Canonical evidence in
`benchmark/` is never changed.

## Data contracts

`contracts/v1/run-bundle.schema.json` is the only cross-stream UI/backend contract. Stream B must
render it without importing Truth Engine internals. Stream A must produce it without importing UI
state.

The contract excludes:

- chain of thought;
- UI layout and color;
- arbitrary confidence percentages;
- unverified source claims;
- internal model prompts.

## Feasibility algorithm

The MVP is deliberately bounded:

1. validate specialist findings;
2. construct supported values and concessions per term from the frozen rule set;
3. enumerate combinations across the five Acme terms using `itertools.product`;
4. reject combinations violating any hard rule;
5. calculate fee and required approvals deterministically;
6. score only explicit objective dimensions: launch delay, customer fee, and service level;
7. remove dominated candidates;
8. sort remaining packages deterministically;
9. return no package when human locks make the set empty.

Do not implement a generic SAT solver, optimizer, rule language, or constraint-builder UI. The
innovation is the workflow and typed evidence boundary, not recreating solver infrastructure.

## Minimal unsatisfied core

Because the Acme rule space is small, find a minimal conflicting set by deletion:

1. start with all locked terms;
2. confirm the set is infeasible;
3. remove one lock at a time;
4. keep a removal when the remainder is still infeasible;
5. repeat until no term can be removed while preserving infeasibility.

This is deterministic and sufficient for the benchmark.

## Integrity model

### Evidence digest

Each evidence item stores SHA-256 of the complete artifact and an exact excerpt/locator. The engine
rejects an excerpt that does not occur in the artifact bytes used for the digest.

### Package digest

Canonical JSON uses sorted keys, UTF-8, compact separators, and no NaN. The digest covers:

```text
contract_version
package_id
term_resolutions
required_approval_roles
economics
obligation_previews
```

### Execution boundary

Approval must contain the same package ID and digest and every required approval role. Any package
edit invalidates all prior approvals.

### Verification boundary

The verifier receives the approved manifest and resulting artifact. It does not receive or trust the
compiler's hidden reasoning or success flags.

## Failure handling

| Failure | Required behavior |
|---|---|
| Specialist missing | Agent status `failed`; affected terms remain unknown |
| Malformed finding | Reject finding and show contract error |
| Out-of-scope evidence | Reject finding; do not downgrade to warning |
| Evidence mismatch | Fail integrity check |
| No feasible package | Show conflict core and required relaxations |
| Approval missing | Block manifest/action compilation |
| Digest mismatch | Invalidate approval and return to review |
| Final artifact regression | Block ready-to-send state |
| App refresh | Reload last saved RunBundle or reset explicitly |

## Deployment artifacts

- GitHub repository: canonical source, contracts, fixtures, and tests.
- OpenSwarm App `.swarm`: actual App deployment package.
- OpenSwarm dashboard `.swarm`: App card, coordinator card/mode, and layout.

GitHub is source distribution. OpenSwarm remains the only runtime/deployment surface.
