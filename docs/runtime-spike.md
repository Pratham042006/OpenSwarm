# OpenSwarm runtime spike record

Date: 2026-07-18  
Machine: primary integration laptop

## Read-only facts verified

- Installed application: `/Applications/OpenSwarm.app`
- Installed version: `1.5.8`
- Bundled App Builder default: React 18 + TypeScript + Vite workspace
- Optional backend: FastAPI SubApp initialized by the generated `backend_init.sh`
- Native agent bridge: generated `frontend/src/agentBridge.ts` exposes
  `window.OPENSWARM_APP.register({ rules, controls, getState, invoke })`
- A root `run.sh` selects the current workspace runtime.
- Older flat App documentation is not the target implementation contract.

## Mutation tests not yet performed

These require creating the actual App in OpenSwarm and are the hard stop before `contract-v1`:

- [ ] Generated App workspace committed from this exact installed release.
- [ ] Optional backend initialized and relative health route passes.
- [ ] App restart and runtime log verified.
- [ ] Synchronous `ping` control called through AppAgent.
- [ ] AppGetState observes the bridge mutation.
- [ ] 4, 8, 12, and 20 KB RunBundle payloads measured.
- [ ] Four read-only specialist subagents run concurrently.
- [ ] Strict JSON returns to Coordinator without hand copy.
- [ ] Human approval is absent from agent-callable bridge controls.
- [ ] Critical path runs offline.
- [ ] App and dashboard `.swarm` exports import on the second laptop.

## Gate status

**Not passed.** This document prevents the two implementation streams from treating the earlier
read-only inspection as proof of live runtime behavior.
