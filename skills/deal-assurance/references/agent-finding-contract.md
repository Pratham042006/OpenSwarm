# AgentFindingEnvelope v1 quick reference

The authoritative contract is `contracts/v1/agent-finding.schema.json`. Read it before every live
run. An envelope has exactly:

- `contract_version` = `1.0`;
- the coordinator-provided `run_id`;
- one `agent` with ID, domain, status, and assigned term IDs;
- one or more typed `findings`.

Every finding includes its finding/agent/term IDs, verdict, summary, basis, rule IDs, evidence,
searched artifact IDs, missing evidence, severity, required change, approval owner, and validity
date. `pass`, `conditional`, and `block` require evidence. `unknown` requires no evidence plus at
least one searched artifact and one explicit missing-evidence item. Additional properties are not
allowed.
