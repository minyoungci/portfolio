import { profile } from '@/data/profile'
import { timeline } from '@/data/timeline'
import type { TimelineKind } from '@/types'
import { ButtonLink } from '@/components/Button'
import SectionHeading from '@/components/SectionHeading'

export const KIND_ORDER: TimelineKind[] = ['career', 'education', 'grant', 'award', 'scholarship', 'activity']
export const KIND_LABEL: Record<TimelineKind, string> = {
  career: 'Career',
  education: 'Education',
  grant: 'Grants',
  award: 'Awards',
  scholarship: 'Scholarships',
  activity: 'Activities',
}

export function groupTimeline() {
  return KIND_ORDER.map((kind) => ({
    kind,
    items: timeline.filter((entry) => entry.kind === kind),
  })).filter((group) => group.items.length > 0)
}

/** 타임라인 한 그룹: 연도 좌, 내용 우. */
export function TimelineGroup({ kind, items }: ReturnType<typeof groupTimeline>[number]) {
  return (
    <div className="timeline-group">
      <h3 className="kicker">{KIND_LABEL[kind]}</h3>
      <dl>
        {items.map((entry, i) => (
          <div key={i} className="timeline-row">
            <dt>{entry.year}</dt>
            <dd>
              <p className="timeline-title">{entry.title}</p>
              {entry.org && <p className="timeline-org">{entry.org}</p>}
              {entry.description && <p className="timeline-desc">{entry.description}</p>}
            </dd>
          </div>
        ))}
      </dl>
    </div>
  )
}

export default function AboutSection({ no }: { no: number }) {
  const groups = groupTimeline()

  return (
    <section id="about" className="home-section site-container" aria-labelledby="about-title">
      <SectionHeading no={no} id="about-title" title="About" description="연구와 코드 사이에서, 쓸모 있는 가능성을 찾습니다." />
      <div className="about-grid">
        <div className="about-bio" data-reveal>
          <p className="about-statement">Research into reality.<br /><em>Code in the open.</em></p>
          <div className="about-paragraphs">
            {profile.bio.map((paragraph, i) => <p key={i}>{paragraph}</p>)}
          </div>
          <ButtonLink href="/about" className="mt-8">Full profile <span aria-hidden="true">↗</span></ButtonLink>
        </div>
        {groups.length > 0 && (
          <div className="about-timeline" data-reveal>
            {groups.map((group) => <TimelineGroup key={group.kind} {...group} />)}
          </div>
        )}
      </div>
    </section>
  )
}
