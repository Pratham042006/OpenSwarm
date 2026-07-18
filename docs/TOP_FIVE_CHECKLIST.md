# Top-five delivery checklist

This is the release gate. A polished partial demo does not pass.

## Must be real

- [ ] Four OpenSwarm specialist subagents run and return distinct scoped findings.
- [ ] Exact evidence excerpts and artifact digests validate.
- [ ] The complete requested bundle is proven infeasible by deterministic rules.
- [ ] A minimal conflict set is shown.
- [ ] Feasible alternatives change when date or pilot budget changes.
- [ ] Human priority locks can produce zero feasible packages.
- [ ] Package approval is bound to the exact digest and required roles.
- [ ] Obligations have owner, deadline, acceptance check, and source trace.
- [ ] The planted rejected-term regression is caught from the final artifact.
- [ ] The App and dashboard import into a clean OpenSwarm instance.

## Must be understandable

- [ ] Problem is clear before the solution is named.
- [ ] UI explains pass, conditional, block, unknown, outside-scope, and error without color.
- [ ] The exact customer wording stays visible.
- [ ] The minimal conflict is one short explanation, not a wall of agent prose.
- [ ] Packages show changed terms, cost, date, service level, and approvals.
- [ ] Simulated connectors are visibly labeled.
- [ ] Demo finishes in 2:30 during rehearsal.

## Must survive judge interaction

- [ ] Lock Sep 1 production + 99.99 + EU-only -> no feasible package.
- [ ] Change Sep 1 to pilot -> frontier recomputes.
- [ ] Reduce pilot budget to $7,000 -> no-fee package disappears.
- [ ] Remove one specialist output -> affected terms become unknown, not green.
- [ ] Modify package after approval -> digest mismatch blocks.
- [ ] Reintroduce rejected wording -> verification fails.
- [ ] Reset -> canonical state restored in under five seconds.

## Reliability gate

Run three times from a clean reset:

- [ ] Same critical findings.
- [ ] Same package eligibility for identical input.
- [ ] Zero unapproved terms propagated.
- [ ] Regression always detected.
- [ ] No manual file repair or copy/paste.
- [ ] Critical interface works offline.

## Stop-building rule

Once every item above passes, stop adding features. Spend remaining time on pitch delivery, UI
legibility, failure recovery, and a backup recording. A second scenario, voice, or live connector is
allowed only after the complete checklist passes twice on another laptop.
