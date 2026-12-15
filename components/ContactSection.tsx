import Link from 'next/link'
import { profile } from '@/data/profile'
import CopyButton from '@/components/CopyButton'
import { ButtonLink } from '@/components/Button'

export default function ContactSection({ no }: { no: number }) {
  const title = profile.contactTitle ?? 'Say hello'
  return (
    <section id="contact" className="contact site-container" aria-labelledby="contact-title">
      <p className="section-no" aria-hidden="true">{String(no).padStart(2, '0')}</p>
      <h2 id="contact-title" className="contact-title" data-reveal>
        <a href={`mailto:${profile.email}`}>{title}<span className="hero-dot" aria-hidden="true">.</span></a>
      </h2>
      {profile.contactLine && <p className="contact-line" lang="en">{profile.contactLine}</p>}
      <div className="contact-actions">
        <ButtonLink href={`mailto:${profile.email}`} variant="solid">{profile.email} <span aria-hidden="true">↗</span></ButtonLink>
        <CopyButton text={profile.email} label="Copy email" copiedLabel="Copied ✓" />
      </div>

      <footer className="site-footer">
        <p>© {new Date().getFullYear()} {profile.name}</p>
        <ul>
          {profile.links.filter((link) => !link.href.startsWith('mailto')).map((link) => (
            <li key={link.label}>
              <a href={link.href} target="_blank" rel="noopener noreferrer">{link.label} <span aria-hidden="true">↗</span></a>
            </li>
          ))}
          <li><Link href="/lab">Lab</Link></li>
          {/* Full reload on purpose: the opening is decided by the inline script in <head>. */}
          {/* eslint-disable-next-line @next/next/no-html-link-for-pages */}
          <li><a href="/?opening">Replay opening</a></li>
        </ul>
      </footer>
    </section>
  )
}
