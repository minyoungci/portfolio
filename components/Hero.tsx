import type { CSSProperties } from 'react'
import { profile } from '@/data/profile'
import type { HomeSection } from '@/lib/sections'
import LocalClock from '@/components/LocalClock'

interface HeroProps {
  /** The visible home sections with their item counts, for the index on the right. */
  index: (HomeSection & { count?: number })[]
}

/**
 * The first screen. It is also what the monitor shows at the end of the opening, so it is laid
 * out in viewport units and reads the same at 16:9 and 16:10.
 */
export default function Hero({ index }: HeroProps) {
  const [first, ...rest] = profile.name.split(' ')
  const github = profile.links.find((link) => link.label === 'GitHub')

  return (
    <section id="hero" className="hero" aria-labelledby="hero-name">
      <div className="hero-inner site-container">
        <div className="hero-copy">
          <p className="kicker hero-reveal">{profile.tagline.split('/').map((s) => s.trim()).join(' · ')}</p>
          <h1 id="hero-name" className="hero-name hero-reveal" style={{ '--d': '90ms' } as CSSProperties}>
            <span>{first}</span>
            <span>{rest.join(' ')}<span className="hero-dot" aria-hidden="true">.</span></span>
          </h1>
          <p className="hero-lede hero-reveal" style={{ '--d': '200ms' } as CSSProperties}>{profile.identity}</p>
          <div className="hero-actions hero-reveal" style={{ '--d': '290ms' } as CSSProperties}>
            <a href="#projects" className="btn btn-solid">Selected work <span aria-hidden="true">↓</span></a>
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
          {profile.identityEn && <p className="hero-index-note">{profile.identityEn}</p>}
        </nav>
      </div>

      <div className="hero-foot site-container hero-reveal" style={{ '--d': '380ms' } as CSSProperties}>
        <p>{[profile.affiliation, profile.location].filter(Boolean).join(' — ')}</p>
        <LocalClock label="Suwon" timeZone="Asia/Seoul" />
      </div>
    </section>
  )
}
