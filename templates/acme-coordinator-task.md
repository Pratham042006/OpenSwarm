# Run the Acme deal-assurance coordinator

Use `agents/coordinator.md` for run `{{run_id}}` and scenario `acme-v1`.

Customer wording:

> Offer Acme production SSO, a 99.99% production uptime SLA, all processing exclusively in the EU,
> production go-live on September 1, 2026, and no implementation fee.

Launch all four specialists concurrently. Preserve their JSON exactly, validate each envelope,
submit the valid set to the deterministic backend, and ingest the returned RunBundle into the
user-selected App through native AppAgent. Do not approve or execute a package.
