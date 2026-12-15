import type { CSSProperties } from 'react'
import { profile } from '@/data/profile'
import { papers } from '@/data/papers'
import { awards } from '@/data/awards'
import { isLead, isPeerReviewed } from '@/lib/papers'
import type { HomeSection } from '@/lib/sections'
import LocalClock from '@/components/LocalClock'

interface HeroProps {
  /** The visible home sections with their item counts, for the index on the right. */
  index: (HomeSection & { count?: number })[]
}

/** "8 papers, 6 lead, award" — the evidence a reviewer looks for first, counted from the data. */
function evidence() {
  // Accepted papers have passed peer review, so they count; preprints and submissions do not.
  const published = papers.filter(isPeerReviewed)
  const lead = published.filter(isLead).length
  const award = awards[0]
  return {
    published: published.length,
    lead,
    // Non-breaking hyphen: a narrow screen must not wrap 'Co-Scientist' after 'Co-'.
    award: award ? `${award.event.split(' — ')[0]} ${award.prize.split(' (')[0]}`.replace(/-/g, '\u2011') : null,
  }
}

/**
 * The first screen. It is also what the monitor shows at the end of the opening, so it is laid
 * out in viewport units and reads the same at 16:9 and 16:10. Who (name, role, credential) comes
 * before what (lede) and proof (evidence), so a reviewer gets the answer in the first lines.
 */
export default function Hero({ index }: HeroProps) {
  const [first, ...rest] = profile.name.split(' ')
  const github = profile.links.find((link) => link.label === 'GitHub')
  const credential = [profile.position, profile.affiliation].filter(Boolean).join(' · ')
  const proof = evidence()

  return (
    <section id="hero" className="hero" aria-labelledby="hero-name">
      <div className="hero-inner site-container">
        <div className="hero-copy">
          <h1 id="hero-name" className="hero-name hero-reveal">
            <span>{first}</span>
            <span>{rest.join(' ')}<span className="hero-dot" aria-hidden="true">.</span></span>
          </h1>
          <div className="hero-who hero-reveal" style={{ '--d': '110ms' } as CSSProperties}>
            <p className="hero-role" lang="en">{profile.tagline}</p>
            {credential && <p className="hero-credential" lang="en">{credential}</p>}
          </div>
          <p className="hero-lede hero-reveal" style={{ '--d': '200ms' } as CSSProperties}>{profile.identity}</p>
          {proof.published > 0 && (
            <a href="#publications" className="hero-evidence hero-reveal" style={{ '--d': '250ms' } as CSSProperties}>
              동료평가 논문 <strong>{proof.published}편</strong>
              {proof.lead > 0 && <> · 제1·공동제1저자 <strong>{proof.lead}편</strong></>}
              {proof.award && <> · <strong>{proof.award}</strong></>}
            </a>
          )}
          <div className="hero-actions hero-reveal" style={{ '--d': '300ms' } as CSSProperties}>
            <a href="#publications" className="btn btn-solid">Publications <span aria-hidden="true">↓</span></a>
            {github && (
              <a href={github.href} target="_blank" rel="noopener noreferrer" className="btn">GitHub <span aria-hidden="true">↗</span></a>
            )}
            <a href={`mailto:${profile.email}`} className="btn btn-quiet">{profile.email}</a>
          </div>
        </div>

        <nav className="hero-index hero-reveal" aria-label="Contents" style={{ '--d': '160ms' } as CSSProperties}>
          <p className="kicker">Index</p>
          <ol>
            {index.map((s, i) => (
              <li key={s.id}>
                <a href={`#${s.id}`}>
                  <span className="hero-index-no">{String(i + 1).padStart(2, '0')}</span>
                  <span className="hero-index-label">{s.label}</span>
                  {s.count !== undefined && <span className="hero-index-count">{String(s.count).padStart(2, '0')}</span>}
                </a>
              </li>
            ))}
          </ol>
          {profile.identityEn && <p className="hero-index-note" lang="en">{profile.identityEn}</p>}
        </nav>
      </div>

      <div className="hero-foot site-container hero-reveal" style={{ '--d': '380ms' } as CSSProperties}>
        <p>{profile.location}</p>
        <LocalClock label="Local time" timeZone="Asia/Seoul" />
      </div>
    </section>
  )
}
