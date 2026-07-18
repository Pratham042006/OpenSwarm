import Box from '@mui/material/Box';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import { useClaudeTokens } from '@/shared/styles/ThemeContext';
import { DOMAIN_LABELS, DOMAIN_ORDER, getAgentStatus } from '../selectors';
import type { RunBundle } from '../types';
import StatusPill from './StatusPill';

interface AgentStatusStripProps {
  bundle: RunBundle;
}

export default function AgentStatusStrip({ bundle }: AgentStatusStripProps) {
  const c = useClaudeTokens();
  const completedCount = DOMAIN_ORDER.filter(
    (domain) => getAgentStatus(bundle, domain) === 'completed',
  ).length;
  const findingCount = bundle.agents.reduce((total, agent) => total + agent.finding_ids.length, 0);

  return (
    <Box
      component="section"
      aria-label="Specialist status"
      sx={{
        display: 'grid',
        gridTemplateColumns: { xs: '1fr', lg: 'minmax(190px, 0.8fr) minmax(0, 4fr)' },
        overflow: 'hidden',
        borderRadius: c.radius.md,
        bgcolor: c.bg.surface,
        border: `1px solid ${c.border.subtle}`,
      }}
    >
      <Stack
        justifyContent="center"
        sx={{
          minWidth: 0,
          px: 1.5,
          py: 1.1,
          bgcolor: c.bg.secondary,
          borderBottom: { xs: `1px solid ${c.border.subtle}`, lg: 0 },
          borderRight: { xs: 0, lg: `1px solid ${c.border.subtle}` },
        }}
      >
        <Typography sx={{ color: c.text.primary, fontSize: 12.5, fontWeight: 780 }}>
          Specialist review
        </Typography>
        <Typography sx={{ color: c.text.tertiary, fontSize: 11, mt: 0.1 }}>
          {completedCount} of {DOMAIN_ORDER.length} reviewed · {findingCount}{' '}
          {findingCount === 1 ? 'finding' : 'findings'}
        </Typography>
      </Stack>

      <Box
        sx={{
          display: 'grid',
          gridTemplateColumns: {
            xs: '1fr',
            sm: 'repeat(2, minmax(0, 1fr))',
            lg: 'repeat(4, minmax(0, 1fr))',
          },
        }}
      >
        {DOMAIN_ORDER.map((domain, index) => {
          const status = getAgentStatus(bundle, domain);
          const agent = bundle.agents.find((item) => item.domain === domain);
          const domainFindingCount = agent?.finding_ids.length ?? 0;
          return (
            <Stack
              key={domain}
              direction="row"
              alignItems="center"
              justifyContent="space-between"
              gap={1}
              sx={{
                minWidth: 0,
                px: 1.3,
                py: 1,
                borderTop: {
                  xs: index === 0 ? 0 : `1px solid ${c.border.subtle}`,
                  sm: index < 2 ? 0 : `1px solid ${c.border.subtle}`,
                  lg: 0,
                },
                borderLeft: {
                  xs: 0,
                  sm: index % 2 === 0 ? 0 : `1px solid ${c.border.subtle}`,
                  lg: index === 0 ? 0 : `1px solid ${c.border.subtle}`,
                },
              }}
            >
              <Box minWidth={0}>
                <Typography sx={{ fontSize: 12, fontWeight: 740, lineHeight: 1.25 }}>
                  {DOMAIN_LABELS[domain]}
                </Typography>
                <Typography sx={{ color: c.text.tertiary, fontSize: 10.5, mt: 0.15 }}>
                  {domainFindingCount} {domainFindingCount === 1 ? 'finding' : 'findings'}
                </Typography>
              </Box>
              <StatusPill status={status} small />
            </Stack>
          );
        })}
      </Box>
    </Box>
  );
}
