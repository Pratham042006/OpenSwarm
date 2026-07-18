import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import Chip from '@mui/material/Chip';
import Stack from '@mui/material/Stack';
import TextField from '@mui/material/TextField';
import Typography from '@mui/material/Typography';
import { useClaudeTokens } from '@/shared/styles/ThemeContext';
import { getApprovalStatus } from '../selectors';
import type { PackageOption, RunBundle } from '../types';
import Panel from './Panel';
import StatusPill from './StatusPill';

interface ApprovalPanelProps {
  bundle: RunBundle;
  selectedPackage: PackageOption | null;
  actor: string;
  busy: boolean;
  onActorChange: (actor: string) => void;
  onApprove: () => void;
}

function roleLabel(role: string) {
  return role
    .replaceAll('_', ' ')
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

function shortDigest(digest: string) {
  return `${digest.slice(0, 10)}…${digest.slice(-8)}`;
}

export default function ApprovalPanel({
  bundle,
  selectedPackage,
  actor,
  busy,
  onActorChange,
  onApprove,
}: ApprovalPanelProps) {
  const c = useClaudeTokens();
  const status = getApprovalStatus(bundle.approvals, selectedPackage);
  return (
    <Panel
      eyebrow="Your decision"
      title="Approve this exact offer"
      action={<StatusPill status={status === 'approved' ? 'pass' : status === 'rejected' ? 'block' : 'queued'} label={status} />}
    >
      {!selectedPackage ? (
        <Typography sx={{ color: c.text.secondary, fontSize: 13.5, lineHeight: 1.55 }}>
          Choose an offer above to see who needs to approve it.
        </Typography>
      ) : (
        <>
          <Typography sx={{ fontSize: 15, fontWeight: 760 }}>{selectedPackage.name}</Typography>
          <Box
            component="details"
            sx={{
              mt: 0.65,
              color: c.text.tertiary,
              '& summary': { cursor: 'pointer', fontSize: 13, lineHeight: 1.5 },
            }}
          >
            <Box component="summary" title={selectedPackage.package_digest}>
              Offer fingerprint · {shortDigest(selectedPackage.package_digest)}
            </Box>
            <Typography
              sx={{
                mt: 0.6,
                fontFamily: c.font.mono,
                fontSize: 13,
                lineHeight: 1.55,
                overflowWrap: 'anywhere',
              }}
            >
              {selectedPackage.package_digest}
            </Typography>
          </Box>
          <Stack direction="row" flexWrap="wrap" gap={0.6} mt={1}>
            {selectedPackage.required_approval_roles.map((role) => {
              const approved = bundle.approvals.some(
                (item) =>
                  item.role === role &&
                  item.package_digest === selectedPackage.package_digest &&
                  item.decision === 'approved',
              );
              return (
                <Chip
                  key={role}
                  size="small"
                  label={`${roleLabel(role)} · ${approved ? 'approved' : 'needed'}`}
                  color={approved ? 'success' : 'default'}
                  variant={approved ? 'filled' : 'outlined'}
                  sx={{ fontSize: 13 }}
                />
              );
            })}
          </Stack>
          <Stack direction={{ xs: 'column', sm: 'row' }} gap={1} mt={1.2}>
            <TextField
              size="small"
              label="Demo approver name"
              value={actor}
              onChange={(event) => onActorChange(event.target.value)}
              disabled={status === 'approved'}
              fullWidth
              inputProps={{ maxLength: 80 }}
            />
            <Button
              variant="contained"
              disabled={busy || status === 'approved' || actor.trim().length === 0}
              onClick={onApprove}
              sx={{
                minWidth: 210,
                bgcolor: c.accent.primary,
                fontSize: 13.5,
                '&:hover': { bgcolor: c.accent.hover },
              }}
            >
              {busy ? 'Preparing handoff…' : 'Approve this exact offer'}
            </Button>
          </Stack>
          <Typography sx={{ color: c.text.tertiary, fontSize: 13, lineHeight: 1.5, mt: 0.9 }}>
            Demo simulation: one person signs for every required role so the full handoff can be
            shown. In production, each role approves independently.
          </Typography>
        </>
      )}
    </Panel>
  );
}
