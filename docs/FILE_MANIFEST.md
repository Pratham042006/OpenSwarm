# Planned file manifest

This is the complete MVP target. Files marked **Gate 0 generated** must come from the installed
OpenSwarm App Builder, not from copied legacy examples.

## Frozen foundation

```text
README.md
AGENTS.md
LICENSE
.editorconfig
.gitignore
.python-version
pyproject.toml
.github/workflows/ci.yml
.github/CODEOWNERS
contracts/v1/decision-request.schema.json
contracts/v1/agent-finding.schema.json
contracts/v1/approval.schema.json
contracts/v1/run-bundle.schema.json
contracts/v1/examples/acme-analyzed.json
contracts/v1/examples/acme-verified.json
benchmark/acme-v1/request.json
benchmark/acme-v1/artifact-registry.json
benchmark/acme-v1/evidence/product-roadmap.md
benchmark/acme-v1/evidence/reliability-policy.md
benchmark/acme-v1/evidence/residency-architecture.md
benchmark/acme-v1/evidence/commercial-terms-policy.md
benchmark/acme-v1/evidence/delivery-capacity.json
benchmark/acme-v1/evidence/services-economics.json
benchmark/acme-v1/evidence/pilot-budget.json
benchmark/acme-v1/regression/proposal-template.json
benchmark/acme-v1/ground-truth.json
scripts/validate_contracts.py
tests/contracts/test_contract_examples.py
```

## Laptop A

```text
converge_core/__init__.py
converge_core/errors.py
converge_core/contracts.py
converge_core/ids.py
converge_core/artifacts.py
converge_core/findings.py
converge_core/rules.py
converge_core/candidates.py
converge_core/frontier.py
converge_core/conflicts.py
converge_core/digests.py
converge_core/approvals.py
converge_core/manifests.py
converge_core/verification.py
converge_core/metrics.py
converge_core/service.py
scripts/run_acme.py
tests/core/test_artifacts.py
tests/core/test_findings.py
tests/core/test_rules.py
tests/core/test_candidates.py
tests/core/test_frontier.py
tests/core/test_conflicts.py
tests/core/test_approval_digest.py
tests/core/test_manifests.py
tests/core/test_verification.py
tests/core/test_service.py
```

## Gate 0 generated OpenSwarm scaffold

```text
openswarm-app/.env.example
openswarm-app/run.sh
openswarm-app/restart.sh
openswarm-app/backend_init.sh
openswarm-app/meta.json
openswarm-app/frontend/package.json
openswarm-app/frontend/vite.config.ts
openswarm-app/frontend/tsconfig.json
openswarm-app/frontend/index.html
openswarm-app/frontend/src/agentBridge.ts
openswarm-app/frontend/src/index.tsx
openswarm-app/frontend/src/app/**
openswarm-app/frontend/src/shared/**
openswarm-app/backend/pyproject.toml
openswarm-app/backend/main.py
openswarm-app/backend/config/Apps.py
```

## Laptop B

```text
openswarm-app/frontend/src/pages/index.tsx
openswarm-app/frontend/src/features/deal-assurance/api.ts
openswarm-app/frontend/src/features/deal-assurance/bridge.ts
openswarm-app/frontend/src/features/deal-assurance/types.ts
openswarm-app/frontend/src/features/deal-assurance/store.ts
openswarm-app/frontend/src/features/deal-assurance/selectors.ts
openswarm-app/frontend/src/features/deal-assurance/components/ProposalPanel.tsx
openswarm-app/frontend/src/features/deal-assurance/components/AgentStatusStrip.tsx
openswarm-app/frontend/src/features/deal-assurance/components/TermMatrix.tsx
openswarm-app/frontend/src/features/deal-assurance/components/EvidenceDrawer.tsx
openswarm-app/frontend/src/features/deal-assurance/components/ConflictCore.tsx
openswarm-app/frontend/src/features/deal-assurance/components/PriorityLocks.tsx
openswarm-app/frontend/src/features/deal-assurance/components/PackageFrontier.tsx
openswarm-app/frontend/src/features/deal-assurance/components/ApprovalPanel.tsx
openswarm-app/frontend/src/features/deal-assurance/components/ManifestPanel.tsx
openswarm-app/frontend/src/features/deal-assurance/components/VerificationPanel.tsx
openswarm-app/frontend/src/features/deal-assurance/__tests__/**
agents/coordinator.md
agents/product.md
agents/reliability-security.md
agents/commercial-legal.md
agents/delivery-finance.md
skills/deal-assurance/SKILL.md
skills/deal-assurance/references/agent-finding-contract.md
skills/deal-assurance/references/evidence-rules.md
skills/deal-assurance/references/acme-scenario.md
templates/acme-coordinator-task.md
templates/acme-specialist-task.md
tests/app/**
docs/demo/install.md
docs/demo/demo-script.md
docs/demo/recovery.md
docs/demo/runtime-smoke.md
```

## Integration owner

```text
openswarm-app/backend/apps/deal_assurance/deal_assurance.py
tests/integration/test_backend_contract.py
tests/integration/test_native_flow.py
tests/integration/test_reset.py
tests/integration/test_regression.py
docs/runtime-spike.md
release-assets/deal-assurance-app.swarm
release-assets/deal-assurance-demo.swarm
```

No additional feature file should be added until its necessity is linked to a requirement in
`docs/PRODUCT_SPEC.md`.
