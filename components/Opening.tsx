'use client'

import { useCallback, useEffect, useRef, useState } from 'react'
import { OPENING_ASSETS, OPENING_START_TIMEOUT_MS, OPENING_STORAGE_KEY } from '@/lib/opening'

type Phase = 'off' | 'intro' | 'idle' | 'enter' | 'reveal'

/**
 * The night-lab opening. Plays only when the inline boot script set <html data-opening="on">
 * (first visit to "/", desktop-sized screen, motion allowed). The overlay is server-rendered and
 * shown by CSS from the first paint, so nothing flashes; this component drives the clips.
 *
 * intro (auto) → idle (waits for a click, scroll or key) → enter (into the monitor) → reveal (fade
 * onto the real page, whose first screen is what the monitor was showing). Skip ends it at once.
 */
export default function Opening() {
  const [phase, setPhase] = useState<Phase>('off')
  const [clips, setClips] = useState<{ intro: string; enter: string } | null>(null)
  const [introPlayed, setIntroPlayed] = useState(false)
  const introRef = useRef<HTMLVideoElement>(null)
  const enterRef = useRef<HTMLVideoElement>(null)
  const rootRef = useRef<HTMLDivElement>(null)
  const queued = useRef(false)
  const phaseRef = useRef<Phase>('off')
  useEffect(() => { phaseRef.current = phase }, [phase])

  const finish = useCallback((fast = false) => {
    if (phaseRef.current === 'off') return
    try { localStorage.setItem(OPENING_STORAGE_KEY, String(Date.now())) } catch {}
    // A forced replay (/?opening) must not stick: a reload or a shared link would replay it again.
    if (/[?&]opening\b/.test(window.location.search)) {
      window.history.replaceState(window.history.state, '', window.location.pathname + window.location.hash)
    }
    setPhase('reveal')
    // The overlay dissolves (blur + slight zoom) while the hero's own text rises in underneath,
    // so the video's last frame and the live layout never sit on top of each other crisply.
    document.documentElement.setAttribute('data-opening', 'reveal')
    const root = rootRef.current
    if (root) root.style.setProperty('--opening-fade', fast ? '260ms' : '850ms')
    window.setTimeout(() => {
      document.documentElement.removeAttribute('data-opening')
      setPhase('off')
      // The inert effect below only lifts <main> after React re-renders, which is after this
      // callback; an inert element refuses focus, so lift it here before moving focus in.
      const main = document.getElementById('main-content')
      if (main) {
        main.inert = false
        main.focus({ preventScroll: true })
      }
    }, fast ? 280 : 900)
  }, [])

  const playEnter = useCallback(() => {
    const v = enterRef.current
    if (!v) return finish(true)
    setPhase('enter')
    v.currentTime = 0
    v.play().catch(() => finish(true))
  }, [finish])

  // Start: only when the boot script asked for it. Deferred one frame so the still paints first.
  useEffect(() => {
    if (document.documentElement.getAttribute('data-opening') !== 'on') return
    window.scrollTo(0, 0)
    const id = window.requestAnimationFrame(() => {
      const wide = window.innerWidth * Math.min(window.devicePixelRatio || 1, 2) > 1600
      setClips(OPENING_ASSETS.clips[wide ? 1920 : 1280])
      setPhase('intro')
    })
    return () => window.cancelAnimationFrame(id)
  }, [])

  // Intro playback with a start timeout. Autoplay refused (e.g. Low Power Mode) → wait on the
  // still; the visitor's click is a user gesture, so the enter clip can still play.
  useEffect(() => {
    if (phase !== 'intro' || !clips) return
    const v = introRef.current
    if (!v) return
    let started = false
    const onPlaying = () => { started = true; setIntroPlayed(true) }
    v.addEventListener('playing', onPlaying)
    v.play().catch(() => setPhase('idle'))
    const timer = window.setTimeout(() => { if (!started) setPhase('idle') }, OPENING_START_TIMEOUT_MS)
    return () => { v.removeEventListener('playing', onPlaying); window.clearTimeout(timer) }
  }, [phase, clips])

  // Triggers: click, wheel/scroll down, Enter/Space/↓, touch. A trigger during the intro is
  // remembered and the push-in starts as soon as the intro reaches the waiting shot.
  useEffect(() => {
    if (phase !== 'intro' && phase !== 'idle') return
    const go = () => {
      if (phaseRef.current === 'idle') playEnter()
      else queued.current = true
    }
    const onWheel = (e: WheelEvent) => { if (e.deltaY > 8) go() }
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') finish(true)
      else if (['Enter', ' ', 'ArrowDown', 'PageDown'].includes(e.key) && !(e.target instanceof HTMLButtonElement)) { e.preventDefault(); go() }
    }
    const root = rootRef.current
    root?.addEventListener('click', go)
    window.addEventListener('wheel', onWheel, { passive: true })
    window.addEventListener('keydown', onKey)
    window.addEventListener('touchstart', go, { passive: true })
    return () => {
      root?.removeEventListener('click', go)
      window.removeEventListener('wheel', onWheel)
      window.removeEventListener('keydown', onKey)
      window.removeEventListener('touchstart', go)
    }
  }, [phase, playEnter, finish])

  // Keep the page behind out of the tab order while the overlay is up.
  useEffect(() => {
    const main = document.getElementById('main-content')
    const header = document.querySelector<HTMLElement>('.site-header')
    const on = phase !== 'off'
    if (main) main.inert = on
    if (header) header.inert = on
    // Focus the overlay itself, not the Skip button: Enter on a focused Skip would skip instead of entering.
    if (on && !rootRef.current?.contains(document.activeElement)) rootRef.current?.focus({ preventScroll: true })
    return () => { if (main) main.inert = false; if (header) header.inert = false }
  }, [phase])

  const onIntroEnded = () => {
    if (queued.current) playEnter()
    else setPhase('idle')
  }

  return (
    <div ref={rootRef} className="opening" data-phase={phase} data-intro={introPlayed ? 'played' : undefined} aria-label="Opening: the desk in a night lab" role="region" tabIndex={-1}>
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img className="opening-still" src={phase === 'idle' ? OPENING_ASSETS.idle : OPENING_ASSETS.first} alt="" decoding="async" fetchPriority="high" />
      {clips && (
        <>
          <video ref={introRef} className="opening-clip is-intro" src={clips.intro} muted playsInline preload="auto"
            onEnded={onIntroEnded} onError={() => setPhase('idle')} aria-hidden="true" />
          <video ref={enterRef} className="opening-clip is-enter" src={clips.enter} muted playsInline preload="auto"
            onEnded={() => finish()} onError={() => finish(true)} aria-hidden="true" />
        </>
      )}
      <p className="opening-hint" aria-live="polite">{phase === 'idle' ? 'Click, scroll or press Enter to come in' : ''}</p>
      <button type="button" className="opening-skip" onClick={(e) => { e.stopPropagation(); finish(true) }}>
        Skip intro
      </button>
    </div>
  )
}
