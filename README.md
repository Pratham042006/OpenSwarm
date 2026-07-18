# Converge (internal codename)

**Acceptance testing for non-standard enterprise offers.**

Converge is the repository codename for an OpenSwarm-native prototype that tests whether the exact
terms in a proposed B2B deal are **jointly feasible** before the offer reaches a customer.

The public product name is intentionally not frozen. Earlier names collided with active 2026
products. The pitch should describe the product by its category until name, trademark, domain, and
repository checks are complete.

## The problem

CPQ can validate configured products and pricing. Security tools can validate approved answers.
CLM can review clauses and track signed obligations. Services systems can estimate staffing and
delivery. A non-standard enterprise offer combines terms from all of those domains, but an
individually plausible set of terms can be impossible when taken together.

Example: SSO exists, a 99.99% SLA exists, EU deployment exists, a six-week launch is possible, and
fees can sometimes be waived. That does not mean all five commitments are deliverable together for
this customer, on this date, at this price.

## The solution

The prototype acts as a pre-signature deal acceptance test:

```text
Exact customer wording
-> atomic commitments
-> independently scoped domain findings
-> cross-domain collision test
-> minimally changed feasible packages
-> human approval bound to the exact package digest
-> approved commitment manifest
-> blind final-artifact verification
```

Four OpenSwarm specialists inspect different authoritative evidence:

- Product: feature readiness and roadmap dates.
- Reliability/Security: SLA, architecture, residency, and operational constraints.
- Commercial/Legal: approved language, exceptions, and approval policy.
- Delivery/Finance: capacity, implementation cost, and margin constraints.

The deterministic engine—not an LLM vote—tests the combined constraint set, identifies the smallest
conflicting set, generates a feasible frontier, compiles the selected package into owned
obligations, and blocks rejected terms if they reappear in the final proposal.

## Novelty boundary

The prototype does **not** rebuild RFP software, CPQ, CLM, enterprise search, capacity planning,
workflow orchestration, approval infrastructure, or post-signature obligation management. It uses
OpenSwarm for agent orchestration, isolation, human authority, the App runtime, and deployment.

The novelty-bearing mechanism is compositional feasibility: testing the whole unstructured offer as
one constrained unit and proving that only the approved package survived in the outbound artifact.

## Hero benchmark

The single Acme benchmark asks for production SSO, 99.99% uptime, EU-only processing, a September 1
production launch, and no implementation fee. The supplied evidence makes each term plausible in
some context but the exact bundle impossible. The engine must calculate feasible alternatives, react
when the user locks priorities, and catch a planted post-approval regression.

See [docs/ACME_BENCHMARK.md](docs/ACME_BENCHMARK.md) for the frozen scenario.

## Repository map

| Path | Purpose | Owner after `contract-v1` |
|---|---|---|
| `contracts/v1/` | Frozen cross-stream JSON contracts and golden outputs | Integration owner |
| `benchmark/acme-v1/` | Immutable evidence and hidden ground truth | Integration owner |
| `converge_core/` | Deterministic truth engine | Laptop A |
| `tests/core/` | Truth-engine tests | Laptop A |
| `openswarm-app/` | Current OpenSwarm 1.5.8 App workspace and product UI | Laptop B + integration owner |
| `agents/`, `skills/`, `templates/` | OpenSwarm specialist and coordinator configuration | Laptop B |
| `tests/app/`, `docs/demo/` | UI/runtime tests and demo operation | Laptop B |
| `tests/integration/` | Native end-to-end gates | Integration owner |

The complete planned file set is in [docs/FILE_MANIFEST.md](docs/FILE_MANIFEST.md).

## Two-laptop build

Use two independent clones of this GitHub repository. Laptop A works only on the Truth Engine;
Laptop B works only on the OpenSwarm experience. Both branch from the same `contract-v1` tag and
merge into `integration`, never directly into `main`.

Start with [docs/TWO_STREAM_BUILD.md](docs/TWO_STREAM_BUILD.md) and
[docs/INTEGRATION_RUNBOOK.md](docs/INTEGRATION_RUNBOOK.md).

## Current status

This revision contains a **runnable local MVP**: the deterministic truth engine, scoped specialist
definitions, OpenSwarm App UI, backend adapter, digest-bound approval flow, commitment-manifest
compiler, and blind final-artifact verifier. The App starts with a visibly labeled golden fixture;
“Run analysis” switches it to a live backend result.

Native clean-instance `.swarm` import/export and live AppAgent handoff remain release gates. Until
those are proven, treat the current build as a local MVP rather than a published OpenSwarm release.

## Deploy from Git with OpenSwarm

Use the complete `integration` branch checkout. The `openswarm-app/` backend resolves the truth
engine, contracts, and benchmark fixtures from the repository root, so importing only that folder
will produce an incomplete deployment.

```bash
git clone --branch integration --single-branch \
  https://github.com/Pratham042006/OpenSwarm.git
cd OpenSwarm
```

In OpenSwarm App Builder, open `openswarm-app/` from inside that checkout as an existing App
workspace. Keep the rest of the repository beside it. OpenSwarm supplies its bundled Node and
Python runtimes, while the checked-in `run.sh` scripts install the declared dependencies and start
both services.

## Run the MVP

From the repository root, start the complete workspace with one command (replace the ports if
either is already occupied):

```bash
BACKEND_PORT=54291 FRONTEND_PORT=54281 bash openswarm-app/run.sh
```

Then open `http://127.0.0.1:54281/`. The first backend start creates its virtual environment and
installs the declared dependencies; the frontend runner installs its declared packages when a
bundled OpenSwarm dependency cache is not already available.

## Local validation

```bash
python -m pip install -e '.[dev]'
python scripts/validate_contracts.py
python -m pytest
python -m ruff check .
```

## Key documents

- [Product specification](docs/PRODUCT_SPEC.md)
- [Novelty and competitor audit](docs/NOVELTY_AUDIT.md)
- [OpenSwarm integration](docs/OPENSWARM_INTEGRATION.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Pitch](docs/PITCH.md)
- [Top-five delivery gates](docs/TOP_FIVE_CHECKLIST.md)

## License

MIT. See [LICENSE](LICENSE).
