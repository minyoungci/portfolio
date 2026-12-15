import type { AuthorRole, Paper, PaperStatus } from '@/types'

/** Labels are English site-wide (CLAUDE.md 2-9); the Korean body text stays Korean. */
export const ROLE_LABEL: Record<AuthorRole, string> = {
  first: 'First author',
  'co-first': 'Co-first author',
  contributing: 'Co-author',
}

export const STATUS_LABEL: Record<PaperStatus, string> = {
  published: 'Published',
  preprint: 'Preprint',
  'under-review': 'Under review',
}

/** What the venue row is called for each status: a journal, a preprint server, or where it was sent. */
export const VENUE_LABEL: Record<PaperStatus, string> = {
  published: 'Journal',
  preprint: 'Server',
  'under-review': 'Submitted to',
}

export const isLead = (p: Paper) => p.role === 'first' || p.role === 'co-first'

/** Newest year first; within a year, first/co-first papers before the rest. */
export const byYearThenLead = (a: Paper, b: Paper) => b.year - a.year || Number(isLead(b)) - Number(isLead(a))
