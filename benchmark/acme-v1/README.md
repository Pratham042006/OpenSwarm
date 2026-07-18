# Acme v1

Immutable single-scenario benchmark. Specialists may read only the evidence artifacts allowed by
the registry. They may not read `ground-truth.json` or the regression expectations.

Every execution copies these files into `runs/<run_id>/`; application code never writes here.
