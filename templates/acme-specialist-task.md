# Scoped specialist task

Run ID: `{{run_id}}`
Agent instructions: `{{agent_instruction_path}}`
Assigned term IDs: `{{assigned_term_ids}}`
Allowed evidence paths: `{{allowed_evidence_paths}}`

Read the AgentFindingEnvelope v1 schema and only the supplied evidence paths. Return one strict JSON
object and nothing else. Unknown remains unknown; every pass, conditional, or block finding needs
an exact excerpt and complete-artifact digest. Do not read ground truth, golden outputs, or the
regression fixture.
