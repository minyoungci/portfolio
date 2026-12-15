import Link from 'next/link'
import type { Paper } from '@/types'
import { ROLE_LABEL } from '@/lib/papers'
import Authors from '@/components/Authors'

/**
 * One publication as a row: year, title (+ Korean title), authors — venue, contribution badge.
 * Used by the home Publications list and the project pages; links to /papers/[slug].
 */
export default function PaperRow({ paper }: { paper: Paper }) {
  return (
    <Link href={`/papers/${paper.slug}`} className="pub-row">
      <span className="pub-year">{paper.year}</span>
      <span className="pub-main">
        <span className="pub-title" lang="en">{paper.title}</span>
        {paper.titleKo && <span className="pub-title-ko">{paper.titleKo}</span>}
        <span className="pub-venue">
          {paper.authors && <><Authors authors={paper.authors} /> — </>}
          {[paper.journal, paper.note].filter(Boolean).join(', ')}
        </span>
      </span>
      {paper.role && (
        <span className={`pub-role${paper.role === 'contributing' ? '' : ' is-lead'}`}>{ROLE_LABEL[paper.role] ?? paper.role}</span>
      )}
    </Link>
  )
}
