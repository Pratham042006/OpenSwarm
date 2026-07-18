import BoltRounded from '@mui/icons-material/BoltRounded';
import LockRounded from '@mui/icons-material/LockRounded';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import Chip from '@mui/material/Chip';
import FormControlLabel from '@mui/material/FormControlLabel';
import Radio from '@mui/material/Radio';
import RadioGroup from '@mui/material/RadioGroup';
import Stack from '@mui/material/Stack';
import Switch from '@mui/material/Switch';
import Typography from '@mui/material/Typography';
import { useEffect, useMemo, useState } from 'react';
import { useClaudeTokens } from '@/shared/styles/ThemeContext';
import type { PriorityLock } from '../types';
import Panel from './Panel';

interface PriorityLocksProps {
  busy: boolean;
  value: PriorityLock[];
  onApply: (locks: PriorityLock[]) => void;
}

type LaunchChoice = 'flexible' | 'production' | 'pilot';

export default function PriorityLocks({ busy, value, onApply }: PriorityLocksProps) {
  const c = useClaudeTokens();
  const [launch, setLaunch] = useState<LaunchChoice>('flexible');
  const [sla, setSla] = useState(false);
  const [euOnly, setEuOnly] = useState(false);
  const [zeroFee, setZeroFee] = useState(false);
  const [lowBudget, setLowBudget] = useState(false);

  useEffect(() => {
    const launchLock = value.find((lock) => lock.term_id === 'term_launch');
    const launchValue = launchLock?.required_value;
    const launchMode =
      launchValue && typeof launchValue === 'object' && 'mode' in launchValue
        ? (launchValue as { mode?: unknown }).mode
        : null;
    setLaunch(launchMode === 'production' || launchMode === 'pilot' ? launchMode : 'flexible');
    setSla(value.some((lock) => lock.term_id === 'term_sla' && lock.required_value === 9999));
    setEuOnly(
      value.some(
        (lock) =>
          lock.term_id === 'term_residency' &&
          (lock.required_value === 'EU-only' || lock.required_value === 'EU_ONLY'),
      ),
    );
    const feeLock = value.find((lock) => lock.term_id === 'term_fee');
    const feeValue = feeLock?.required_value;
    const feeObject = feeValue && typeof feeValue === 'object' ? (feeValue as Record<string, unknown>) : null;
    setLowBudget(feeObject?.pilot_budget === 7000);
    setZeroFee(feeValue === 0 || feeObject?.customer_fee === 0);
  }, [value]);

  const locks = useMemo<PriorityLock[]>(() => {
    const next: PriorityLock[] = [];
    if (launch !== 'flexible') {
      next.push({
        term_id: 'term_launch',
        mode: 'hard',
        required_value: { mode: launch, date: '2026-09-01' },
      });
    }
    if (sla) next.push({ term_id: 'term_sla', mode: 'hard', required_value: 9999 });
    if (euOnly) next.push({ term_id: 'term_residency', mode: 'hard', required_value: 'EU-only' });
    if (zeroFee && !lowBudget) next.push({ term_id: 'term_fee', mode: 'hard', required_value: 0 });
    if (lowBudget) {
      next.push({
        term_id: 'term_fee',
        mode: zeroFee ? 'hard' : 'prefer',
        required_value: { customer_fee: 0, pilot_budget: 7000 },
      });
    }
    return next;
  }, [euOnly, launch, lowBudget, sla, zeroFee]);

  return (
    <Panel
      eyebrow="Your priorities"
      title="What cannot move?"
      action={<Chip icon={<LockRounded />} size="small" label={`${locks.length} active`} variant="outlined" />}
      compact
    >
      <Typography sx={{ color: c.text.secondary, fontSize: 13.5, lineHeight: 1.5, mb: 1.5 }}>
        Choose the promises you must preserve. Only offers that honor them will remain.
      </Typography>
      <Box component="fieldset" disabled={busy} sx={{ p: 0, m: 0, border: 0, minWidth: 0 }}>
        <Typography component="legend" sx={{ mb: 0.5, color: c.text.tertiary, fontSize: 12, fontWeight: 650 }}>
          September 1 launch
        </Typography>
        <RadioGroup
          row
          value={launch}
          onChange={(event) => setLaunch(event.target.value as LaunchChoice)}
          aria-label="September 1 launch priority"
          sx={{ flexDirection: { xs: 'column', sm: 'row' }, columnGap: 1, mb: 1 }}
        >
          <FormControlLabel
            value="flexible"
            control={<Radio size="small" />}
            label="Flexible"
            sx={{ mr: 1, '& .MuiFormControlLabel-label': { fontSize: 13 } }}
          />
          <FormControlLabel
            value="production"
            control={<Radio size="small" />}
            label="Production"
            sx={{ mr: 1, '& .MuiFormControlLabel-label': { fontSize: 13 } }}
          />
          <FormControlLabel
            value="pilot"
            control={<Radio size="small" />}
            label="Capped pilot"
            sx={{ mr: 0, '& .MuiFormControlLabel-label': { fontSize: 13 } }}
          />
        </RadioGroup>
      </Box>
      <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', sm: '1fr 1fr' }, columnGap: 1.5 }}>
        <FormControlLabel
          control={<Switch size="small" checked={sla} disabled={busy} onChange={(_, checked) => setSla(checked)} />}
          label="99.99% production SLA"
          sx={{ '& .MuiFormControlLabel-label': { fontSize: 13 } }}
        />
        <FormControlLabel
          control={<Switch size="small" checked={euOnly} disabled={busy} onChange={(_, checked) => setEuOnly(checked)} />}
          label="EU-only processing"
          sx={{ '& .MuiFormControlLabel-label': { fontSize: 13 } }}
        />
        <FormControlLabel
          control={<Switch size="small" checked={zeroFee} disabled={busy} onChange={(_, checked) => setZeroFee(checked)} />}
          label="Zero customer fee"
          sx={{ '& .MuiFormControlLabel-label': { fontSize: 13 } }}
        />
        <FormControlLabel
          control={<Switch size="small" checked={lowBudget} disabled={busy} onChange={(_, checked) => setLowBudget(checked)} />}
          label="$7,000 pilot budget"
          sx={{ '& .MuiFormControlLabel-label': { fontSize: 13 } }}
        />
      </Box>
      <Stack direction="row" justifyContent="flex-end" mt={1.25}>
        <Button
          variant="contained"
          size="small"
          startIcon={<BoltRounded />}
          disabled={busy}
          onClick={() => onApply(locks)}
          sx={{ bgcolor: c.accent.primary, '&:hover': { bgcolor: c.accent.hover } }}
        >
          {busy ? 'Updating…' : 'Update supported options'}
        </Button>
      </Stack>
    </Panel>
  );
}
