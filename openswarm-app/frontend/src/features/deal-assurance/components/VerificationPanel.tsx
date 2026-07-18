import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import { useClaudeTokens } from '@/shared/styles/ThemeContext';
import type { RunBundle } from '../types';
import Panel from './Panel';
import StatusPill from './StatusPill';

interface VerificationPanelProps {
  bundle: RunBundle;
  busy: boolean;
  onVerify: (mode: 'regression' | 'corrected') => void;
}

function subjectLabel(subject: string) {
  return subject
    .replace(/^term_/, '')
    .replaceAll('_', ' ')
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

function checkMessage(check: RunBundle['verification']['checks'][number]) {
  if (check.rule_id === 'RULE_APPROVAL_DIGEST') {
    return check.status === 'pass'
      ? 'The final offer still matches every approval.'
      : 'The offer changed after approval.';
  }
  if (check.rule_id === 'RULE_FORBIDDEN_PROPAGATION') {
    const subject = subjectLabel(check.subject_ref);
    return check.status === 'pass'
      ? `No rejected ${subject} wording appears in the final proposal.`
      : `${subject} wording reappeared after approval.`;
  }
  return check.message.replace(/\bterm_([a-z0-9_]+)\b/gi, (_, value: string) =>
    value.replaceAll('_', ' '),
  );
}

export default function VerificationPanel({ bundle, busy, onVerify }: VerificationPanelProps) {
  const c = useClaudeTokens();
  const verification = bundle.verification;
  const visualStatus = verification.status === 'passed' ? 'pass' : verification.status === 'failed' ? 'block' : 'queued';
  return (
    <Panel
      eyebrow="Before it leaves the team"
      title="Final document check"
      action={<StatusPill status={visualStatus} label={verification.status.replace('_', ' ')} />}
    >
      <Typography sx={{ color: c.text.secondary, fontSize: 13.5, lineHeight: 1.55, mb: verification.checks.length > 0 ? 0.8 : 0 }}>
        {verification.status === 'failed'
          ? 'A hidden change was caught. The proposal is blocked from sending.'
          : verification.status === 'passed'
            ? 'The corrected proposal matches the approved offer and is ready to send.'
            : 'Read the finished proposal against the approved offer before it is sent.'}
      </Typography>
      {verification.checks.length > 0 ? (
        <Stack>
          {verification.checks.map((check, index) => (
            <Stack
              key={check.check_id}
              alignItems="flex-start"
              sx={{
                py: 1,
                borderBottom:
                  index < verification.checks.length - 1
                    ? `1px solid ${c.border.subtle}`
                    : 'none',
              }}
            >
              <Typography
                sx={{
                  color: check.status === 'fail' ? c.status.error : c.status.success,
                  fontSize: 13,
                  fontWeight: 750,
                }}
              >
                {check.status === 'fail' ? 'Needs attention' : 'Passed'}
              </Typography>
              <Typography sx={{ color: c.text.secondary, fontSize: 13.5, lineHeight: 1.5, mt: 0.2 }}>
                {checkMessage(check)}
              </Typography>
              <Box
                component="details"
                sx={{
                  mt: 0.45,
                  color: c.text.tertiary,
                  '& summary': { cursor: 'pointer', fontSize: 13 },
                }}
              >
                <Box component="summary">Technical details</Box>
                <Typography
                  sx={{ mt: 0.45, fontFamily: c.font.mono, fontSize: 13, overflowWrap: 'anywhere' }}
                >
                  {check.rule_id}
                  {check.artifact_id ? ` · ${check.artifact_id}` : ''}
                  {check.locator ? ` · ${check.locator}` : ''}
                </Typography>
              </Box>
            </Stack>
          ))}
        </Stack>
      ) : (
        null
      )}
      <Stack direction={{ xs: 'column', sm: 'row' }} gap={0.8} mt={1.2}>
        <Button
          variant="outlined"
          disabled={busy || !bundle.manifest}
          onClick={() => onVerify('regression')}
          sx={{ fontSize: 13.5 }}
        >
          Demo a hidden edit
        </Button>
        <Button
          variant="contained"
          disabled={busy || !bundle.manifest}
          onClick={() => onVerify('corrected')}
          sx={{
            bgcolor: c.accent.primary,
            fontSize: 13.5,
            '&:hover': { bgcolor: c.accent.hover },
          }}
        >
          Check corrected proposal
        </Button>
      </Stack>
    </Panel>
  );
}
