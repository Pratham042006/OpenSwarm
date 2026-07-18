import analyzedJson from '../../../../../contracts/v1/examples/acme-analyzed.json';
import verifiedJson from '../../../../../contracts/v1/examples/acme-verified.json';
import type {
  AgentFindingEnvelope,
  DecisionRequest,
  RunBundle,
} from './types';

const analyzedFixture = analyzedJson as unknown as RunBundle;
const verifiedFixture = verifiedJson as unknown as RunBundle;

export function cloneBundle(bundle: RunBundle): RunBundle {
  return JSON.parse(JSON.stringify(bundle)) as RunBundle;
}

export function getAnalyzedFixture(): RunBundle {
  return cloneBundle(analyzedFixture);
}

export function getVerifiedFixture(): RunBundle {
  return cloneBundle(verifiedFixture);
}

export function toDecisionRequest(bundle: RunBundle): DecisionRequest {
  return {
    contract_version: '1.0',
    scenario_id: bundle.scenario_id,
    ...bundle.request,
    priority_locks: bundle.priority_locks,
  };
}

export function toAgentFindingEnvelopes(bundle: RunBundle): AgentFindingEnvelope[] {
  return bundle.agents.map((agent) => ({
    contract_version: '1.0',
    run_id: bundle.run_id,
    agent: {
      agent_id: agent.agent_id,
      domain: agent.domain,
      status: agent.status,
      assigned_term_ids: agent.assigned_term_ids,
    },
    findings: bundle.findings.filter((finding) => finding.agent_id === agent.agent_id),
  }));
}
