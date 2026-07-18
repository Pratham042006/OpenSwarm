import ArrowOutwardRounded from '@mui/icons-material/ArrowOutwardRounded';
import ExpandMoreRounded from '@mui/icons-material/ExpandMoreRounded';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import ButtonBase from '@mui/material/ButtonBase';
import Collapse from '@mui/material/Collapse';
import Table from '@mui/material/Table';
import TableBody from '@mui/material/TableBody';
import TableCell from '@mui/material/TableCell';
import TableContainer from '@mui/material/TableContainer';
import TableHead from '@mui/material/TableHead';
import TableRow from '@mui/material/TableRow';
import Typography from '@mui/material/Typography';
import { useState } from 'react';
import { useClaudeTokens } from '@/shared/styles/ThemeContext';
import {
  DOMAIN_LABELS,
  DOMAIN_ORDER,
  formatTermValue,
  getFinding,
  termKindLabel,
} from '../selectors';
import type { Evidence, Finding, RunBundle } from '../types';
import Panel from './Panel';
import StatusPill from './StatusPill';

interface TermMatrixProps {
  bundle: RunBundle;
  onEvidence: (evidence: Evidence) => void;
}

export default function TermMatrix({ bundle, onEvidence }: TermMatrixProps) {
  const c = useClaudeTokens();
  const [expanded, setExpanded] = useState(false);
  const keyFindings = bundle.findings
    .filter((finding) => finding.verdict === 'block')
    .slice(0, 3);

  const domainFor = (finding: Finding) => {
    const domain = bundle.agents.find((agent) => agent.agent_id === finding.agent_id)?.domain;
    return domain ? DOMAIN_LABELS[domain] : 'Specialist review';
  };

  return (
    <Panel
      eyebrow="Evidence review"
      title="Why the original offer fails"
      action={
        <Button
          size="small"
          endIcon={
            <ExpandMoreRounded
              sx={{ transform: expanded ? 'rotate(180deg)' : 'none', transition: 'transform 180ms ease' }}
            />
          }
          aria-expanded={expanded}
          onClick={() => setExpanded((value) => !value)}
        >
          {expanded ? 'Hide full review' : 'Show full review'}
        </Button>
      }
      compact
    >
      <Box
        component="ul"
        sx={{
          display: 'grid',
          gridTemplateColumns: { xs: '1fr', md: 'repeat(3, minmax(0, 1fr))' },
          gap: 1,
          p: 0,
          m: 0,
          listStyle: 'none',
        }}
      >
        {keyFindings.map((finding) => {
          const evidence = finding.evidence[0];
          const content = (
            <>
              <Typography sx={{ color: c.text.tertiary, fontSize: 12, fontWeight: 600 }}>
                {domainFor(finding)}
              </Typography>
              <Typography sx={{ mt: 0.65, fontSize: 13.5, lineHeight: 1.5, fontWeight: 600 }}>
                {finding.summary}
              </Typography>
              {evidence && (
                <Typography sx={{ mt: 1.15, color: c.accent.primary, fontSize: 12.5, fontWeight: 650 }}>
                  View exact source <ArrowOutwardRounded aria-hidden="true" sx={{ ml: 0.25, fontSize: 14, verticalAlign: '-2px' }} />
                </Typography>
              )}
            </>
          );
          return (
            <Box component="li" key={finding.finding_id}>
              {evidence ? (
                <ButtonBase
                  onClick={() => onEvidence(evidence)}
                  aria-label={`${finding.summary}. View exact source evidence.`}
                  sx={{
                    display: 'block',
                    width: '100%',
                    height: '100%',
                    p: 1.6,
                    textAlign: 'left',
                    borderRadius: 1.75,
                    border: `1px solid ${c.border.subtle}`,
                    bgcolor: c.bg.elevated,
                    '&:hover': { borderColor: c.border.strong },
                  }}
                >
                  {content}
                </ButtonBase>
              ) : (
                <Box sx={{ height: '100%', p: 1.6, borderRadius: 1.75, border: `1px solid ${c.border.subtle}` }}>
                  {content}
                </Box>
              )}
            </Box>
          );
        })}
      </Box>

      <Collapse in={expanded} timeout="auto" unmountOnExit>
        <Box sx={{ mt: 2.25, pt: 2, borderTop: `1px solid ${c.border.subtle}` }}>
          <Typography sx={{ display: { xs: 'block', md: 'none' }, mb: 1, color: c.text.tertiary, fontSize: 12 }}>
            Swipe horizontally to compare every specialist.
          </Typography>
          <TableContainer
            tabIndex={0}
            aria-label="Scrollable specialist review matrix"
            sx={{ maxHeight: 410, outline: 'none', '&:focus-visible': { outline: `2px solid ${c.accent.primary}`, outlineOffset: 2 } }}
          >
            <Table size="small" stickyHeader aria-label="Term by specialist finding matrix">
              <TableHead>
                <TableRow>
                  <TableCell sx={{ position: 'sticky', left: 0, zIndex: 4, minWidth: 150, bgcolor: c.bg.surface, pl: 1 }}>
                    Commitment
                  </TableCell>
                  {DOMAIN_ORDER.map((domain) => (
                    <TableCell
                      key={domain}
                      align="center"
                      sx={{ minWidth: 145, bgcolor: c.bg.surface, px: 0.75, fontSize: 12.5, fontWeight: 650 }}
                    >
                      {DOMAIN_LABELS[domain]}
                    </TableCell>
                  ))}
                </TableRow>
              </TableHead>
              <TableBody>
                {bundle.proposal.terms.map((term) => (
                  <TableRow key={term.term_id} hover>
                    <TableCell
                      component="th"
                      scope="row"
                      sx={{ position: 'sticky', left: 0, zIndex: 1, bgcolor: c.bg.surface, pl: 1, py: 1.15 }}
                    >
                      <Typography sx={{ fontSize: 13, fontWeight: 700 }}>{termKindLabel(term)}</Typography>
                      <Typography sx={{ color: c.text.tertiary, fontSize: 12 }}>
                        {formatTermValue(term)}
                      </Typography>
                    </TableCell>
                    {DOMAIN_ORDER.map((domain) => {
                      const agent = bundle.agents.find((item) => item.domain === domain);
                      const assigned = agent?.assigned_term_ids.includes(term.term_id) ?? false;
                      const finding = getFinding(bundle, term.term_id, domain);
                      if (!assigned) {
                        return (
                          <TableCell key={domain} align="center" sx={{ color: c.text.tertiary, fontSize: 16 }} aria-label="Not reviewed by this specialist">
                            —
                          </TableCell>
                        );
                      }
                      if (!finding) {
                        return (
                          <TableCell key={domain} align="center" sx={{ px: 0.6, py: 0.9 }}>
                            <StatusPill status={agent?.status === 'failed' ? 'error' : 'unknown'} small />
                          </TableCell>
                        );
                      }
                      const evidence = finding.evidence[0];
                      return (
                        <TableCell key={domain} align="center" sx={{ px: 0.6, py: 0.9 }}>
                          <ButtonBase
                            disabled={!evidence}
                            onClick={() => evidence && onEvidence(evidence)}
                            aria-label={`${finding.verdict}: ${finding.summary}${evidence ? '. Open evidence.' : ''}`}
                            sx={{
                              display: 'inline-flex',
                              minHeight: 36,
                              alignItems: 'center',
                              gap: 0.3,
                              borderRadius: 1,
                              '&:focus-visible': { outline: `2px solid ${c.accent.primary}`, outlineOffset: 2 },
                            }}
                          >
                            <StatusPill status={finding.verdict} small />
                            {evidence && <ArrowOutwardRounded aria-hidden="true" sx={{ fontSize: 13, color: c.text.tertiary }} />}
                          </ButtonBase>
                        </TableCell>
                      );
                    })}
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </Box>
      </Collapse>

      {(bundle.errors.length > 0 || bundle.unknowns.length > 0) && (
        <Box sx={{ mt: 1.5, p: 1.25, borderRadius: 1.5, bgcolor: c.status.errorBg }}>
          {[...bundle.errors, ...bundle.unknowns].map((issue) => (
            <Typography key={issue.issue_id} sx={{ fontSize: 12.5, color: c.status.error }}>
              {issue.message}
            </Typography>
          ))}
        </Box>
      )}
    </Panel>
  );
}
