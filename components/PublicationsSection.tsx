import Link from 'next/link'
import type { Award, Paper } from '@/types'
import SectionHeading from '@/components/SectionHeading'

interface Props {
  no: number
  papers: Paper[]
  awards: Award[]
}

export const PAPER_ROLE: Record<string, string> = {
  first: '제1저자',
  'co-first': '공동제1저자',
  contributing: '공저자',
}

/**
 * Awards on top (each with its metrics), then papers as a plain publication list, grouped by
 * status and sorted newest first. Every paper links to its /papers/[slug] page.
 */
export default function PublicationsSection({ no, papers, awards }: Props) {
  if (papers.length === 0 && awards.length === 0) return null

  const byYear = (a: Paper, b: Paper) => b.year - a.year
  const published = papers.filter((p) => (p.status ?? 'published') === 'published').sort(byYear)
  const preprints = papers.filter((p) => p.status === 'preprint').sort(byYear)
  const underReview = papers.filter((p) => p.status === 'under-review').sort(byYear)
  // 게재분 안에서만 센다. 심사 중 원고까지 합치면 "제1저자 N편"이 게재 실적처럼 읽힌다.
  const lead = published.filter((p) => p.role === 'first' || p.role === 'co-first').length

  const counts = [
    published.length > 0 &&
      (lead > 0 ? `게재 ${published.length}편 (제1·공동제1저자 ${lead}편)` : `게재 ${published.length}편`),
    underReview.length > 0 && `심사 중 ${underReview.length}편`,
    preprints.length > 0 && `프리프린트 ${preprints.length}편`,
    awards.length > 0 && `수상 ${awards.length}건`,
  ].filter((v): v is string => Boolean(v))

  const groups = [
    { label: 'Published', items: published },
    { label: 'Under review', items: underReview },
    { label: 'Preprints', items: preprints },
  ].filter((g) => g.items.length > 0)

  return (
    <section id="publications" className="home-section site-container" aria-labelledby="publications-title">
      <SectionHeading no={no} id="publications-title" title="Publications & Awards" description={counts.join(' · ')} />

      {awards.map((award) => (
        <article key={award.id} className="award" data-reveal>
          <div className="award-copy">
            <p className="award-badge"><span>{award.prize}</span><span>{award.year}</span></p>
            <h3 className="award-title">{award.title}</h3>
            {award.titleEn && <p className="award-title-en">{award.titleEn}</p>}
            <dl className="award-facts">
              <div><dt>대회</dt><dd>{award.event}</dd></div>
              {award.organizer && <div><dt>주최·주관</dt><dd>{award.organizer}</dd></div>}
              {award.team && <div><dt>팀</dt><dd>{award.team}</dd></div>}
              {award.role && <div><dt>역할</dt><dd>{award.role}</dd></div>}
            </dl>
            {award.description && <p className="award-desc">{award.description}</p>}
          </div>
          {award.metrics && award.metrics.length > 0 && (
            <dl className="award-metrics">
              {award.metrics.map((m) => (
                <div key={m.label}>
                  <dt>{m.label}</dt>
                  <dd className="award-metric-value">{m.value}</dd>
                  {m.note && <dd className="award-metric-note">{m.note}</dd>}
                </div>
              ))}
            </dl>
          )}
        </article>
      ))}

      {groups.map((group) => (
        <div key={group.label} className="pub-group">
          <h3 className="pub-group-label">{group.label} <span>{String(group.items.length).padStart(2, '0')}</span></h3>
          <ol className="pub-list">
            {group.items.map((paper) => (
              <li key={paper.slug} data-reveal>
                <Link href={`/papers/${paper.slug}`} className="pub-row">
                  <span className="pub-year">{paper.year}</span>
                  <span className="pub-main">
                    <span className="pub-title">{paper.title}</span>
                    {paper.titleKo && <span className="pub-title-ko">{paper.titleKo}</span>}
                    <span className="pub-venue">
                      {[paper.authors, [paper.journal, paper.note].filter(Boolean).join(', ')].filter(Boolean).join(' — ')}
                    </span>
                  </span>
                  {paper.role && (
                    <span className={`pub-role${paper.role === 'contributing' ? '' : ' is-lead'}`}>{PAPER_ROLE[paper.role] ?? paper.role}</span>
                  )}
                </Link>
              </li>
            ))}
          </ol>
        </div>
      ))}
    </section>
  )
}
