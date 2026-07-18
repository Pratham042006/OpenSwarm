export type RunPhase =
  | 'created'
  | 'extracting'
  | 'collecting_findings'
  | 'compiling'
  | 'awaiting_priorities'
  | 'awaiting_approval'
  | 'approved'
  | 'compiling_manifest'
  | 'verifying'
  | 'verified'
  | 'verification_failed'
  | 'infeasible'
  | 'failed';

export type AgentDomain =
  | 'product'
  | 'reliability_security'
  | 'commercial_legal'
  | 'delivery_finance';

export type AgentStatus = 'queued' | 'running' | 'completed' | 'failed';
export type Verdict = 'pass' | 'conditional' | 'block' | 'unknown';
export type VisualStatus = Verdict | AgentStatus | 'outside_scope' | 'error';

export interface RequestSummary {
  request_id: string;
  customer_id: string;
  proposal_artifact_id: string;
  proposal_text: string;
  received_at: string;
  target_date: string;
}

export interface DecisionRequest extends RequestSummary {
  contract_version: '1.0';
  scenario_id: string;
  priority_locks: PriorityLock[];
}

export interface ProposalTerm {
  term_id: string;
  kind: 'feature' | 'sla' | 'residency' | 'launch' | 'fee';
  subject: string;
  operator: 'eq' | 'gte' | 'lte' | 'contains' | 'excludes';
  value: unknown;
  unit: string | null;
  effective_at: string | null;
  scope: string;
  source_span: string;
}

export interface Proposal {
  raw_text: string;
  terms: ProposalTerm[];
}

export interface AgentRecord {
  agent_id: string;
  domain: AgentDomain;
  status: AgentStatus;
  assigned_term_ids: string[];
  finding_ids: string[];
  error_id: string | null;
}

export interface AgentEnvelopeRecord {
  agent_id: string;
  domain: AgentDomain;
  status: AgentStatus;
  assigned_term_ids: string[];
}

export interface Evidence {
  artifact_id: string;
  locator: string;
  excerpt: string;
  artifact_digest: string;
}

export interface Finding {
  finding_id: string;
  agent_id: string;
  term_id: string;
  verdict: Verdict;
  summary: string;
  basis: 'explicit' | 'rule' | 'inferred';
  rule_ids: string[];
  evidence: Evidence[];
  searched_artifact_ids: string[];
  missing_evidence: string[];
  severity: 'critical' | 'high' | 'medium' | 'low';
  required_change: string | null;
  approval_owner: string | null;
  valid_as_of: string;
}

export interface AgentFindingEnvelope {
  contract_version: '1.0';
  run_id: string;
  agent: AgentEnvelopeRecord;
  findings: Finding[];
}

export interface PriorityLock {
  term_id: string;
  mode: 'hard' | 'prefer';
  required_value: unknown;
}

export interface ConflictCore {
  term_ids: string[];
  rule_ids: string[];
  summary: string;
  minimum_relaxations: string[];
}

export interface TermResolution {
  term_id: string;
  disposition: 'accepted' | 'modified' | 'deferred' | 'rejected';
  committed_value: unknown;
  effective_at: string | null;
  explanation: string;
  source_finding_ids: string[];
}

export interface Economics {
  currency: 'USD';
  customer_fee: number;
  delivery_cost: number;
  margin_bps: number;
}

export interface ObligationPreview {
  title: string;
  owner_role: string;
  deadline: string;
  acceptance_check: string;
  source_term_ids: string[];
}

export interface PackageOption {
  package_id: string;
  name: string;
  description: string;
  term_resolutions: TermResolution[];
  required_approval_roles: string[];
  economics: Economics;
  obligation_previews: ObligationPreview[];
  policy_check_ids: string[];
  objective_vector: {
    production_delay_days: number;
    customer_fee: number;
    sla_bps: number;
  };
  package_digest: string;
  eligible: boolean;
  ineligibility_reasons: string[];
}

export interface ApprovalRecord {
  approval_id: string;
  package_id: string;
  package_digest: string;
  role: string;
  actor: string;
  decision: 'approved' | 'rejected';
  decided_at: string;
  note: string;
}

export interface PackageApproval extends ApprovalRecord {
  contract_version: '1.0';
  run_id: string;
}

export interface Obligation {
  obligation_id: string;
  package_id: string;
  title: string;
  owner_role: string;
  deadline: string;
  acceptance_check: string;
  source_term_ids: string[];
  source_finding_ids: string[];
  target_system: string;
  status: 'open' | 'completed' | 'blocked';
}

export interface Manifest {
  manifest_id: string;
  package_id: string;
  package_digest: string;
  obligations: Obligation[];
}

export interface ActionRecord {
  action_id: string;
  kind: 'prepare_proposal' | 'prepare_manifest' | 'simulate_export';
  target_artifact_id: string;
  status: 'proposed' | 'applied' | 'blocked' | 'failed';
  before_digest: string | null;
  after_digest: string | null;
  package_id: string;
  source_term_ids: string[];
  approval_ids: string[];
}

export interface VerificationCheck {
  check_id: string;
  rule_id: string;
  subject_ref: string;
  status: 'pass' | 'fail';
  message: string;
  artifact_id: string | null;
  locator: string | null;
}

export interface Verification {
  status: 'not_run' | 'passed' | 'failed';
  package_digest_checked: boolean;
  checks: VerificationCheck[];
  regression_detected: boolean;
  remaining_violation_ids: string[];
}

export interface Metrics {
  terms_total: number;
  findings_total: number;
  evidence_backed_findings: number;
  blocking_findings: number;
  conditional_findings: number;
  cross_domain_collisions: number;
  packages_eligible: number;
  obligations_total: number;
  obligations_with_complete_metadata: number;
  unapproved_terms_propagated: number;
  checks_total: number;
  checks_passed: number;
  regressions_detected: number;
}

export interface Issue {
  issue_id: string;
  code: string;
  message: string;
  subject_ref: string | null;
}

export interface RunBundle {
  contract_version: '1.0';
  run_id: string;
  scenario_id: string;
  phase: RunPhase;
  request: RequestSummary;
  proposal: Proposal;
  agents: AgentRecord[];
  findings: Finding[];
  priority_locks: PriorityLock[];
  conflict_core: ConflictCore | null;
  packages: PackageOption[];
  selected_package_id: string | null;
  approvals: ApprovalRecord[];
  manifest: Manifest | null;
  actions: ActionRecord[];
  verification: Verification;
  metrics: Metrics;
  unknowns: Issue[];
  errors: Issue[];
}

export type BundleSource =
  | 'golden_analyzed'
  | 'golden_verified'
  | 'live_backend'
  | 'agent_ingested'
  | 'offline_fallback';

export interface CompactAppState {
  run_id: string;
  phase: RunPhase;
  role_statuses: Record<AgentDomain, AgentStatus>;
  eligible_package_ids: string[];
  selected_package_id: string | null;
  approval_status: 'pending' | 'approved' | 'rejected';
  verification_status: Verification['status'];
  unresolved_critical_count: number;
}

export function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

export function isRunBundle(value: unknown): value is RunBundle {
  if (!isRecord(value)) return false;
  return (
    value.contract_version === '1.0' &&
    typeof value.run_id === 'string' &&
    typeof value.scenario_id === 'string' &&
    typeof value.phase === 'string' &&
    isRecord(value.request) &&
    isRecord(value.proposal) &&
    Array.isArray(value.agents) &&
    Array.isArray(value.findings) &&
    Array.isArray(value.priority_locks) &&
    Array.isArray(value.packages) &&
    Array.isArray(value.approvals) &&
    Array.isArray(value.actions) &&
    isRecord(value.verification) &&
    isRecord(value.metrics) &&
    Array.isArray(value.unknowns) &&
    Array.isArray(value.errors)
  );
}

export function isAgentFindingEnvelope(value: unknown): value is AgentFindingEnvelope {
  if (!isRecord(value) || !isRecord(value.agent)) return false;
  return (
    value.contract_version === '1.0' &&
    typeof value.run_id === 'string' &&
    typeof value.agent.agent_id === 'string' &&
    typeof value.agent.domain === 'string' &&
    Array.isArray(value.agent.assigned_term_ids) &&
    Array.isArray(value.findings) &&
    value.findings.length > 0
  );
}
