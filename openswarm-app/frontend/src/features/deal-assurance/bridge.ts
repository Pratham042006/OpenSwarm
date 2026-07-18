import { cloneBundle } from './fixtures';
import { toCompactState } from './selectors';
import type {
  AgentFindingEnvelope,
  RunBundle,
  Verification,
} from './types';
import { isAgentFindingEnvelope, isRecord, isRunBundle } from './types';

export const AGENT_SAFE_CONTROLS = [
  { name: 'resetDemo', description: 'Reset the local App view to the analyzed Acme fixture.' },
  { name: 'ingestRoleFinding', args: { finding: {} }, description: 'Ingest one scoped role result.' },
  { name: 'ingestRunBundle', args: { bundle: {} }, description: 'Render a validated RunBundle.' },
  {
    name: 'ingestVerification',
    args: { verification: {} },
    description: 'Update the final-artifact verification proof.',
  },
];

function recalculateFindingMetrics(bundle: RunBundle): void {
  bundle.metrics.findings_total = bundle.findings.length;
  bundle.metrics.evidence_backed_findings = bundle.findings.filter(
    (finding) => finding.evidence.length > 0,
  ).length;
  bundle.metrics.blocking_findings = bundle.findings.filter(
    (finding) => finding.verdict === 'block',
  ).length;
  bundle.metrics.conditional_findings = bundle.findings.filter(
    (finding) => finding.verdict === 'conditional',
  ).length;
}

export function applyRoleFinding(
  current: RunBundle,
  envelope: AgentFindingEnvelope,
): RunBundle {
  if (envelope.run_id !== current.run_id) {
    throw new Error(`Finding run ${envelope.run_id} does not match ${current.run_id}.`);
  }
  const agent = current.agents.find((item) => item.agent_id === envelope.agent.agent_id);
  if (!agent || agent.domain !== envelope.agent.domain) {
    throw new Error('The finding agent is not assigned to this RunBundle.');
  }
  const assigned = new Set(agent.assigned_term_ids);
  if (envelope.findings.some((finding) => !assigned.has(finding.term_id))) {
    throw new Error('A finding references a term outside the agent assignment.');
  }

  const next = cloneBundle(current);
  next.findings = [
    ...next.findings.filter((finding) => finding.agent_id !== envelope.agent.agent_id),
    ...envelope.findings,
  ];
  const nextAgent = next.agents.find((item) => item.agent_id === envelope.agent.agent_id);
  if (nextAgent) {
    nextAgent.status = envelope.agent.status;
    nextAgent.finding_ids = envelope.findings.map((finding) => finding.finding_id);
    nextAgent.error_id = null;
  }
  recalculateFindingMetrics(next);
  return next;
}

export function isVerification(value: unknown): value is Verification {
  return (
    isRecord(value) &&
    (value.status === 'not_run' || value.status === 'passed' || value.status === 'failed') &&
    typeof value.package_digest_checked === 'boolean' &&
    Array.isArray(value.checks) &&
    typeof value.regression_detected === 'boolean' &&
    Array.isArray(value.remaining_violation_ids)
  );
}

export function applyVerification(current: RunBundle, verification: Verification): RunBundle {
  const next = cloneBundle(current);
  next.verification = verification;
  next.phase = verification.status === 'passed' ? 'verified' : verification.status === 'failed'
    ? 'verification_failed'
    : next.phase;
  next.metrics.checks_total = verification.checks.length;
  next.metrics.checks_passed = verification.checks.filter((check) => check.status === 'pass').length;
  next.metrics.regressions_detected = verification.regression_detected ? 1 : 0;
  next.metrics.unapproved_terms_propagated = verification.remaining_violation_ids.length;
  return next;
}

export interface BridgeCallbacks {
  getBundle: () => RunBundle;
  getSelectedPackageId: () => string | null;
  reset: () => void;
  ingestBundle: (bundle: RunBundle) => void;
  ingestRoleFinding: (envelope: AgentFindingEnvelope) => void;
  ingestVerification: (verification: Verification) => void;
}

export function registerDealAssuranceBridge(callbacks: BridgeCallbacks): void {
  window.OPENSWARM_APP?.register({
    rules:
      'Render and inspect deal-assurance evidence. Package approval is a human-only UI action.',
    controls: AGENT_SAFE_CONTROLS,
    getState: () => toCompactState(callbacks.getBundle(), callbacks.getSelectedPackageId()),
    invoke: (name, args = {}) => {
      try {
        if (name === 'resetDemo') {
          callbacks.reset();
          return { ok: true, control: name };
        }
        if (name === 'ingestRunBundle') {
          if (!isRunBundle(args.bundle)) return { ok: false, error: 'bundle must be RunBundle v1' };
          callbacks.ingestBundle(args.bundle);
          return { ok: true, control: name, run_id: args.bundle.run_id };
        }
        if (name === 'ingestRoleFinding') {
          if (!isAgentFindingEnvelope(args.finding)) {
            return { ok: false, error: 'finding must be AgentFindingEnvelope v1' };
          }
          callbacks.ingestRoleFinding(args.finding);
          return { ok: true, control: name, agent_id: args.finding.agent.agent_id };
        }
        if (name === 'ingestVerification') {
          if (!isVerification(args.verification)) {
            return { ok: false, error: 'verification must match RunBundle verification shape' };
          }
          callbacks.ingestVerification(args.verification);
          return { ok: true, control: name, status: args.verification.status };
        }
        return { ok: false, error: `Unknown control: ${name}` };
      } catch (error) {
        return { ok: false, error: error instanceof Error ? error.message : String(error) };
      }
    },
  });
}
