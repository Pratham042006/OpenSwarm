# Runtime smoke record

The Stream B UI build supports synchronous `resetDemo`, `ingestRoleFinding`, `ingestRunBundle`, and
`ingestVerification` controls. It deliberately exposes no approval, execution, send, or external
write control.

Payload ceiling is **not yet measured** in the installed OpenSwarm runtime. The analyzed golden
fixture is about 20 KB, so do not claim a 12 KB handoff succeeds until Gate 0 records the result.

Integration owner must record:

- [ ] 4 KB ingestion and compact-state acknowledgement
- [ ] 8 KB ingestion and compact-state acknowledgement
- [ ] 12 KB ingestion and compact-state acknowledgement
- [ ] 20 KB ingestion and compact-state acknowledgement
- [ ] AppAgent calls a synchronous control and observes state
- [ ] four real specialist outputs reach the coordinator without hand copy
- [ ] refresh recovery and offline fixture rendering
- [ ] App and dashboard export/import in a clean instance
