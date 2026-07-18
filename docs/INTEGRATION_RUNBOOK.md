# Integration and Git runbook

Replace `<repo-url>` with the existing GitHub remote. Commands assume branch protection is not yet
enabled; add it as soon as collaborators are configured.

## Initial serial setup

On the integration laptop:

```bash
git checkout main
git pull --ff-only origin main
git checkout -b integration
python scripts/validate_contracts.py
python -m pytest
git push -u origin integration
```

After Gate 0 and all contracts pass:

```bash
git tag -a contract-v1 -m "Freeze RunBundle v1 and Acme v1 benchmark"
git push origin contract-v1
```

Do not tag until the native App spike and golden contracts both pass.

## Laptop A setup

```bash
git clone <repo-url> converge-truth-engine
cd converge-truth-engine
git fetch --tags origin
git checkout -b stream/truth-engine contract-v1
python -m pip install -e '.[dev]'
python scripts/validate_contracts.py
```

Paste `prompts/STREAM_A_TRUTH_ENGINE.md` into the model running on Laptop A.

## Laptop B setup

```bash
git clone <repo-url> converge-openswarm-experience
cd converge-openswarm-experience
git fetch --tags origin
git checkout -b stream/openswarm-experience contract-v1
python -m pip install -e '.[dev]'
python scripts/validate_contracts.py
```

Open the installed OpenSwarm 1.5.8 App workspace from this clone. Paste
`prompts/STREAM_B_OPENSWARM_EXPERIENCE.md` into the model on Laptop B.

## Stream commit discipline

At each work-package boundary:

```bash
git status --short
python scripts/validate_contracts.py
python -m pytest
git diff --check
git add <owned-paths-only>
git commit -m "<stream>: <completed behavior>"
git push -u origin <stream-branch>
```

Do not run repository-wide auto-fixes from a stream branch. Do not commit generated runs, App build
output, `.env`, dependencies, or OpenSwarm machine-specific ports.

## Gate merge procedure

On the integration laptop:

```bash
git checkout integration
git pull --ff-only origin integration
git fetch origin
git merge --no-ff origin/stream/truth-engine
python scripts/validate_contracts.py
python -m pytest
git merge --no-ff origin/stream/openswarm-experience
python scripts/validate_contracts.py
python -m pytest
```

Then implement/adjust only the integration-owned backend adapter and native tests. Commit and push
when the gate passes.

If either merge changes `contracts/**`, `benchmark/**`, root dependency files, platform scaffold, or
the other stream's paths, abort the merge review and ask that stream to clean its branch.

## Integration test order

1. contract schema and semantic validation;
2. Truth Engine unit tests;
3. App frontend tests;
4. backend adapter contract tests;
5. native App health/bridge smoke test;
6. four-specialist OpenSwarm flow;
7. approval/digest flow;
8. regression verification;
9. reset and repeat three times;
10. clean `.swarm` import.

## Release to main

Only after the Top Five checklist passes:

```bash
git checkout main
git pull --ff-only origin main
git merge --no-ff integration
python scripts/validate_contracts.py
python -m pytest
git tag -a demo-v1 -m "Top-five demo candidate"
git push origin main
git push origin demo-v1
```

Export the App and dashboard through OpenSwarm into `release-assets/`, validate import on the other
laptop, then commit those release bundles from the integration laptop.

## Recovery rules

- Failed stream test: fix on that stream branch; do not patch around it in integration.
- Contract ambiguity: integration owner decides and creates a new contract commit before both
  streams continue.
- Runtime mismatch: update the spike record and App paths before feature work continues.
- Merge conflict in an owned path: owning stream resolves it.
- Merge conflict in a shared path: integration owner resolves it after both streams stop editing.
- Demo failure: use the explicitly labeled golden-fixture fallback; never claim it is live.
