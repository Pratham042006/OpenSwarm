import { getAnalyzedFixture } from './fixtures';
import type { BundleSource, Evidence, RunBundle } from './types';
import { isRunBundle } from './types';

const STORAGE_KEY = 'converge-deal-assurance-state-v1';

export interface DealAssuranceState {
  bundle: RunBundle;
  source: BundleSource;
  selectedPackageId: string | null;
  actor: string;
  busyAction: string | null;
  error: string | null;
  notice: string | null;
  evidence: Evidence | null;
}

export type DealAssuranceAction =
  | { type: 'load'; bundle: RunBundle; source: BundleSource; notice?: string }
  | { type: 'select_package'; packageId: string | null }
  | { type: 'set_actor'; actor: string }
  | { type: 'busy'; action: string | null }
  | { type: 'error'; message: string | null }
  | { type: 'notice'; message: string | null }
  | { type: 'evidence'; evidence: Evidence | null };

function defaultState(): DealAssuranceState {
  return {
    bundle: getAnalyzedFixture(),
    source: 'golden_analyzed',
    selectedPackageId: null,
    actor: 'Demo operator',
    busyAction: null,
    error: null,
    notice: null,
    evidence: null,
  };
}

export function loadInitialState(): DealAssuranceState {
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return defaultState();
    const parsed = JSON.parse(raw) as Partial<DealAssuranceState>;
    if (!isRunBundle(parsed.bundle)) return defaultState();
    return {
      ...defaultState(),
      bundle: parsed.bundle,
      source: parsed.source ?? 'offline_fallback',
      selectedPackageId: parsed.selectedPackageId ?? parsed.bundle.selected_package_id,
      actor: parsed.actor || 'Demo operator',
    };
  } catch {
    return defaultState();
  }
}

export function persistState(state: DealAssuranceState): void {
  try {
    window.localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify({
        bundle: state.bundle,
        source: state.source,
        selectedPackageId: state.selectedPackageId,
        actor: state.actor,
      }),
    );
  } catch {
    // Storage can be unavailable in private webviews; the live state remains usable.
  }
}

export function dealAssuranceReducer(
  state: DealAssuranceState,
  action: DealAssuranceAction,
): DealAssuranceState {
  switch (action.type) {
    case 'load':
      return {
        ...state,
        bundle: action.bundle,
        source: action.source,
        selectedPackageId: action.bundle.selected_package_id,
        busyAction: null,
        error: null,
        notice: action.notice ?? null,
      };
    case 'select_package':
      return { ...state, selectedPackageId: action.packageId, notice: null };
    case 'set_actor':
      return { ...state, actor: action.actor };
    case 'busy':
      return { ...state, busyAction: action.action, error: action.action ? null : state.error };
    case 'error':
      return { ...state, error: action.message, busyAction: null };
    case 'notice':
      return { ...state, notice: action.message };
    case 'evidence':
      return { ...state, evidence: action.evidence };
    default:
      return state;
  }
}
