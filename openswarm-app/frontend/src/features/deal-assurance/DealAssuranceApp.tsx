import CloudDoneRounded from '@mui/icons-material/CloudDoneRounded';
import MoreHorizRounded from '@mui/icons-material/MoreHorizRounded';
import PlayArrowRounded from '@mui/icons-material/PlayArrowRounded';
import RefreshRounded from '@mui/icons-material/RefreshRounded';
import ScienceRounded from '@mui/icons-material/ScienceRounded';
import Alert from '@mui/material/Alert';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import Chip from '@mui/material/Chip';
import CircularProgress from '@mui/material/CircularProgress';
import Menu from '@mui/material/Menu';
import MenuItem from '@mui/material/MenuItem';
import Snackbar from '@mui/material/Snackbar';
import Stack from '@mui/material/Stack';
import Tooltip from '@mui/material/Tooltip';
import Typography from '@mui/material/Typography';
import { useEffect, useMemo, useReducer, useRef, useState } from 'react';
import { useClaudeTokens } from '@/shared/styles/ThemeContext';
import * as api from './api';
import {
  applyRoleFinding,
  applyVerification,
  registerDealAssuranceBridge,
} from './bridge';
import AgentStatusStrip from './components/AgentStatusStrip';
import ApprovalPanel from './components/ApprovalPanel';
import DealOverview from './components/DealOverview';
import EvidenceDrawer from './components/EvidenceDrawer';
import ManifestPanel from './components/ManifestPanel';
import PackageFrontier from './components/PackageFrontier';
import PitchProgress from './components/PitchProgress';
import PriorityLocks from './components/PriorityLocks';
import TermMatrix from './components/TermMatrix';
import VerificationPanel from './components/VerificationPanel';
import {
  getAnalyzedFixture,
  getVerifiedFixture,
  toAgentFindingEnvelopes,
  toDecisionRequest,
} from './fixtures';
import { getSelectedPackage } from './selectors';
import {
  dealAssuranceReducer,
  loadInitialState,
  persistState,
} from './store';
import type {
  AgentFindingEnvelope,
  BundleSource,
  PackageApproval,
  PriorityLock,
  RunBundle,
  Verification,
} from './types';

const SOURCE_LABELS: Record<BundleSource, string> = {
  golden_analyzed: 'Acme benchmark · saved analyzed state',
  golden_verified: 'Acme benchmark · caught regression state',
  live_backend: 'Acme benchmark evidence · rules recomputed live',
  agent_ingested: 'OpenSwarm specialist evidence',
  offline_fallback: 'Acme benchmark · offline saved state',
};

const PHASE_LABELS: Record<RunBundle['phase'], string> = {
  created: 'Ready to check',
  extracting: 'Reading the offer',
  collecting_findings: 'Specialists reviewing',
  compiling: 'Combining findings',
  awaiting_priorities: 'Choose priorities',
  awaiting_approval: 'Decision needed',
  approved: 'Offer approved',
  compiling_manifest: 'Creating handoff',
  verifying: 'Checking final document',
  verified: 'Ready to send',
  verification_failed: 'Send blocked',
  infeasible: 'No supported option',
  failed: 'Review failed',
};

function approvalId(role: string): string {
  return `approval_${role.toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '')}`;
}

export default function DealAssuranceApp() {
  const c = useClaudeTokens();
  const [state, dispatch] = useReducer(dealAssuranceReducer, undefined, loadInitialState);
  const [demoAnchor, setDemoAnchor] = useState<HTMLElement | null>(null);
  const bundleRef = useRef(state.bundle);
  const selectedRef = useRef(state.selectedPackageId);
  const requestInFlightRef = useRef(false);
  bundleRef.current = state.bundle;
  selectedRef.current = state.selectedPackageId;

  const selectedPackage = useMemo(
    () => getSelectedPackage(state.bundle, state.selectedPackageId),
    [state.bundle, state.selectedPackageId],
  );

  useEffect(() => persistState(state), [state]);

  useEffect(() => {
    registerDealAssuranceBridge({
      getBundle: () => bundleRef.current,
      getSelectedPackageId: () => selectedRef.current,
      reset: () =>
        dispatch({
          type: 'load',
          bundle: getAnalyzedFixture(),
          source: 'golden_analyzed',
          notice: 'Demo restored to the opening decision.',
        }),
      ingestBundle: (bundle: RunBundle) =>
        dispatch({ type: 'load', bundle, source: 'agent_ingested', notice: 'Specialist evidence received.' }),
      ingestRoleFinding: (envelope: AgentFindingEnvelope) =>
        dispatch({
          type: 'load',
          bundle: applyRoleFinding(bundleRef.current, envelope),
          source: 'agent_ingested',
          notice: `${envelope.agent.domain} review received.`,
        }),
      ingestVerification: (verification: Verification) =>
        dispatch({
          type: 'load',
          bundle: applyVerification(bundleRef.current, verification),
          source: 'agent_ingested',
          notice: 'Final-document result received.',
        }),
    });
  }, []);

  const loadBackendResult = (bundle: RunBundle, message: string) => {
    dispatch({ type: 'load', bundle, source: 'live_backend', notice: message });
  };

  const beginAction = (action: string): boolean => {
    if (requestInFlightRef.current) return false;
    requestInFlightRef.current = true;
    dispatch({ type: 'busy', action });
    return true;
  };

  const handleAnalyze = async () => {
    if (!beginAction('analyze')) return;
    const fixture = getAnalyzedFixture();
    try {
      const result = await api.analyze(toDecisionRequest(fixture), toAgentFindingEnvelopes(fixture));
      loadBackendResult(result, 'Deal checked against four specialist reviews and the joint-feasibility rules.');
    } catch (error) {
      dispatch({ type: 'error', message: error instanceof Error ? error.message : String(error) });
    } finally {
      requestInFlightRef.current = false;
    }
  };

  const handleLocks = async (locks: PriorityLock[]) => {
    if (!beginAction('frontier')) return;
    try {
      const result = await api.recomputeFrontier(state.bundle, locks);
      loadBackendResult(result, 'Supported options updated to honor your priorities.');
    } catch (error) {
      dispatch({ type: 'error', message: error instanceof Error ? error.message : String(error) });
    } finally {
      requestInFlightRef.current = false;
    }
  };

  const handleApprove = async () => {
    if (!selectedPackage || !beginAction('approve')) return;
    const decidedAt = new Date().toISOString();
    const approvals: PackageApproval[] = selectedPackage.required_approval_roles.map((role) => ({
      contract_version: '1.0',
      approval_id: approvalId(role),
      run_id: state.bundle.run_id,
      package_id: selectedPackage.package_id,
      package_digest: selectedPackage.package_digest,
      role,
      actor: state.actor.trim(),
      decision: 'approved',
      decided_at: decidedAt,
      note: `Demo approval recorded for ${selectedPackage.name}.`,
    }));
    try {
      const result = await api.approvePackage(
        state.bundle,
        selectedPackage.package_id,
        approvals,
      );
      loadBackendResult(result, 'Exact offer approved and delivery handoff created.');
    } catch (error) {
      dispatch({ type: 'error', message: error instanceof Error ? error.message : String(error) });
    } finally {
      requestInFlightRef.current = false;
    }
  };

  const handleVerify = async (mode: 'regression' | 'corrected') => {
    if (!beginAction('verify')) return;
    try {
      const result = await api.verifyArtifact(state.bundle, mode);
      loadBackendResult(
        result,
        result.verification.status === 'failed'
          ? `Send blocked — ${result.verification.remaining_violation_ids.length} unapproved promises found in the final document.`
          : 'The corrected proposal matches the exact approved offer.',
      );
    } catch (error) {
      dispatch({ type: 'error', message: error instanceof Error ? error.message : String(error) });
    } finally {
      requestInFlightRef.current = false;
    }
  };

  const handleReset = async () => {
    if (!beginAction('reset')) return;
    try {
      const result = await api.resetDemo();
      loadBackendResult(result, 'Acme demo restored to the opening decision.');
    } catch {
      dispatch({
        type: 'load',
        bundle: getAnalyzedFixture(),
        source: 'offline_fallback',
        notice: 'Backend unavailable — showing the saved Acme demo state.',
      });
    } finally {
      requestInFlightRef.current = false;
    }
  };

  const isFixture = state.source.startsWith('golden') || state.source === 'offline_fallback';
  const busy = state.busyAction !== null;
  const closeMessage = () => dispatch({ type: state.error ? 'error' : 'notice', message: null });

  return (
    <Box sx={{ minHeight: '100vh', bgcolor: c.bg.page, color: c.text.primary }}>
      <Box
        component="header"
        sx={{
          position: 'sticky',
          top: 0,
          zIndex: 20,
          px: { xs: 1.5, sm: 2.5 },
          py: 1,
          bgcolor: `${c.bg.page}F2`,
          backdropFilter: 'blur(14px)',
          borderBottom: `1px solid ${c.border.subtle}`,
        }}
      >
        <Stack direction="row" alignItems="center" justifyContent="space-between" gap={1.5} sx={{ maxWidth: 1320, mx: 'auto' }}>
          <Stack direction="row" alignItems="center" gap={1.2} minWidth={0}>
            <Box component="img" src="/logo.png" alt="" sx={{ width: 34, height: 34, flex: '0 0 auto', objectFit: 'contain' }} />
            <Box minWidth={0}>
              <Typography component="h1" noWrap sx={{ fontSize: { xs: 16, sm: 19 }, fontWeight: 700, letterSpacing: '-0.03em' }}>
                Deal Assurance
              </Typography>
              <Typography noWrap sx={{ color: c.text.tertiary, fontSize: { xs: 11.5, sm: 12.5 } }}>
                Acme enterprise offer · {PHASE_LABELS[state.bundle.phase]}
              </Typography>
            </Box>
          </Stack>
          <Stack direction="row" alignItems="center" gap={0.75} sx={{ flex: '0 0 auto' }}>
            <Tooltip title={SOURCE_LABELS[state.source]}>
              <Chip
                icon={isFixture ? <ScienceRounded /> : <CloudDoneRounded />}
                label={isFixture ? 'Demo scenario' : state.source === 'live_backend' ? 'Recomputed live' : 'Specialist evidence'}
                size="small"
                variant="outlined"
                sx={{ display: { xs: 'none', sm: 'inline-flex' }, height: 30, fontSize: 12 }}
              />
            </Tooltip>
            <Button
              size="small"
              variant="contained"
              startIcon={state.busyAction === 'analyze' ? <CircularProgress size={14} color="inherit" /> : <PlayArrowRounded />}
              disabled={busy}
              onClick={handleAnalyze}
              sx={{ minHeight: 34, px: { xs: 1.2, sm: 1.75 }, whiteSpace: 'nowrap' }}
            >
              {state.busyAction === 'analyze' ? 'Checking…' : 'Check this deal'}
            </Button>
            <Button
              size="small"
              startIcon={<MoreHorizRounded />}
              aria-controls={demoAnchor ? 'demo-controls-menu' : undefined}
              aria-haspopup="true"
              aria-expanded={Boolean(demoAnchor)}
              onClick={(event) => setDemoAnchor(event.currentTarget)}
              sx={{ minWidth: { xs: 38, sm: 74 }, px: { xs: 0.75, sm: 1 } }}
            >
              <Box component="span" sx={{ display: { xs: 'none', sm: 'inline' } }}>Demo</Box>
            </Button>
            <Menu
              id="demo-controls-menu"
              anchorEl={demoAnchor}
              open={Boolean(demoAnchor)}
              onClose={() => setDemoAnchor(null)}
              MenuListProps={{ 'aria-label': 'Demo states' }}
            >
              <MenuItem
                disabled={busy}
                onClick={() => {
                  setDemoAnchor(null);
                  dispatch({ type: 'load', bundle: getAnalyzedFixture(), source: 'golden_analyzed' });
                }}
              >
                Opening decision
              </MenuItem>
              <MenuItem
                disabled={busy}
                onClick={() => {
                  setDemoAnchor(null);
                  dispatch({ type: 'load', bundle: getVerifiedFixture(), source: 'golden_verified' });
                }}
              >
                Caught regression
              </MenuItem>
              <MenuItem
                disabled={busy}
                onClick={() => {
                  setDemoAnchor(null);
                  void handleReset();
                }}
              >
                <RefreshRounded aria-hidden="true" sx={{ mr: 1, fontSize: 18 }} />
                Start over
              </MenuItem>
            </Menu>
          </Stack>
        </Stack>
      </Box>

      <Box component="main" sx={{ maxWidth: 1320, mx: 'auto', px: { xs: 1.5, sm: 2.5 }, py: { xs: 2, sm: 2.75, lg: 3.25 } }}>
        <Stack direction="row" alignItems="center" gap={0.85} mb={1.5} color={c.text.tertiary}>
          <Box aria-hidden="true" sx={{ width: 7, height: 7, borderRadius: '50%', bgcolor: isFixture ? c.accent.primary : c.status.success }} />
          <Typography sx={{ fontSize: 12.5, lineHeight: 1.4 }}>
            {isFixture
              ? 'Demo scenario · Acme benchmark evidence. Check this deal to recompute the decision live.'
              : SOURCE_LABELS[state.source]}
          </Typography>
        </Stack>

        <PitchProgress bundle={state.bundle} hasSelection={Boolean(selectedPackage)} />
        <DealOverview bundle={state.bundle} />
        <Box sx={{ mt: 1.25 }}>
          <AgentStatusStrip bundle={state.bundle} />
        </Box>

        <Box component="section" aria-labelledby="decision-title" sx={{ mt: { xs: 3.5, sm: 4.5 } }}>
          <Typography id="decision-title" component="h2" sx={{ fontSize: { xs: 24, sm: 28 }, fontWeight: 700, letterSpacing: '-0.035em' }}>
            Choose a supported path
          </Typography>
          <Typography sx={{ mt: 0.6, color: c.text.secondary, fontSize: 14.5 }}>
            Set the promises that cannot move, then choose one offer the business can actually deliver.
          </Typography>
        </Box>
        <Box
          sx={{
            mt: 1.6,
            display: 'grid',
            gridTemplateColumns: { xs: '1fr', lg: 'minmax(310px, 0.55fr) minmax(0, 1.45fr)' },
            gap: 1.4,
            alignItems: 'start',
          }}
        >
          <PriorityLocks busy={busy} value={state.bundle.priority_locks} onApply={handleLocks} />
          <PackageFrontier
            bundle={state.bundle}
            selectedPackageId={state.selectedPackageId}
            onSelect={(packageId) => {
              if (!busy) dispatch({ type: 'select_package', packageId });
            }}
          />
        </Box>

        <Box sx={{ mt: 1.4 }}>
          <TermMatrix bundle={state.bundle} onEvidence={(evidence) => dispatch({ type: 'evidence', evidence })} />
        </Box>

        <Box component="section" aria-labelledby="send-ready-title" sx={{ mt: { xs: 3.5, sm: 4.5 } }}>
          <Typography id="send-ready-title" component="h2" sx={{ fontSize: { xs: 24, sm: 28 }, fontWeight: 700, letterSpacing: '-0.035em' }}>
            Turn the decision into a send-ready offer
          </Typography>
          <Typography sx={{ mt: 0.6, color: c.text.secondary, fontSize: 14.5 }}>
            Approval is tied to one exact offer, ownership is assigned, and the final document is checked again.
          </Typography>
        </Box>
        <Box
          sx={{
            mt: 1.6,
            display: 'grid',
            gridTemplateColumns: {
              xs: '1fr',
              lg: state.bundle.manifest
                ? 'repeat(3, minmax(0, 1fr))'
                : selectedPackage
                  ? 'repeat(2, minmax(0, 1fr))'
                  : 'minmax(0, 560px)',
            },
            gap: 1.4,
            alignItems: 'start',
          }}
        >
          <ApprovalPanel
            bundle={state.bundle}
            selectedPackage={selectedPackage}
            actor={state.actor}
            busy={busy}
            onActorChange={(actor) => dispatch({ type: 'set_actor', actor })}
            onApprove={handleApprove}
          />
          {selectedPackage && <ManifestPanel bundle={state.bundle} />}
          {state.bundle.manifest && (
            <VerificationPanel bundle={state.bundle} busy={busy} onVerify={handleVerify} />
          )}
        </Box>

        <Stack
          direction={{ xs: 'column', sm: 'row' }}
          justifyContent="space-between"
          alignItems={{ xs: 'flex-start', sm: 'center' }}
          gap={0.8}
          mt={3.5}
          py={2}
          borderTop={`1px solid ${c.border.subtle}`}
        >
          <Typography sx={{ color: c.text.tertiary, fontSize: 12.5 }}>
            Four scoped specialist reviews. Deterministic feasibility, approval, and final-document checks.
          </Typography>
          <Typography sx={{ color: c.text.tertiary, fontSize: 12.5 }}>
            Downstream actions are simulated in this MVP.
          </Typography>
        </Stack>
      </Box>

      <Snackbar
        open={Boolean(state.error || state.notice)}
        autoHideDuration={5200}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}
        onClose={closeMessage}
      >
        <Alert
          severity={state.error ? 'error' : 'info'}
          variant="filled"
          onClose={closeMessage}
          sx={{ maxWidth: 520, fontSize: 13.5 }}
        >
          {state.error ?? state.notice}
        </Alert>
      </Snackbar>
      <EvidenceDrawer evidence={state.evidence} onClose={() => dispatch({ type: 'evidence', evidence: null })} />
    </Box>
  );
}
