# Demo install

1. Clone the complete `integration` branch. Do not copy or import `openswarm-app/` by itself: its
   backend uses `converge_core/`, `contracts/`, and `benchmark/` from the repository root.
2. Use the generated OpenSwarm 1.5.8 App workspace in `openswarm-app/`; do not replace it with a
   legacy flat App.
3. Validate the frozen inputs with `python scripts/validate_contracts.py` and `python -m pytest`.
4. Open `openswarm-app/` from that checkout through OpenSwarm App Builder so its bundled frontend
   dependencies and optional backend runtime are used.
5. Confirm `/api/health/check`, then confirm the integration owner's deal-assurance adapter exposes
   analyze, frontier, approve, verify, reset, and run-read endpoints.
6. Open the App. It starts with a clearly labeled analyzed golden fixture and remains useful
   offline. “Run analysis” switches to a live backend bundle only after a valid response.

Do not publish or claim a clean-instance install until both `.swarm` exports pass the integration
owner's Gate 0 and release checks.
