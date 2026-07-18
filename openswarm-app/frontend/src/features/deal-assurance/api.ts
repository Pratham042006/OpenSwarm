import type {
  AgentFindingEnvelope,
  DecisionRequest,
  PackageApproval,
  PriorityLock,
  RunBundle,
} from './types';
import { isRunBundle } from './types';

const API_BASE = '/api/deal-assurance';

export class DealAssuranceApiError extends Error {
  constructor(
    message: string,
    readonly status: number | null,
  ) {
    super(message);
    this.name = 'DealAssuranceApiError';
  }
}

async function parseBundle(response: Response): Promise<RunBundle> {
  let payload: unknown;
  try {
    payload = await response.json();
  } catch {
    throw new DealAssuranceApiError('The deal-assurance service returned invalid JSON.', response.status);
  }

  if (!response.ok) {
    const detail =
      typeof payload === 'object' && payload !== null && 'detail' in payload
        ? String((payload as { detail: unknown }).detail)
        : `Request failed with status ${response.status}.`;
    throw new DealAssuranceApiError(detail, response.status);
  }
  if (!isRunBundle(payload)) {
    throw new DealAssuranceApiError('The backend response is not a RunBundle v1 payload.', response.status);
  }
  return payload;
}

async function postBundle(path: string, body: unknown): Promise<RunBundle> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
  } catch {
    throw new DealAssuranceApiError('The local deal-assurance backend is unavailable.', null);
  }
  return parseBundle(response);
}

export function analyze(
  request: DecisionRequest,
  agentFindings: AgentFindingEnvelope[],
): Promise<RunBundle> {
  return postBundle('/analyze', { request, agent_findings: agentFindings });
}

export function recomputeFrontier(
  bundle: RunBundle,
  priorityLocks: PriorityLock[],
): Promise<RunBundle> {
  return postBundle('/frontier', { bundle, priority_locks: priorityLocks });
}

export function approvePackage(
  bundle: RunBundle,
  packageId: string,
  approvals: PackageApproval[],
): Promise<RunBundle> {
  return postBundle('/approve', { bundle, package_id: packageId, approvals });
}

export function verifyArtifact(
  bundle: RunBundle,
  artifactMode: 'regression' | 'corrected',
): Promise<RunBundle> {
  return postBundle('/verify', { bundle, artifact_mode: artifactMode });
}

export function resetDemo(): Promise<RunBundle> {
  return postBundle('/reset', {});
}

export async function getRun(runId: string): Promise<RunBundle> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE}/runs/${encodeURIComponent(runId)}`);
  } catch {
    throw new DealAssuranceApiError('The local deal-assurance backend is unavailable.', null);
  }
  return parseBundle(response);
}
