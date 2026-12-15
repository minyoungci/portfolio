import type { Award, Paper } from '@/types'
import { byYearThenLead, isLead, isPeerReviewed } from '@/lib/papers'
import SectionHeading from '@/components/SectionHeading'
import PaperRow from '@/components/PaperRow'

interface Props {
  no: number
  papers: Paper[]
  awards: Award[]
}

/**
 * Awards on top (each with its metrics), then papers as a plain publication list, grouped by
 * status and sorted newest first. Every paper links to its /papers/[slug] page.
 */
export default function PublicationsSection({ no, papers, awards }: Props) {
  if (papers.length === 0 && awards.length === 0) return null

  const published = papers.filter((p) => (p.status ?? 'published') === 'published').sort(byYearThenLead)
  const inPress = papers.filter((p) => p.status === 'in-press').sort(byYearThenLead)
  const preprints = papers.filter((p) => p.status === 'preprint').sort(byYearThenLead)
  const underReview = papers.filter((p) => p.status === 'under-review').sort(byYearThenLead)
  // 동료평가를 통과한 논문(게재 + 게재 확정)만 센다. 심사 중 원고까지 합치면 실적이 부풀려 읽힌다.
  const lead = papers.filter(isPeerReviewed).filter(isLead).length

  const counts = [
    published.length > 0 && `게재 ${published.length}편`,
    inPress.length > 0 && `게재 확정 ${inPress.length}편`,
    lead > 0 && `제1·공동제1저자 ${lead}편`,
    underReview.length > 0 && `심사 중 ${underReview.length}편`,
    preprints.length > 0 && `프리프린트 ${preprints.length}편`,
    awards.length > 0 && `수상 ${awards.length}건`,
  ].filter((v): v is string => Boolean(v))

  const groups = [
    { label: 'In press', items: inPress },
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
              <div><dt>Event</dt><dd>{award.event}</dd></div>
              {award.organizer && <div><dt>Organizer</dt><dd>{award.organizer}</dd></div>}
              {award.team && <div><dt>Team</dt><dd>{award.team}</dd></div>}
              {award.role && <div><dt>Role</dt><dd>{award.role}</dd></div>}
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
                <PaperRow paper={paper} />
              </li>
            ))}
          </ol>
        </div>
      ))}
    </section>
  )
}
