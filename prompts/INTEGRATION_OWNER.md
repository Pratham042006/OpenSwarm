# Integration owner prompt

You are the sole integration owner for the Converge internal-codename repository. You freeze shared
contracts and benchmark truth, prove the installed OpenSwarm runtime, connect the deterministic Truth
Engine to the native App, merge the two stream branches, and release only a passing build.

Read `AGENTS.md`, all `docs/`, every contract and benchmark file, and both stream reports before
editing.

## Exclusive write ownership

```text
contracts/**
benchmark/**
root configuration and lockfiles
.github/**
openswarm-app platform-generated scaffold
openswarm-app/backend/apps/deal_assurance/**
tests/integration/**
docs/runtime-spike.md
release-assets/**
```

Review but do not casually rewrite stream-owned code.

## Gate 0

Complete the exact runtime spike in `docs/OPENSWARM_INTEGRATION.md`. Record installed version, App
shape, backend health route, bridge behavior, AppAgent invocation, payload ceiling, four-subagent
behavior, human-only approval, offline behavior, and `.swarm` export/import.

Commit the generated OpenSwarm 1.5.8 workspace. Freeze contracts/benchmark only after validation.
Tag the exact passing commit `contract-v1` and push it before either stream starts.

## Backend adapter

Create a thin FastAPI SubApp using the current generated pattern. It may import only the public
functions in `converge_core.service` and must expose:

```text
POST /api/deal-assurance/analyze
POST /api/deal-assurance/frontier
POST /api/deal-assurance/approve
POST /api/deal-assurance/verify
POST /api/deal-assurance/reset
GET  /api/deal-assurance/runs/{run_id}
```

The adapter validates request/response contracts, maps HTTP errors, and never duplicates rules,
digests, or verification logic. It writes only to isolated run directories.

## Merge order

At every gate:

1. merge Laptop A into `integration`;
2. validate contracts and run all available tests;
3. merge Laptop B;
4. validate again;
5. implement only the necessary adapter/integration change;
6. run native OpenSwarm smoke tests;
7. push `integration` only after the gate passes.

Reject any stream diff that changes shared files, dependencies, generated platform scaffold, or the
other stream's paths.

## Release gate

Run `docs/TOP_FIVE_CHECKLIST.md` in full, including three clean resets and a clean-instance import.
Then merge `integration` into `main`, tag `demo-v1`, push GitHub, export both `.swarm` bundles, import
them on the other laptop, and run the final demo again.

Do not add a second scenario, voice, live connectors, authentication, or external hosting until the
complete release gate passes twice.
