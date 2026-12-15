'use client'

import { useEffect, useRef, useState } from 'react'
import Link from 'next/link'
import { usePathname } from 'next/navigation'
import type { HomeSection } from '@/lib/sections'
import { profile } from '@/data/profile'
import { cn } from '@/lib/utils'

interface NavigationProps {
  sections: HomeSection[]
}

/** Slim top bar. Transparent over the hero, a dark glass strip once the page scrolls. */
export default function Navigation({ sections }: NavigationProps) {
  const pathname = usePathname()
  const isHome = pathname === '/'
  const [activeId, setActiveId] = useState<string | null>(null)
  const [scrolled, setScrolled] = useState(false)
  const [menuOpen, setMenuOpen] = useState(false)
  const menuButton = useRef<HTMLButtonElement>(null)
  const shownActive = isHome ? activeId : null
  const links = sections.filter((s) => s.id !== 'contact')

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 24)
    onScroll()
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  useEffect(() => {
    if (!menuOpen) return
    const onKey = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setMenuOpen(false)
        menuButton.current?.focus()
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [menuOpen])

  useEffect(() => {
    if (!isHome) return
    const options: IntersectionObserverInit = { rootMargin: '-40% 0px -50% 0px', threshold: 0 }
    const observers: IntersectionObserver[] = []
    const watch = (id: string, value: string | null) => {
      const el = document.getElementById(id)
      if (!el) return
      const observer = new IntersectionObserver(([entry]) => { if (entry.isIntersecting) setActiveId(value) }, options)
      observer.observe(el)
      observers.push(observer)
    }
    watch('hero', null)
    sections.forEach(({ id }) => watch(id, id))
    return () => observers.forEach((o) => o.disconnect())
  }, [isHome, sections])

  return (
    <header className={cn('site-header', (scrolled || !isHome) && 'is-scrolled', menuOpen && 'is-open')}>
      <div className="site-header-inner site-container">
        <Link href="/" className="brand" onClick={() => setMenuOpen(false)} aria-label={`${profile.name} — Home`}>
          {profile.name}<span className="hero-dot" aria-hidden="true">.</span>
        </Link>
        <button ref={menuButton} type="button" className="menu-button" aria-expanded={menuOpen} aria-controls="primary-navigation" onClick={() => setMenuOpen(!menuOpen)}>
          {menuOpen ? 'Close' : 'Menu'}
        </button>
        <nav id="primary-navigation" aria-label="Primary" className="nav">
          {links.map(({ id, label }) => (
            <Link key={id} href={`/#${id}`} aria-current={shownActive === id ? 'location' : undefined}
              onClick={() => setMenuOpen(false)} className={cn('nav-link', shownActive === id && 'is-active')}>
              {label}
            </Link>
          ))}
          <Link href="/#contact" onClick={() => setMenuOpen(false)} className="nav-cta">Contact</Link>
        </nav>
      </div>
    </header>
  )
}
