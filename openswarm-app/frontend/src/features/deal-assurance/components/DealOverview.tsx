import Box from '@mui/material/Box';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import { useClaudeTokens } from '@/shared/styles/ThemeContext';
import { formatTermValue, termKindLabel } from '../selectors';
import type { RunBundle } from '../types';

interface DealOverviewProps {
  bundle: RunBundle;
}

function humanDate(value: string): string {
  const date = new Date(`${value}T00:00:00Z`);
  if (Number.isNaN(date.getTime())) return value;
  return new Intl.DateTimeFormat('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    timeZone: 'UTC',
  }).format(date);
}

function overviewState(bundle: RunBundle) {
  if (bundle.verification.status === 'passed') {
    return {
      label: 'Final result',
      title: 'The corrected offer is ready to send',
      summary: 'The final document matches the exact approved package. No rejected promise resurfaced.',
      tone: 'success' as const,
    };
  }
  if (bundle.verification.status === 'failed') {
    const violations = bundle.verification.remaining_violation_ids.length;
    return {
      label: 'Final result',
      title: 'Send blocked — the draft changed after approval',
      summary: `${violations} unapproved ${violations === 1 ? 'promise was' : 'promises were'} found in the final document.`,
      tone: 'error' as const,
    };
  }
  if (bundle.manifest) {
    return {
      label: 'Approved offer',
      title: 'The selected offer is locked and assigned',
      summary: `${bundle.manifest.obligations.length} delivery commitments were compiled from the exact approved package.`,
      tone: 'accent' as const,
    };
  }
  if (bundle.conflict_core) {
    return {
      label: 'Deal verdict',
      title: 'This deal cannot ship as written',
      summary: bundle.conflict_core.summary,
      tone: 'error' as const,
    };
  }
  return {
    label: 'Deal verdict',
    title: 'The offer needs more evidence',
    summary: 'The review did not produce a complete, evidence-backed decision.',
    tone: 'accent' as const,
  };
}

export default function DealOverview({ bundle }: DealOverviewProps) {
  const c = useClaudeTokens();
  const state = overviewState(bundle);
  const tone = state.tone === 'success' ? c.status.success : state.tone === 'error' ? c.status.error : c.accent.primary;
  const conflict = bundle.conflict_core;

  return (
    <Box
      component="section"
      aria-labelledby="deal-verdict-title"
      sx={{
        display: 'grid',
        gridTemplateColumns: { xs: '1fr', lg: 'minmax(0, 1.15fr) minmax(360px, 0.85fr)' },
        overflow: 'hidden',
        borderRadius: 3,
        border: `1px solid ${c.border.medium}`,
        bgcolor: c.bg.surface,
        boxShadow: c.shadow.md,
      }}
    >
      <Box sx={{ p: { xs: 2.5, sm: 3.5, lg: 4.25 } }}>
        <Stack direction="row" alignItems="center" gap={1} mb={1.4}>
          <Box aria-hidden="true" sx={{ width: 9, height: 9, borderRadius: '50%', bgcolor: tone }} />
          <Typography sx={{ color: c.text.secondary, fontSize: 13, fontWeight: 650 }}>
            {state.label}
          </Typography>
        </Stack>
        <Typography
          id="deal-verdict-title"
          component="h2"
          sx={{
            maxWidth: 760,
            fontSize: { xs: 28, sm: 36, lg: 42 },
            lineHeight: 1.08,
            letterSpacing: '-0.04em',
            fontWeight: 700,
          }}
        >
          {state.title}
        </Typography>
        <Typography sx={{ mt: 1.5, maxWidth: 760, color: c.text.secondary, fontSize: { xs: 15, sm: 17 }, lineHeight: 1.55 }}>
          {state.summary}
        </Typography>

        {conflict && bundle.verification.status === 'not_run' && (
          <Box sx={{ mt: 3, pt: 2.25, borderTop: `1px solid ${c.border.subtle}` }}>
            <Typography sx={{ color: c.text.secondary, fontSize: 13, fontWeight: 650 }}>
              Smallest workable change
            </Typography>
            <Box component="ul" sx={{ m: 0, mt: 1, pl: 2.2, color: c.text.secondary }}>
              {conflict.minimum_relaxations.map((item) => (
                <Typography component="li" key={item} sx={{ pl: 0.35, fontSize: 14, lineHeight: 1.6 }}>
                  {item}
                </Typography>
              ))}
            </Box>
          </Box>
        )}
      </Box>

      <Box
        sx={{
          p: { xs: 2.5, sm: 3.5 },
          bgcolor: c.bg.secondary,
          borderLeft: { xs: 0, lg: `1px solid ${c.border.subtle}` },
          borderTop: { xs: `1px solid ${c.border.subtle}`, lg: 0 },
        }}
      >
        <Stack direction="row" alignItems="baseline" justifyContent="space-between" gap={2}>
          <Typography sx={{ fontSize: 13, fontWeight: 650, color: c.text.secondary }}>
            What Acme asked for
          </Typography>
          <Typography sx={{ fontSize: 12, color: c.text.tertiary, whiteSpace: 'nowrap' }}>
            Target {humanDate(bundle.request.target_date)}
          </Typography>
        </Stack>
        <Typography sx={{ mt: 1.4, fontSize: { xs: 15, sm: 16 }, lineHeight: 1.6, fontWeight: 550 }}>
          “{bundle.proposal.raw_text}”
        </Typography>
        <Box
          component="dl"
          sx={{
            display: 'grid',
            gridTemplateColumns: { xs: '1fr 1fr', sm: 'repeat(3, 1fr)', lg: '1fr 1fr' },
            gap: 0,
            m: 0,
            mt: 2.5,
            borderTop: `1px solid ${c.border.medium}`,
          }}
        >
          {bundle.proposal.terms.map((term) => (
            <Box key={term.term_id} sx={{ minWidth: 0, py: 1.25, pr: 1.5, borderBottom: `1px solid ${c.border.subtle}` }}>
              <Typography component="dt" sx={{ color: c.text.tertiary, fontSize: 11.5 }}>
                {termKindLabel(term)}
              </Typography>
              <Typography component="dd" sx={{ m: 0, mt: 0.2, fontSize: 13.5, fontWeight: 650 }}>
                {formatTermValue(term)}
              </Typography>
            </Box>
          ))}
        </Box>
      </Box>
    </Box>
  );
}
