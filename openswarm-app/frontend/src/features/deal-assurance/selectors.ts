import type {
  AgentDomain,
  AgentStatus,
  ApprovalRecord,
  CompactAppState,
  Finding,
  PackageOption,
  ProposalTerm,
  RunBundle,
} from './types';

export const DOMAIN_LABELS: Record<AgentDomain, string> = {
  product: 'Product',
  reliability_security: 'Reliability & Security',
  commercial_legal: 'Commercial & Legal',
  delivery_finance: 'Delivery & Finance',
};

export const DOMAIN_ORDER: AgentDomain[] = [
  'product',
  'reliability_security',
  'commercial_legal',
  'delivery_finance',
];

export function getEligiblePackages(bundle: RunBundle): PackageOption[] {
  return bundle.packages.filter((item) => item.eligible);
}

export function getSelectedPackage(
  bundle: RunBundle,
  selectedPackageId: string | null,
): PackageOption | null {
  if (!selectedPackageId) return null;
  return bundle.packages.find((item) => item.package_id === selectedPackageId) ?? null;
}

export function getFindingsForTerm(bundle: RunBundle, termId: string): Finding[] {
  return bundle.findings.filter((finding) => finding.term_id === termId);
}

export function getFinding(bundle: RunBundle, termId: string, domain: AgentDomain): Finding | null {
  const agentIds = new Set(
    bundle.agents.filter((agent) => agent.domain === domain).map((agent) => agent.agent_id),
  );
  return (
    bundle.findings.find(
      (finding) => finding.term_id === termId && agentIds.has(finding.agent_id),
    ) ?? null
  );
}

export function getAgentStatus(bundle: RunBundle, domain: AgentDomain): AgentStatus {
  return bundle.agents.find((agent) => agent.domain === domain)?.status ?? 'failed';
}

export function getApprovalStatus(
  approvals: ApprovalRecord[],
  selectedPackage: PackageOption | null,
): CompactAppState['approval_status'] {
  if (!selectedPackage) return 'pending';
  const matching = approvals.filter(
    (approval) =>
      approval.package_id === selectedPackage.package_id &&
      approval.package_digest === selectedPackage.package_digest,
  );
  if (matching.some((approval) => approval.decision === 'rejected')) return 'rejected';
  const approvedRoles = new Set(
    matching.filter((approval) => approval.decision === 'approved').map((approval) => approval.role),
  );
  return selectedPackage.required_approval_roles.every((role) => approvedRoles.has(role))
    ? 'approved'
    : 'pending';
}

export function toCompactState(
  bundle: RunBundle,
  selectedPackageId: string | null,
): CompactAppState {
  const selected = getSelectedPackage(bundle, selectedPackageId);
  return {
    run_id: bundle.run_id,
    phase: bundle.phase,
    role_statuses: {
      product: getAgentStatus(bundle, 'product'),
      reliability_security: getAgentStatus(bundle, 'reliability_security'),
      commercial_legal: getAgentStatus(bundle, 'commercial_legal'),
      delivery_finance: getAgentStatus(bundle, 'delivery_finance'),
    },
    eligible_package_ids: getEligiblePackages(bundle).map((item) => item.package_id),
    selected_package_id: selectedPackageId,
    approval_status: getApprovalStatus(bundle.approvals, selected),
    verification_status: bundle.verification.status,
    unresolved_critical_count:
      (bundle.conflict_core?.term_ids.length ?? 0) +
      bundle.unknowns.filter((issue) => issue.code.includes('CRITICAL')).length,
  };
}

export function formatMoney(value: number): string {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    maximumFractionDigits: 0,
  }).format(value);
}

export function formatSla(basisPoints: number): string {
  if (basisPoints === 0) return 'Pilot — no production SLA';
  return `${(basisPoints / 100).toFixed(2)}% SLA`;
}

function formatDate(value: string): string | null {
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value);
  if (!match) return null;

  const [, year, month, day] = match;
  const date = new Date(Date.UTC(Number(year), Number(month) - 1, Number(day)));
  return new Intl.DateTimeFormat('en-US', {
    month: 'long',
    day: 'numeric',
    year: 'numeric',
    timeZone: 'UTC',
  }).format(date);
}

function humanizeTermString(value: string, unit: string | null): string {
  if (value === 'EU_ONLY') return 'EU-only';
  if (value.toLowerCase() === 'available') return 'Available';

  if (unit === 'date' || /^\d{4}-\d{2}-\d{2}$/.test(value)) {
    return formatDate(value) ?? value;
  }

  return value;
}

export function formatTermValue(term: ProposalTerm): string {
  if (term.kind === 'fee' && typeof term.value === 'number') return formatMoney(term.value);
  if (term.kind === 'sla' && typeof term.value === 'number') return formatSla(term.value);
  if (typeof term.value === 'string') {
    return humanizeTermString(term.value, term.unit);
  }
  if (typeof term.value === 'number') {
    return `${term.value}${term.unit ? ` ${term.unit.replaceAll('_', ' ')}` : ''}`;
  }
  return JSON.stringify(term.value);
}

export function termKindLabel(term: ProposalTerm): string {
  const labels: Record<ProposalTerm['kind'], string> = {
    feature: 'Product',
    sla: 'Reliability',
    residency: 'Residency',
    launch: 'Launch',
    fee: 'Commercial',
  };
  return labels[term.kind];
}
