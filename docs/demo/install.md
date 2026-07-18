# Demo install

1. Use the generated OpenSwarm 1.5.8 App workspace in `openswarm-app/`; do not replace it with a
   legacy flat App.
2. Validate the frozen inputs with `python scripts/validate_contracts.py` and `python -m pytest`.
3. Open the workspace through OpenSwarm App Builder so its bundled frontend dependencies and
   optional backend runtime are used.
4. Confirm `/api/health/check`, then confirm the integration owner's deal-assurance adapter exposes
   analyze, frontier, approve, verify, reset, and run-read endpoints.
5. Open the App. It starts with a clearly labeled analyzed golden fixture and remains useful
   offline. “Run analysis” switches to a live backend bundle only after a valid response.

Do not publish or claim a clean-instance install until both `.swarm` exports pass the integration
owner's Gate 0 and release checks.
