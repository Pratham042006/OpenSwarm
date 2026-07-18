import CalendarMonthRounded from '@mui/icons-material/CalendarMonthRounded';
import FormatQuoteRounded from '@mui/icons-material/FormatQuoteRounded';
import Box from '@mui/material/Box';
import Chip from '@mui/material/Chip';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import { useClaudeTokens } from '@/shared/styles/ThemeContext';
import { formatTermValue, termKindLabel } from '../selectors';
import type { RunBundle } from '../types';
import Panel from './Panel';

interface ProposalPanelProps {
  bundle: RunBundle;
}

export default function ProposalPanel({ bundle }: ProposalPanelProps) {
  const c = useClaudeTokens();
  return (
    <Panel
      eyebrow="Customer wording"
      title="The exact promise bundle"
      action={
        <Stack direction="row" alignItems="center" gap={0.6} color={c.text.tertiary}>
          <CalendarMonthRounded sx={{ fontSize: 15 }} />
          <Typography sx={{ fontSize: 11.5, fontWeight: 650 }}>{bundle.request.target_date}</Typography>
        </Stack>
      }
    >
      <Box
        sx={{
          position: 'relative',
          p: 1.5,
          pl: 3.6,
          borderRadius: c.radius.md,
          bgcolor: c.bg.secondary,
          borderLeft: `3px solid ${c.accent.primary}`,
        }}
      >
        <FormatQuoteRounded
          aria-hidden="true"
          sx={{ position: 'absolute', left: 9, top: 10, color: c.accent.primary, fontSize: 20 }}
        />
        <Typography sx={{ fontSize: 13.5, lineHeight: 1.55, fontWeight: 530 }}>
          {bundle.proposal.raw_text}
        </Typography>
      </Box>
      <Stack direction="row" flexWrap="wrap" gap={0.75} mt={1.4}>
        {bundle.proposal.terms.map((term, index) => (
          <Chip
            key={term.term_id}
            label={`${index + 1}. ${termKindLabel(term)} · ${formatTermValue(term)}`}
            size="small"
            variant="outlined"
            sx={{
              height: 27,
              bgcolor: c.bg.elevated,
              borderColor: c.border.medium,
              '& .MuiChip-label': { px: 1, fontSize: 11.2, fontWeight: 650 },
            }}
          />
        ))}
      </Stack>
    </Panel>
  );
}
