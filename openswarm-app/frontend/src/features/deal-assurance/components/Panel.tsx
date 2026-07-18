import { useId, type ReactNode } from 'react';
import Box from '@mui/material/Box';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import { useClaudeTokens } from '@/shared/styles/ThemeContext';

interface PanelProps {
  eyebrow?: string;
  title: string;
  action?: ReactNode;
  children: ReactNode;
  compact?: boolean;
}

export default function Panel({ eyebrow, title, action, children, compact = false }: PanelProps) {
  const c = useClaudeTokens();
  const titleId = useId();
  return (
    <Box
      component="section"
      aria-labelledby={titleId}
      sx={{
        minWidth: 0,
        p: compact ? { xs: 2, sm: 2.25 } : { xs: 2.25, sm: 2.75 },
        borderRadius: 2.5,
        border: `1px solid ${c.border.subtle}`,
        bgcolor: c.bg.surface,
      }}
    >
      <Stack direction="row" alignItems="flex-start" justifyContent="space-between" gap={2} mb={2}>
        <Box minWidth={0}>
          {eyebrow && (
            <Typography
              sx={{
                color: c.text.tertiary,
                fontWeight: 600,
                fontSize: 12.5,
                mb: 0.45,
              }}
            >
              {eyebrow}
            </Typography>
          )}
          <Typography id={titleId} component="h2" sx={{ fontWeight: 700, fontSize: { xs: 18, sm: 20 }, letterSpacing: '-0.025em' }}>
            {title}
          </Typography>
        </Box>
        {action}
      </Stack>
      {children}
    </Box>
  );
}
