# Two-laptop implementation plan

## Rule zero: two clones, not one shared folder

Each laptop clones the same GitHub repository independently. Never use Drive, Dropbox, a network
folder, or two processes editing one physical Git tree.

```text
main                         tested public baseline
integration                  only branch that combines streams
stream/truth-engine          Laptop A
stream/openswarm-experience  Laptop B
```

Both streams branch from the same immutable `contract-v1` tag. Stream branches merge only into
`integration`. Only a release-tested `integration` commit reaches `main`.

## Serial Gate 0 before the split

The integration owner must complete these before either stream starts:

1. run the installed OpenSwarm 1.5.8 spike in `docs/OPENSWARM_INTEGRATION.md`;
2. create the native App workspace in App Builder and commit the generated scaffold;
3. freeze `contracts/v1/**` and `benchmark/acme-v1/**`;
4. validate golden analyzed and verified RunBundles;
5. prove one specialist JSON -> Coordinator -> AppAgent -> App handoff;
6. confirm package approval is human-only;
7. tag the passing commit `contract-v1`;
8. push `main`, `integration`, and the tag.

No parallel implementation begins before this gate. A wrong runtime or contract doubles work on both
laptops.

## Ownership matrix

| Path | Laptop A | Laptop B | Integration owner |
|---|---:|---:|---:|
| `converge_core/**` | write | read | review |
| `tests/core/**` | write | read | review |
| `scripts/run_acme.py` | write | read | review |
| `openswarm-app/frontend/src/features/deal-assurance/**` | read | write | review |
| `openswarm-app/frontend/src/pages/index.tsx` | read | write | review |
| `agents/**`, `skills/**`, `templates/**` | read | write | review |
| `tests/app/**`, `docs/demo/**` | read | write | review |
| `contracts/**`, `benchmark/**` | read | read | write |
| root config, CI, lockfiles | read | read | write |
| OpenSwarm generated scaffold | read | read | write only if required |
| `openswarm-app/backend/apps/deal_assurance/**` | read | read | write |
| `tests/integration/**` | read | read | write |

## Shared public boundary

The only runtime payload shared by both streams is `RunBundle` v1. Laptop B renders the golden
examples without field remapping. Laptop A produces the same shape without UI imports.

Laptop A public API:

```python
def analyze(
    request: Mapping[str, object],
    agent_findings: Sequence[Mapping[str, object]],
    run_directory: Path,
) -> dict[str, object]: ...

def recompute_frontier(
    bundle: Mapping[str, object],
    priority_locks: Sequence[Mapping[str, object]],
) -> dict[str, object]: ...

def approve_and_compile(
    bundle: Mapping[str, object],
    approvals: Sequence[Mapping[str, object]],
    run_directory: Path,
) -> dict[str, object]: ...

def verify(
    bundle: Mapping[str, object],
    final_artifact_path: Path,
) -> dict[str, object]: ...
```

The integration adapter is the only App backend code that imports these functions.

## Laptop A: Truth Engine

### Mission

Own correctness, evidence integrity, joint feasibility, digest approval, obligation compilation, and
deterministic verification. No UI, model calls, OpenSwarm orchestration, or platform code.

### Files

```text
converge_core/
├── __init__.py
├── errors.py
├── contracts.py
├── ids.py
├── artifacts.py
├── findings.py
├── rules.py
├── candidates.py
├── frontier.py
├── conflicts.py
├── digests.py
├── approvals.py
├── manifests.py
├── verification.py
├── metrics.py
└── service.py
tests/core/
├── test_artifacts.py
├── test_findings.py
├── test_rules.py
├── test_candidates.py
├── test_frontier.py
├── test_conflicts.py
├── test_approval_digest.py
├── test_manifests.py
├── test_verification.py
└── test_service.py
scripts/run_acme.py
```

### Work packages

#### A1 — contracts and artifacts

- load canonical artifacts by ID;
- verify SHA-256 and exact excerpt occurrence;
- enforce agent evidence allowlists;
- copy fixtures to an isolated run directory.

Done when altered evidence and out-of-scope evidence fail.

#### A2 — finding normalization

- validate every specialist result;
- distinguish pass, conditional, block, unknown, outside-scope, and missing output;
- require evidence for all non-unknown findings;
- retain required owner and validity date.

Done when malformed output cannot reach rules.

#### A3 — bounded rules and economics

- implement the rule IDs in `docs/ACME_BENCHMARK.md`;
- calculate $40,000 and $60,000 fees from cost/margin inputs;
- never let LLM text determine numeric outcomes.

Done when all rule mutation tests pass.

#### A4 — conflict and frontier

- enumerate bounded policy-mode candidate values;
- reject incompatible combinations;
- find a minimal unsatisfied core for locked impossible terms;
- remove dominated packages using explicit date/cost/service dimensions;
- deterministic ordering and stable IDs/digests.

Done when target-date and pilot-budget mutations change output.

#### A5 — approval and manifest

- canonical package digest;
- required-role completeness;
- invalidate approvals after package change;
- compile exact approved commitment manifest and obligation metadata.

Done when missing role and digest mismatch block all compilation.

#### A6 — verifier

- check final proposal text against accepted/rejected/superseded terms;
- verify obligation owner/deadline/check/trace;
- detect the concurrent regression;
- operate only on resulting artifacts.

Done when the planted regression always blocks and a corrected artifact passes.

## Laptop B: OpenSwarm experience

### Mission

Own the real visible swarm, native App bridge, human interaction, UI, runtime smoke tests, demo reset,
and release presentation. Do not calculate authoritative feasibility or edit contracts.

### Files

```text
openswarm-app/frontend/src/features/deal-assurance/
├── api.ts
├── bridge.ts
├── types.ts
├── store.ts
├── selectors.ts
├── components/
│   ├── ProposalPanel.tsx
│   ├── AgentStatusStrip.tsx
│   ├── TermMatrix.tsx
│   ├── EvidenceDrawer.tsx
│   ├── ConflictCore.tsx
│   ├── PriorityLocks.tsx
│   ├── PackageFrontier.tsx
│   ├── ApprovalPanel.tsx
│   ├── ManifestPanel.tsx
│   └── VerificationPanel.tsx
└── __tests__/
openswarm-app/frontend/src/pages/index.tsx
agents/
├── coordinator.md
├── product.md
├── reliability-security.md
├── commercial-legal.md
└── delivery-finance.md
skills/deal-assurance/
├── SKILL.md
└── references/
templates/
├── acme-coordinator-task.md
└── acme-specialist-task.md
tests/app/
docs/demo/
```

### Work packages

#### B1 — fixture-first UI

- render both golden RunBundles;
- exact proposal and terms remain visible;
- all statuses have text/icon labels, not color alone;
- evidence drawer handles long excerpts;
- responsive single-screen pitch layout.

Done when no backend or network is needed to demo golden states.

#### B2 — decision interaction

- human priority locks;
- package frontier comparison;
- no-feasible state;
- selected package digest and approval roles;
- approval control is absent from agent bridge.

Done when UI sends contract-valid lock/approval payloads.

#### B3 — App bridge

- register synchronous safe controls;
- compact `getState()`;
- ingest validated bundles;
- loading, missing-output, malformed-output, retry, reset, and backend-error states.

Done when AppAgent can ingest and inspect but cannot approve.

#### B4 — genuine OpenSwarm roles

- Coordinator launches four read-only specialists;
- each prompt includes evidence allowlist and AgentFinding contract;
- Coordinator rejects malformed/missing output and never invents findings;
- use native AppAgent handoff proved at Gate 0.

Done when four child cards and four distinct JSON outputs are visible.

#### B5 — demo reliability

- one-click Acme load;
- offline critical rendering;
- reset under five seconds;
- backup golden-fixture path clearly labeled;
- exact three-minute operator script.

Done when another teammate can run it without developer help.

## Integration owner

Owns the highest-conflict seam:

```text
contracts/v1/**
benchmark/acme-v1/**
openswarm-app/backend/apps/deal_assurance/**
tests/integration/**
root configuration and lockfiles
release-assets/**
```

The adapter exposes relative API routes such as:

```text
POST /api/deal-assurance/analyze
POST /api/deal-assurance/frontier
POST /api/deal-assurance/approve
POST /api/deal-assurance/verify
POST /api/deal-assurance/reset
GET  /api/deal-assurance/runs/{run_id}
```

No stream edits this adapter independently.

## Merge gates

### Gate 1 — golden compatibility

- Laptop A produces `acme-analyzed.json` shape.
- Laptop B renders the frozen example without an adapter.
- Both run contract validation.

### Gate 2 — frontier interaction

- date and budget mutations change Laptop A output;
- Laptop B renders zero/one/multiple package states;
- priority-lock payload round-trips without field translation.

### Gate 3 — approval-bound manifest

- UI sends package ID, digest, role, actor, and decision;
- backend rejects missing role/digest mismatch;
- canonical fixture stays byte-identical.

### Gate 4 — native swarm

- four actual specialists run;
- Coordinator receives strict JSON without hand copy;
- AppAgent ingests the bundle;
- missing agent output is visible.

### Gate 5 — final artifact proof

- planted regression blocks;
- corrected proposal passes;
- full flow passes three times after reset;
- clean `.swarm` import succeeds.

## Daily sync rhythm

1. Each stream rebases only at an agreed checkpoint, never mid-edit.
2. Each laptop pushes its branch at least every completed work package.
3. Integration owner runs contract validation before merging either branch.
4. Merge Laptop A first at each gate, then Laptop B, then write the integration adapter change.
5. Both laptops pull the new `integration` commit only after the gate passes.

Never resolve a contract conflict by choosing one side. Stop and make a deliberate integration-owner
contract decision.
