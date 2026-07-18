import { useEffect, useState } from 'react';
import CloseRounded from '@mui/icons-material/CloseRounded';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import Drawer from '@mui/material/Drawer';
import IconButton from '@mui/material/IconButton';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import { useClaudeTokens } from '@/shared/styles/ThemeContext';
import type { Evidence } from '../types';

interface EvidenceDrawerProps {
  evidence: Evidence | null;
  onClose: () => void;
}

type CopyState = 'idle' | 'copied' | 'failed';

function displayName(value: string) {
  return value
    .replaceAll('_', ' ')
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

function shortDigest(digest: string) {
  return `${digest.slice(0, 10)}…${digest.slice(-8)}`;
}

export default function EvidenceDrawer({ evidence, onClose }: EvidenceDrawerProps) {
  const c = useClaudeTokens();
  const [copyState, setCopyState] = useState<CopyState>('idle');

  useEffect(() => {
    setCopyState('idle');
  }, [evidence]);

  const copyDigest = async () => {
    if (!evidence || !navigator.clipboard) {
      setCopyState('failed');
      return;
    }
    try {
      await navigator.clipboard.writeText(evidence.artifact_digest);
      setCopyState('copied');
    } catch {
      setCopyState('failed');
    }
  };
  return (
    <Drawer
      anchor="right"
      open={Boolean(evidence)}
      onClose={onClose}
      PaperProps={{
        role: 'dialog',
        'aria-modal': true,
        'aria-labelledby': 'evidence-dialog-title',
        'aria-describedby': 'evidence-dialog-description',
        sx: { width: { xs: '94vw', sm: 520 }, bgcolor: c.bg.page },
      }}
    >
      {evidence && (
        <Box sx={{ p: 3 }}>
          <Stack direction="row" alignItems="flex-start" justifyContent="space-between" gap={2}>
            <Box>
              <Typography
                sx={{ color: c.accent.primary, fontSize: 13, fontWeight: 750 }}
              >
                Source evidence
              </Typography>
              <Typography
                id="evidence-dialog-title"
                component="h2"
                sx={{ mt: 0.35, fontSize: 22, fontWeight: 780, overflowWrap: 'anywhere' }}
              >
                {displayName(evidence.artifact_id)}
              </Typography>
              <Typography
                id="evidence-dialog-description"
                sx={{ color: c.text.tertiary, fontSize: 13.5, lineHeight: 1.5, mt: 0.3 }}
              >
                Verified wording from the source material.
              </Typography>
            </Box>
            <IconButton onClick={onClose} aria-label="Close evidence drawer">
              <CloseRounded />
            </IconButton>
          </Stack>

          <Box
            component="blockquote"
            sx={{
              m: 0,
              mt: 3,
              p: 2.25,
              borderRadius: c.radius.lg,
              borderLeft: `4px solid ${c.accent.primary}`,
              bgcolor: c.bg.surface,
              fontSize: 15,
              lineHeight: 1.65,
              overflowWrap: 'anywhere',
            }}
          >
            “{evidence.excerpt}”
          </Box>

          <Typography sx={{ mt: 3, color: c.text.secondary, fontSize: 13.5, fontWeight: 700 }}>
            Document fingerprint
          </Typography>
          <Typography
            title={evidence.artifact_digest}
            sx={{
              mt: 0.35,
              color: c.text.tertiary,
              fontFamily: c.font.mono,
              fontSize: 13,
              lineHeight: 1.5,
              overflowWrap: 'anywhere',
            }}
          >
            SHA-256 · {shortDigest(evidence.artifact_digest)}
          </Typography>
          <Button
            onClick={() => void copyDigest()}
            sx={{ mt: 0.8, px: 0, minWidth: 0, color: c.text.secondary, fontSize: 13.5 }}
          >
            {copyState === 'copied' ? 'Copied' : 'Copy fingerprint'}
          </Button>
          <Typography
            role="status"
            aria-live="polite"
            sx={{ minHeight: 20, color: copyState === 'failed' ? c.status.error : c.status.success, fontSize: 13 }}
          >
            {copyState === 'copied'
              ? 'Fingerprint copied.'
              : copyState === 'failed'
                ? 'Could not copy. You can select it in Technical details.'
                : ''}
          </Typography>

          <Box
            component="details"
            sx={{
              mt: 2,
              color: c.text.tertiary,
              '& summary': { cursor: 'pointer', fontSize: 13.5, fontWeight: 650 },
            }}
          >
            <Box component="summary">Technical details</Box>
            <Stack gap={0.7} mt={1}>
              <Typography sx={{ fontSize: 13, overflowWrap: 'anywhere' }}>
                Artifact: {evidence.artifact_id}
              </Typography>
              <Typography sx={{ fontSize: 13, overflowWrap: 'anywhere' }}>
                Location: {evidence.locator}
              </Typography>
              <Typography
                sx={{ fontFamily: c.font.mono, fontSize: 13, lineHeight: 1.55, overflowWrap: 'anywhere' }}
              >
                SHA-256: {evidence.artifact_digest}
              </Typography>
            </Stack>
          </Box>
        </Box>
      )}
    </Drawer>
  );
}
