import Box from '@mui/material/Box';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import { useClaudeTokens } from '@/shared/styles/ThemeContext';
import type { RunBundle } from '../types';
import Panel from './Panel';

interface ManifestPanelProps {
  bundle: RunBundle;
}

function formatDeadline(deadline: string) {
  const date = new Date(`${deadline}T00:00:00Z`);
  if (Number.isNaN(date.getTime())) return deadline;
  return new Intl.DateTimeFormat('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    timeZone: 'UTC',
  }).format(date);
}

export default function ManifestPanel({ bundle }: ManifestPanelProps) {
  const c = useClaudeTokens();
  return (
    <Panel
      eyebrow="After approval"
      title="Delivery handoff"
      action={
        bundle.manifest ? (
          <Typography sx={{ color: c.text.secondary, fontSize: 13, fontWeight: 700 }}>
            {bundle.manifest.obligations.length} commitments
          </Typography>
        ) : undefined
      }
    >
      {!bundle.manifest ? (
        <Typography sx={{ color: c.text.secondary, fontSize: 13.5, lineHeight: 1.55 }}>
          Approve an offer to turn its agreed terms into an owner-by-owner delivery plan.
        </Typography>
      ) : (
        <Stack>
          {bundle.manifest.obligations.map((obligation, index) => (
            <Box
              key={obligation.obligation_id}
              sx={{
                py: 1.2,
                borderBottom:
                  index < bundle.manifest!.obligations.length - 1
                    ? `1px solid ${c.border.subtle}`
                    : 'none',
              }}
            >
              <Stack direction="row" justifyContent="space-between" gap={1}>
                <Typography sx={{ fontSize: 14, fontWeight: 760, lineHeight: 1.4 }}>
                  {obligation.title}
                </Typography>
                <Typography
                  sx={{
                    flexShrink: 0,
                    color: obligation.status === 'blocked' ? c.status.error : c.text.tertiary,
                    fontSize: 13,
                    fontWeight: 700,
                    textTransform: 'capitalize',
                  }}
                >
                  {obligation.status}
                </Typography>
              </Stack>
              <Typography sx={{ color: c.text.tertiary, fontSize: 13, mt: 0.45 }}>
                {obligation.owner_role} owner · Due {formatDeadline(obligation.deadline)}
              </Typography>
              <Typography sx={{ color: c.text.secondary, fontSize: 13, lineHeight: 1.5, mt: 0.55 }}>
                Success looks like: {obligation.acceptance_check}
              </Typography>
            </Box>
          ))}
        </Stack>
      )}
    </Panel>
  );
}
