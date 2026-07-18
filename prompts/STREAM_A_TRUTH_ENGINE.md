# Laptop A prompt: Truth Engine

You are Laptop A for the Converge internal-codename hackathon repository. Your mission is to build
the deterministic correctness engine for pre-signature compositional deal assurance. You do not own
the OpenSwarm App, prompts, runtime, or presentation.

## Start gate

Before editing:

1. Read `AGENTS.md`, `docs/PRODUCT_SPEC.md`, `docs/ARCHITECTURE.md`,
   `docs/ACME_BENCHMARK.md`, `docs/TWO_STREAM_BUILD.md`, and every file in `contracts/v1/`.
2. Confirm `git describe --tags --exact-match` or ancestry shows `contract-v1` as a base.
3. Run `python scripts/validate_contracts.py` and the existing tests.
4. Inspect all owned files and current diffs.
5. Stop and report to the integration owner if contracts, benchmark, or Gate 0 runtime record are
   missing or invalid. Do not repair shared files yourself.

## File permissions

You may modify only:

```text
converge_core/**
tests/core/**
scripts/run_acme.py
```

Everything else is read-only. In particular, never edit `contracts/**`, `benchmark/**`, root
configuration, dependencies, CI, OpenSwarm files, agent prompts, App frontend/backend, or
integration tests.

## Required public API

Implement these typed functions in `converge_core/service.py`:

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

Every return value validates against `contracts/v1/run-bundle.schema.json`. Do not expose internal
classes at the UI boundary.

## Work package A1: artifacts and evidence

Build:

```text
converge_core/errors.py
converge_core/contracts.py
converge_core/ids.py
converge_core/artifacts.py
tests/core/test_artifacts.py
tests/core/test_findings.py
```

Requirements:

- immutable canonical benchmark;
- isolated `runs/<run_id>/` copy with safe resolved paths;
- SHA-256 artifact verification;
- whitespace-normalized exact excerpt verification;
- agent evidence allowlists from artifact registry;
- duplicate/dangling ID rejection;
- unknown never becomes pass;
- evidence mandatory for pass/conditional/block;
- malformed or missing agent output remains explicit.

Commit only when altered evidence, out-of-scope evidence, and missing evidence tests pass.

## Work package A2: deterministic rules

Build:

```text
converge_core/findings.py
converge_core/rules.py
tests/core/test_rules.py
```

Implement only the rule IDs in `docs/ACME_BENCHMARK.md`. Do not design a rule language or generic
policy engine.

Finance calculations are code, never model output:

```text
required fee = ceil(delivery cost / (1 - minimum margin))
```

Required assertions:

- Sep 1 production SSO fails before GA;
- beta can pass only with beta/pilot labeling;
- 99.99 needs dedicated tier and cannot start before Oct 1;
- EU-only cannot start while the US telemetry path exists;
- Sep 1 production fails capacity;
- fees calculate to $40,000 and $60,000;
- no-fee pilot fails when remaining budget is below $8,000.

## Work package A3: compositional novelty

Build:

```text
converge_core/candidates.py
converge_core/frontier.py
converge_core/conflicts.py
tests/core/test_candidates.py
tests/core/test_frontier.py
tests/core/test_conflicts.py
```

This is the novelty-bearing engine:

1. populate the three frozen policy modes from validated findings and rule results;
2. enumerate the bounded option space with standard-library code;
3. reject combinations that violate a hard rule or human lock;
4. compute explicit objective vectors: production delay days, customer fee, SLA basis points;
5. remove dominated candidates deterministically;
6. find a minimal unsatisfied core by deletion when hard locks are infeasible;
7. return no package instead of weakening hard locks.

Do not return three hardcoded complete RunBundles. At minimum:

- target date Oct 1 changes the original conflict/output;
- pilot budget $7,000 removes `pkg_no_fee_pilot`;
- locking Sep 1 production + 99.99 + EU-only returns no feasible package;
- relaxing Sep 1 to pilot restores supported alternatives.

Do not add a general SAT/SMT solver, optimizer, DSL, arbitrary score, or confidence percentage.

## Work package A4: digest approval and manifest

Build:

```text
converge_core/digests.py
converge_core/approvals.py
converge_core/manifests.py
tests/core/test_approval_digest.py
tests/core/test_manifests.py
```

Canonical JSON uses sorted keys, compact separators, UTF-8, and no NaN. Package digest covers the
exact fields documented in `docs/ARCHITECTURE.md`.

Requirements:

- every required role approves;
- approval package ID and digest match selected package;
- any changed term/economics/approval role/obligation preview invalidates approval;
- rejected approvals remain auditable;
- every obligation has owner, deadline, acceptance check, target system, source terms, and source
  findings;
- no manifest compiles before valid approvals.

## Work package A5: blind verification and service

Build:

```text
converge_core/verification.py
converge_core/metrics.py
converge_core/service.py
tests/core/test_verification.py
tests/core/test_service.py
scripts/run_acme.py
```

The verifier reads the approved manifest and resulting artifact, not compiler reasoning or success
flags. It must detect both forbidden fragments in the regression fixture and block ready-to-send.
Corrected wording must pass. Metrics are derived counts only.

## Reliability and safety

- No LLM SDK or network call.
- No write to `benchmark/**` or `contracts/**`.
- Execution is idempotent and resettable.
- A failed compile leaves no partial authorized output.
- Stable IDs and deterministic package ordering.
- No `pass`, unresolved `TODO`, unconditional success, or swallowed exception.
- Type all public and internal functions.

## Definition of done

- all owned tests pass;
- full Acme CLI run matches the golden analyzed semantics;
- required sensitivity tests pass;
- approval digest mutation tests pass;
- regression is always detected;
- public outputs validate with the frozen script;
- diff contains only owned paths.

At the end, report files changed, design decisions, commands/results, contract assumptions, and
remaining risks. Push only `stream/truth-engine`; never merge or push `main`.
