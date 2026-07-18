import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';
import { useClaudeTokens } from '@/shared/styles/ThemeContext';
import type { RunBundle } from '../types';

interface PitchProgressProps {
  bundle: RunBundle;
  hasSelection: boolean;
}

export default function PitchProgress({ bundle, hasSelection }: PitchProgressProps) {
  const c = useClaudeTokens();
  const completed = [
    bundle.findings.length > 0,
    hasSelection,
    Boolean(bundle.manifest),
    bundle.verification.status === 'passed',
  ];
  const active = completed.findIndex((value) => !value);
  const steps = ['Check', 'Choose', 'Approve', 'Verify'];

  return (
    <Box component="nav" aria-label="Deal assurance progress" sx={{ mb: 2.25 }}>
      <Box sx={{ display: 'grid', gridTemplateColumns: 'repeat(4, minmax(0, 1fr))' }}>
        {steps.map((step, index) => {
          const isDone = completed[index];
          const isActive = active === index || (active === -1 && index === steps.length - 1);
          return (
            <Box
              key={step}
              sx={{
                display: 'flex',
                alignItems: 'center',
                gap: { xs: 0.65, sm: 1 },
                minWidth: 0,
                py: 0.5,
                pb: 1,
                borderBottom: `2px solid ${isDone || isActive ? c.accent.primary : c.border.medium}`,
              }}
            >
              <Box
                aria-hidden="true"
                sx={{
                  display: 'grid',
                  placeItems: 'center',
                  width: { xs: 23, sm: 27 },
                  height: { xs: 23, sm: 27 },
                  flex: '0 0 auto',
                  borderRadius: '50%',
                  border: `1px solid ${isDone || isActive ? c.accent.primary : c.border.strong}`,
                  bgcolor: isDone ? c.accent.primary : 'transparent',
                  color: isDone ? '#fff' : isActive ? c.text.primary : c.text.tertiary,
                  fontSize: 11.5,
                  fontWeight: 700,
                }}
              >
                {isDone ? '✓' : index + 1}
              </Box>
              <Typography
                sx={{
                  overflow: 'hidden',
                  textOverflow: 'ellipsis',
                  color: isActive || isDone ? c.text.primary : c.text.tertiary,
                  fontSize: { xs: 11.5, sm: 13 },
                  fontWeight: isActive ? 700 : 550,
                  whiteSpace: 'nowrap',
                }}
              >
                {step}
              </Typography>
            </Box>
          );
        })}
      </Box>
    </Box>
  );
}
