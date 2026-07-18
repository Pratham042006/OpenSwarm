import CallSplitRounded from '@mui/icons-material/CallSplitRounded';
import ErrorOutlineRounded from '@mui/icons-material/ErrorOutlineRounded';
import Box from '@mui/material/Box';
import Chip from '@mui/material/Chip';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import { useClaudeTokens } from '@/shared/styles/ThemeContext';
import type { RunBundle } from '../types';
import Panel from './Panel';

interface ConflictCoreProps {
  bundle: RunBundle;
}

export default function ConflictCore({ bundle }: ConflictCoreProps) {
  const c = useClaudeTokens();
  const conflict = bundle.conflict_core;
  return (
    <Panel
      eyebrow="Compositional result"
      title={conflict ? 'Requested bundle is infeasible' : 'No conflict core returned'}
      action={
        conflict ? (
          <Chip
            icon={<ErrorOutlineRounded />}
            label={`${conflict.term_ids.length} terms collide`}
            size="small"
            sx={{ color: c.status.error, bgcolor: c.status.errorBg, fontWeight: 750 }}
          />
        ) : undefined
      }
    >
      {conflict ? (
        <>
          <Typography sx={{ fontSize: 13.5, lineHeight: 1.55, fontWeight: 570 }}>
            {conflict.summary}
          </Typography>
          <Stack direction="row" flexWrap="wrap" gap={0.65} mt={1.35}>
            {conflict.term_ids.map((termId) => {
              const term = bundle.proposal.terms.find((item) => item.term_id === termId);
              return (
                <Chip
                  key={termId}
                  label={term?.source_span ?? termId}
                  size="small"
                  variant="outlined"
                  sx={{ maxWidth: '100%', '& .MuiChip-label': { fontSize: 10.5 } }}
                />
              );
            })}
          </Stack>
          <Box sx={{ mt: 1.5, pt: 1.25, borderTop: `1px solid ${c.border.subtle}` }}>
            <Stack direction="row" gap={0.8} alignItems="center" mb={0.65}>
              <CallSplitRounded sx={{ fontSize: 16, color: c.accent.primary }} />
              <Typography sx={{ fontSize: 11, fontWeight: 800 }}>MINIMUM RELAXATION</Typography>
            </Stack>
            {conflict.minimum_relaxations.map((item) => (
              <Typography key={item} sx={{ color: c.text.secondary, fontSize: 12, lineHeight: 1.55 }}>
                • {item}
              </Typography>
            ))}
          </Box>
        </>
      ) : (
        <Typography sx={{ color: c.text.tertiary, fontSize: 13 }}>
          The deterministic engine has not reported a minimal conflict for this state.
        </Typography>
      )}
    </Panel>
  );
}
