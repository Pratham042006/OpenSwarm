# OpenSwarm 1.5.8 integration plan

## Verified local runtime

The installed desktop application at planning time is **OpenSwarm 1.5.8**. Its bundled App Builder
uses a React 18 + TypeScript + Vite workspace with an optional FastAPI backend. This differs from the
legacy flat App described by older public documentation.

Do not hand-author a legacy `index.html`, `schema.json`, `meta.json`, and `backend.py` App. Create the
App inside the installed OpenSwarm App Builder, commit the generated workspace, and extend it.

## Current App shape

Expected generated structure after backend initialization:

```text
openswarm-app/
├── .env.example                 # Platform scaffold; never commit secrets
├── run.sh                       # Platform-owned; do not redesign
├── restart.sh                   # Platform-owned
├── backend_init.sh              # Platform-owned bootstrap
├── meta.json
├── frontend/
│   ├── package.json             # Platform dependency baseline
│   ├── vite.config.ts           # Platform-owned unless spike proves change needed
│   ├── tsconfig.json
│   ├── index.html
│   └── src/
│       ├── agentBridge.ts       # Platform-owned native bridge
│       ├── index.tsx
│       ├── app/
│       ├── pages/index.tsx
│       └── features/deal-assurance/
└── backend/
    ├── pyproject.toml
    ├── main.py                  # Platform SubApp registration
    ├── config/Apps.py
    └── apps/deal_assurance/
        └── deal_assurance.py    # Integration-owner adapter
```

Laptop B edits the product UI/bridge registration inside `frontend/src/features/deal-assurance/`
and the page composition. Laptop A does not edit the App. The integration owner alone creates the
FastAPI adapter that calls `converge_core`.

## Native agent-to-App flow

OpenSwarm does not expose a documented general event bus that automatically streams agent output
into an App. The MVP uses verified native building blocks:

1. the Coordinator agent launches four read-only subagents in one turn;
2. each subagent returns strict AgentFinding JSON to the Coordinator;
3. the Coordinator submits findings to the deterministic engine;
4. the user selects the deal-assurance App card;
5. the Coordinator calls OpenSwarm's AppAgent for that selected App;
6. AppAgent invokes `ingestRunBundle` through the native `OPENSWARM_APP` bridge;
7. the human uses the App UI to lock priorities and select/approve a package;
8. backend endpoints run deterministic compile/verify operations;
9. AppAgent may poll compact App state but cannot approve a package.

Do not fake four canvas agents inside the backend.

## App bridge registration

Register only agent-safe controls:

```ts
window.OPENSWARM_APP?.register({
  rules: "Render and inspect a deal-assurance RunBundle. Human approval is UI-only.",
  controls: [
    { name: "resetDemo", description: "Reset the local demo state." },
    { name: "ingestRoleFinding", args: { finding: {} } },
    { name: "ingestRunBundle", args: { bundle: {} } },
    { name: "ingestVerification", args: { verification: {} } },
  ],
  getState: () => compactState,
  invoke: handleSynchronousBridgeControl,
});
```

Never expose `approvePackage`, `execute`, `sendProposal`, or external writes through the agent
bridge. Commercial package approval is human-only.

Current bridge invocation serializes a result immediately; do not depend on an awaited JavaScript
Promise. Bridge controls should synchronously update local state and return acknowledgement. Any
backend work begins separately, reports `processing`, and is observed through `getState()`.

## Compact App state

```json
{
  "run_id": "run_acme_001",
  "phase": "awaiting_approval",
  "role_statuses": {
    "product": "completed",
    "reliability_security": "completed",
    "commercial_legal": "completed",
    "delivery_finance": "completed"
  },
  "eligible_package_ids": ["pkg_standard", "pkg_accelerated", "pkg_no_fee_pilot"],
  "selected_package_id": null,
  "approval_status": "pending",
  "verification_status": "not_run",
  "unresolved_critical_count": 3
}
```

Keep the agent-to-App bundle below 12 KB until Gate 0 measures the installed payload ceiling.

## Coordinator mode

Create one custom mode after Gate 0:

```text
Name: Deal Assurance Coordinator
Allowed actions: Read, Glob, Grep, Bash, Agent, AppAgent, AskUserQuestion
Default folder: repository root
```

Do not enable external mutating connectors. A mode's default folder is a starting location, not an
operating-system sandbox; never pitch it as one.

Specialists can be bounded by prompts, artifact allowlists, and the read-only task. Skills provide
instructions, not security boundaries.

## Two approval layers

Keep these distinct:

1. **Product approval:** the human commercially authorizes one exact package digest in the App.
2. **OpenSwarm tool approval:** OpenSwarm asks whether an agent may perform a mutating tool action.

The MVP simulates downstream writes, so product approval is real while external execution remains
clearly labeled. If one connector is added later, every mutation uses OpenSwarm `ask` approval.

## Runtime spike: Gate 0

Complete before splitting laptops:

- [ ] Record installed OpenSwarm version/build.
- [ ] Create the App through App Builder and commit its generated workspace.
- [ ] Initialize the optional FastAPI backend.
- [ ] Prove a relative `/api/health` request.
- [ ] Prove `restart.sh` and inspect the runtime log.
- [ ] Register a synchronous `ping` bridge control.
- [ ] Select the App and make AppAgent call `ping`.
- [ ] Confirm `getState()` reflects the change.
- [ ] Test 4, 8, 12, and 20 KB bundle ingestion and record the safe ceiling.
- [ ] Launch four read-only specialist subagents concurrently.
- [ ] Confirm all strict JSON outputs reach the Coordinator without hand-copying.
- [ ] Confirm human package approval is absent from agent controls.
- [ ] Export/import the App `.swarm` bundle in a clean instance.
- [ ] Export/import the dashboard `.swarm` bundle.
- [ ] Disconnect the network and run the critical path.

Pass condition:

> A clean OpenSwarm installation can import the dashboard, run four real specialists, load their
> validated bundle into the App, accept a human package decision, and display verification without
> external hosting or undocumented event subscriptions.

## Publishing and release

OpenSwarm remains the deployment surface. At release:

1. push source and tests to GitHub;
2. export the App as `release-assets/deal-assurance-app.swarm`;
3. export the configured dashboard as `release-assets/deal-assurance-demo.swarm`;
4. import both into a clean OpenSwarm instance;
5. run the reliability gate three times;
6. publish through the installed OpenSwarm release only if its publish flow is proven;
7. never deploy a separate Vercel, Render, or custom hosted copy.

Do not claim every OpenSwarm release has public App hosting. The exact installed release decides
which publish options are available.

## Claims to avoid

- Every top-level agent automatically has a separate worktree.
- Default folders are filesystem sandboxes.
- Skills enforce permissions.
- Tool approval equals commercial approval.
- Apps automatically receive live agent events.
- GitHub alone deploys an OpenSwarm App.
- The legacy App backend contract is stable.
