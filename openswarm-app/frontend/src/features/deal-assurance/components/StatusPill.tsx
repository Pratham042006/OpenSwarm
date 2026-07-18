import AutorenewRounded from '@mui/icons-material/AutorenewRounded';
import BlockRounded from '@mui/icons-material/BlockRounded';
import CheckCircleRounded from '@mui/icons-material/CheckCircleRounded';
import ErrorOutlineRounded from '@mui/icons-material/ErrorOutlineRounded';
import HelpOutlineRounded from '@mui/icons-material/HelpOutlineRounded';
import HourglassEmptyRounded from '@mui/icons-material/HourglassEmptyRounded';
import RemoveCircleOutlineRounded from '@mui/icons-material/RemoveCircleOutlineRounded';
import WarningAmberRounded from '@mui/icons-material/WarningAmberRounded';
import Box from '@mui/material/Box';
import type { SvgIconProps } from '@mui/material/SvgIcon';
import type { ComponentType } from 'react';
import { useClaudeTokens } from '@/shared/styles/ThemeContext';
import type { VisualStatus } from '../types';

interface StatusPillProps {
  status: VisualStatus;
  label?: string;
  small?: boolean;
}

const LABELS: Record<VisualStatus, string> = {
  pass: 'Supported',
  conditional: 'Needs changes',
  block: 'Not supportable',
  unknown: 'Not confirmed',
  queued: 'Waiting',
  running: 'Reviewing',
  completed: 'Reviewed',
  failed: 'Review failed',
  outside_scope: 'Not reviewed',
  error: 'Review issue',
};

const LABEL_ALIASES: Record<string, string> = {
  approved: 'Approved',
  pending: 'Awaiting approval',
  rejected: 'Rejected',
  passed: 'Verified',
  failed: 'Check failed',
  'not run': 'Not checked',
};

const ICONS: Record<VisualStatus, ComponentType<SvgIconProps>> = {
  pass: CheckCircleRounded,
  completed: CheckCircleRounded,
  conditional: WarningAmberRounded,
  block: BlockRounded,
  unknown: HelpOutlineRounded,
  queued: HourglassEmptyRounded,
  running: AutorenewRounded,
  failed: ErrorOutlineRounded,
  outside_scope: RemoveCircleOutlineRounded,
  error: ErrorOutlineRounded,
};

export default function StatusPill({ status, label, small = false }: StatusPillProps) {
  const c = useClaudeTokens();
  const Icon = ICONS[status];
  const isPositive = status === 'pass';
  const isNegative = status === 'block' || status === 'failed' || status === 'error';
  const foreground = isPositive
    ? c.status.success
    : isNegative
      ? c.status.error
      : status === 'conditional' || status === 'running'
        ? c.accent.primary
        : c.text.tertiary;
  const background = isPositive
    ? c.status.successBg
    : isNegative
      ? c.status.errorBg
      : c.bg.secondary;
  const normalizedLabel = label?.trim().toLowerCase().replaceAll('_', ' ');
  const displayLabel = normalizedLabel
    ? (LABEL_ALIASES[normalizedLabel] ?? label)
    : LABELS[status];

  return (
    <Box
      component="span"
      sx={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: 0.55,
        width: 'fit-content',
        maxWidth: '100%',
        px: small ? 0.75 : 1,
        py: small ? 0.35 : 0.5,
        borderRadius: c.radius.full,
        color: foreground,
        bgcolor: background,
        border: `1px solid ${foreground}30`,
        fontSize: small ? 10.5 : 11.5,
        lineHeight: 1.1,
        fontWeight: 750,
        whiteSpace: 'nowrap',
      }}
    >
      <Icon sx={{ fontSize: small ? 13 : 15 }} aria-hidden="true" />
      {displayLabel}
    </Box>
  );
}
