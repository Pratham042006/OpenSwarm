---
name: deal-assurance
description: Run the frozen Acme pre-signature compositional deal-assurance demonstration with four scoped specialists and the native App.
---

# Deal assurance

Use this skill only for the Acme v1 deal-assurance path. It is an instruction workflow, not a
filesystem security boundary.

## Workflow

1. Read `references/acme-scenario.md`, `references/agent-finding-contract.md`, and
   `references/evidence-rules.md` completely.
2. Use `agents/coordinator.md` and `templates/acme-coordinator-task.md` to launch the four actual
   specialists concurrently. Do not imitate four roles in one response.
3. Preserve each returned AgentFindingEnvelope verbatim. Validate it before calling the local
   deterministic analyze endpoint.
4. Ingest the returned RunBundle through the selected App's `ingestRunBundle` bridge control.
5. Leave priorities, package selection, and digest-bound approval to the human App UI.
6. After valid approval, the human may run planted-regression or corrected-artifact verification.
7. Report whether the App acknowledgement and compact state match the run. Never infer success
   from a planner statement.

Stop visibly on missing output, malformed JSON, out-of-scope evidence, digest mismatch, no feasible
package, incomplete approval, or verification failure. Do not repair these states silently.
