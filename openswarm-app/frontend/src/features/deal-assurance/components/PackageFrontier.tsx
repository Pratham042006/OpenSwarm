import CheckRounded from '@mui/icons-material/CheckRounded';
import Box from '@mui/material/Box';
import ButtonBase from '@mui/material/ButtonBase';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import { useClaudeTokens } from '@/shared/styles/ThemeContext';
import { formatMoney, formatSla, getEligiblePackages } from '../selectors';
import type { PackageOption, RunBundle } from '../types';
import Panel from './Panel';

interface PackageFrontierProps {
  bundle: RunBundle;
  selectedPackageId: string | null;
  onSelect: (packageId: string) => void;
}

function resolution(item: PackageOption, termId: string, fallback: string): string {
  return item.term_resolutions.find((candidate) => candidate.term_id === termId)?.explanation ?? fallback;
}

export default function PackageFrontier({
  bundle,
  selectedPackageId,
  onSelect,
}: PackageFrontierProps) {
  const c = useClaudeTokens();
  const eligible = getEligiblePackages(bundle);
  const ineligibleCount = bundle.packages.length - eligible.length;

  return (
    <Panel
      eyebrow="Supported options"
      title={`${eligible.length} ${eligible.length === 1 ? 'way' : 'ways'} to make this deal work`}
      action={
        ineligibleCount > 0 ? (
          <Typography sx={{ color: c.text.tertiary, fontSize: 12.5 }}>
            {ineligibleCount} ruled out by your priorities
          </Typography>
        ) : undefined
      }
      compact
    >
      {eligible.length === 0 ? (
        <Box
          role="status"
          sx={{
            p: 2.5,
            borderRadius: 2,
            bgcolor: c.status.errorBg,
            color: c.status.error,
          }}
        >
          <Typography sx={{ fontSize: 16, fontWeight: 700 }}>No supported offer meets every must-have</Typography>
          <Typography sx={{ mt: 0.5, fontSize: 13.5, lineHeight: 1.5 }}>
            Relax at least one priority to see an evidence-backed option.
          </Typography>
        </Box>
      ) : (
        <Box
          component="ul"
          sx={{
            display: 'grid',
            gridTemplateColumns: { xs: '1fr', md: `repeat(${Math.min(eligible.length, 3)}, minmax(0, 1fr))` },
            gap: 1.1,
            p: 0,
            m: 0,
            listStyle: 'none',
          }}
        >
          {eligible.map((item) => {
            const selected = selectedPackageId === item.package_id;
            return (
              <Box component="li" key={item.package_id}>
                <ButtonBase
                  onClick={() => onSelect(item.package_id)}
                  aria-pressed={selected}
                  sx={{
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'stretch',
                    width: '100%',
                    height: '100%',
                    minHeight: 286,
                    p: 2,
                    textAlign: 'left',
                    borderRadius: 2,
                    border: `${selected ? 2 : 1}px solid ${selected ? c.accent.primary : c.border.medium}`,
                    bgcolor: selected ? `${c.accent.primary}10` : c.bg.elevated,
                    '&:hover': { borderColor: selected ? c.accent.primary : c.border.strong },
                    '&:focus-visible': { outline: `3px solid ${c.accent.primary}55`, outlineOffset: 2 },
                  }}
                >
                  <Stack direction="row" justifyContent="space-between" gap={1.5} alignItems="flex-start">
                    <Typography sx={{ fontSize: 15.5, lineHeight: 1.3, fontWeight: 700 }}>{item.name}</Typography>
                    {selected && (
                      <Stack direction="row" alignItems="center" gap={0.35} sx={{ color: c.accent.primary, flex: '0 0 auto' }}>
                        <CheckRounded aria-hidden="true" sx={{ fontSize: 17 }} />
                        <Typography sx={{ fontSize: 12, fontWeight: 700 }}>Selected</Typography>
                      </Stack>
                    )}
                  </Stack>
                  <Typography sx={{ color: c.text.secondary, fontSize: 13, lineHeight: 1.5, mt: 0.8 }}>
                    {item.description}
                  </Typography>

                  <Box component="dl" sx={{ m: 0, mt: 1.6, flex: 1 }}>
                    {[
                      ['Launch', resolution(item, 'term_launch', `Production moves ${item.objective_vector.production_delay_days} days`)],
                      ['Uptime', formatSla(item.objective_vector.sla_bps)],
                      ['Residency', resolution(item, 'term_residency', 'As described in the supported package')],
                      ['Customer fee', formatMoney(item.economics.customer_fee)],
                    ].map(([label, value]) => (
                      <Stack
                        component="div"
                        key={label}
                        direction="row"
                        justifyContent="space-between"
                        gap={1.5}
                        sx={{ py: 0.7, borderTop: `1px solid ${c.border.subtle}` }}
                      >
                        <Typography component="dt" sx={{ color: c.text.tertiary, fontSize: 12 }}>
                          {label}
                        </Typography>
                        <Typography component="dd" sx={{ m: 0, maxWidth: '68%', textAlign: 'right', fontSize: 12.5, lineHeight: 1.35, fontWeight: 600 }}>
                          {value}
                        </Typography>
                      </Stack>
                    ))}
                  </Box>
                  <Typography sx={{ pt: 1.1, color: c.text.tertiary, fontSize: 12 }}>
                    Approval: {item.required_approval_roles.join(' + ')}
                  </Typography>
                </ButtonBase>
              </Box>
            );
          })}
        </Box>
      )}
    </Panel>
  );
}
