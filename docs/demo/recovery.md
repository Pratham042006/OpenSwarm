# Demo recovery

- **Backend unavailable:** keep the visible fixture, explain the error banner, and choose “Analyzed
  fixture” or “Proof fixture.” Both are explicitly labeled offline golden fallbacks.
- **Malformed or missing specialist:** do not repair it. Keep the affected role failed/unknown and
  rerun that specialist through the coordinator.
- **No feasible package:** relax a hard priority; never select an ineligible package.
- **Approval invalidated:** reselect the backend-returned package and obtain fresh human approvals
  for its new digest.
- **Verification failed:** use the corrected-artifact control and rerun the blind verifier.
- **Stale refresh:** the App reloads its last device-local RunBundle. Use Reset to request canonical
  backend state; if unavailable, Reset visibly falls back to the immutable analyzed fixture.
