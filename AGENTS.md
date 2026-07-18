# Repository instructions for AI coding agents

Read `docs/PRODUCT_SPEC.md`, `docs/ARCHITECTURE.md`, `docs/TWO_STREAM_BUILD.md`, and every schema
under `contracts/v1/` before editing implementation code.

## Non-negotiable product boundary

Build only the compositional deal-assurance mechanism. Do not add generic RFP generation, CPQ,
CLM, enterprise search, RAG infrastructure, a graph database, a workflow engine, authentication,
real external-system writes, or a custom agent framework.

OpenSwarm owns orchestration, isolation, human authority, App hosting, and publishing. This
repository owns typed findings, joint-feasibility rules, feasible-package synthesis, approval
digest enforcement, commitment-manifest compilation, and deterministic final-artifact checks.

## Contract rules

- `contracts/v1/**` and `benchmark/acme-v1/**` are integration-owner controlled.
- Unknown never becomes pass.
- Pass, conditional, and block findings require exact evidence.
- Agent output never directly authorizes execution.
- Package approval is valid only for the exact SHA-256 package digest.
- The verifier reads the resulting artifact, not the planner's success statement.
- Do not put UI color, coordinates, hidden chain of thought, or arbitrary confidence scores in the
  public contract.

## Stream ownership

Laptop A may edit only the paths listed in `prompts/STREAM_A_TRUTH_ENGINE.md`.
Laptop B may edit only the paths listed in `prompts/STREAM_B_OPENSWARM_EXPERIENCE.md`.
The integration owner follows `prompts/INTEGRATION_OWNER.md`.

Never move files, change dependencies, reformat the whole repository, modify contracts, or edit
another stream's paths from a stream branch.

## Implementation quality

- Inspect before editing and preserve user work.
- Use complete typed implementations; no `pass`, fake success, or unresolved `TODO` markers.
- Add tests with behavior changes.
- Keep canonical benchmark data immutable; mutate only `runs/<run_id>/`.
- Report files changed, commands run, results, assumptions, and remaining risk.
