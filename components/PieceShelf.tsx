'use client'

import { useEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import type { Piece } from '@/types'
import { isVideoSrc } from '@/lib/site'
import SectionHeading from '@/components/SectionHeading'
import CopyButton from '@/components/CopyButton'

interface PieceShelfProps {
  no: number
  pieces: Piece[]
}

const FOCUSABLE =
  'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), video[controls], [tabindex]:not([tabindex="-1"])'

/** Piece 그리드. 타일을 누르면 라이트박스로 원본과 프롬프트를 보여준다. ←/→로 이동, Esc로 닫기. */
export default function PieceShelf({ no, pieces }: PieceShelfProps) {
  const [openIndex, setOpenIndex] = useState<number | null>(null)
  const dialogRef = useRef<HTMLDivElement>(null)
  const open = openIndex === null ? null : pieces[openIndex] ?? null
  const count = pieces.length
  const isOpen = open !== null

  // 열려 있는 동안: 포커스를 다이얼로그 안으로 옮기고 Tab을 가두며, 닫히면 열기 전 요소로 되돌린다.
  // 뒤 페이지 스크롤도 막는다. openIndex가 아니라 isOpen에 묶어 ←/→ 이동 때는 다시 실행되지 않게 한다.
  useEffect(() => {
    if (!isOpen) return
    const opener = document.activeElement instanceof HTMLElement ? document.activeElement : null
    const background = Array.from(document.body.children)
      .filter((element): element is HTMLElement => element instanceof HTMLElement && !element.contains(dialogRef.current))
      .map((element) => ({ element, inert: element.inert }))
    background.forEach(({ element }) => { element.inert = true })
    dialogRef.current?.focus()

    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        setOpenIndex(null)
      } else if (e.key === 'ArrowRight') {
        setOpenIndex((i) => (i === null ? null : (i + 1) % count))
      } else if (e.key === 'ArrowLeft') {
        setOpenIndex((i) => (i === null ? null : (i - 1 + count) % count))
      } else if (e.key === 'Tab') {
        const dialog = dialogRef.current
        if (!dialog) return
        const focusable = Array.from(dialog.querySelectorAll<HTMLElement>(FOCUSABLE))
        if (focusable.length === 0) {
          e.preventDefault()
          dialog.focus()
          return
        }
        const first = focusable[0]
        const last = focusable[focusable.length - 1]
        const active = document.activeElement
        const inside = active instanceof Node && dialog.contains(active)
        if (e.shiftKey && (active === first || active === dialog || !inside)) {
          e.preventDefault()
          last.focus()
        } else if (!e.shiftKey && (active === last || !inside)) {
          e.preventDefault()
          first.focus()
        }
      }
    }
    window.addEventListener('keydown', onKey)
    const previousOverflow = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    return () => {
      window.removeEventListener('keydown', onKey)
      document.body.style.overflow = previousOverflow
      background.forEach(({ element, inert }) => { element.inert = inert })
      if (opener && opener.isConnected) opener.focus()
    }
  }, [isOpen, count])

  return (
    <>
      <section id="piece" className="home-section site-container" aria-labelledby="piece-title">
        <SectionHeading no={no} id="piece-title" title="Piece" count={count}
          description="AI 생성 이미지와 영상. 누르면 프롬프트를 볼 수 있습니다." />
        <ul className="piece-grid">
          {pieces.map((piece, i) => (
            <li key={piece.id} data-reveal>
              <button type="button" className="piece-tile" onClick={() => setOpenIndex(i)}
                aria-label={`${piece.title ?? 'Untitled'} — 프롬프트 보기`}>
                <span className="piece-media">
                  {isVideoSrc(piece.image) ? (
                    <video src={piece.image} muted loop playsInline autoPlay preload="metadata" aria-hidden="true" />
                  ) : (
                    /* eslint-disable-next-line @next/next/no-img-element */
                    <img src={piece.image} alt="" loading="lazy" decoding="async" />
                  )}
                </span>
                <span className="piece-caption">
                  <span>{piece.title ?? 'Untitled'}</span>
                  <span>{piece.date}</span>
                </span>
              </button>
            </li>
          ))}
        </ul>
      </section>

      {open && openIndex !== null && createPortal(
        <div
          ref={dialogRef}
          role="dialog"
          aria-modal="true"
          aria-label={open.title ?? 'Piece'}
          tabIndex={-1}
          className="on-dark fade-in fixed inset-0 z-[300] overflow-y-auto overscroll-contain bg-black/85 p-4 pt-16 outline-none motion-reduce:animate-none md:flex md:items-center md:justify-center md:p-10"
          onClick={() => setOpenIndex(null)}
        >
          <div
            className="relative mx-auto flex w-full max-w-5xl flex-col items-stretch gap-6 md:flex-row md:items-start"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex flex-1 items-center justify-center">
              {isVideoSrc(open.image) ? (
                <video
                  key={open.id}
                  src={open.image}
                  controls
                  autoPlay
                  muted
                  loop
                  playsInline
                  className="max-h-[50vh] max-w-full rounded-2xl shadow-2xl md:max-h-[80vh]"
                />
              ) : (
                /* eslint-disable-next-line @next/next/no-img-element */
                <img
                  key={open.id}
                  src={open.image}
                  alt={open.title ?? open.prompt.slice(0, 60)}
                  className="max-h-[50vh] max-w-full rounded-2xl object-contain shadow-2xl md:max-h-[80vh]"
                />
              )}
            </div>

            <div className="shrink-0 rounded-2xl border border-white/10 bg-card p-5 text-white md:w-72">
              <div className="flex items-baseline justify-between gap-3">
                <h3 className="text-[15px] font-semibold tracking-tight">{open.title ?? 'Untitled'}</h3>
                <span className="text-[11px] tabular-nums text-white/50" aria-live="polite">
                  {openIndex + 1} / {count}
                </span>
              </div>
              <p className="mt-1 text-[12px] text-white/60">{open.date}</p>
              <p className="mt-5 text-[11px] font-medium uppercase tracking-[0.18em] text-white/60">Prompt</p>
              <p className="mt-2 max-h-[38vh] overflow-y-auto text-[13px] leading-6 text-white/85">{open.prompt}</p>
              <div className="mt-4 flex flex-wrap gap-2">
                <CopyButton
                  text={open.prompt}
                  label="Copy prompt"
                  className="bg-white/10 text-white hover:bg-white/20"
                />
                {count > 1 && (
                  <>
                    <button
                      type="button"
                      onClick={() => setOpenIndex((openIndex - 1 + count) % count)}
                      className="min-h-11 min-w-11 rounded-full border border-white/15 bg-white/10 px-3 py-2 text-[13px] text-white transition-colors hover:bg-white/20"
                      aria-label="Previous piece"
                    >
                      ←
                    </button>
                    <button
                      type="button"
                      onClick={() => setOpenIndex((openIndex + 1) % count)}
                      className="min-h-11 min-w-11 rounded-full border border-white/15 bg-white/10 px-3 py-2 text-[13px] text-white transition-colors hover:bg-white/20"
                      aria-label="Next piece"
                    >
                      →
                    </button>
                  </>
                )}
              </div>
            </div>

            <button
              type="button"
              onClick={() => setOpenIndex(null)}
              aria-label="Close"
              className="fixed top-3 right-4 z-10 min-h-11 rounded-full bg-black/85 px-5 py-2 text-[13px] text-white ring-1 ring-white/20 transition-colors hover:bg-black"
            >
              Close
            </button>
          </div>
        </div>,
        document.body,
      )}
    </>
  )
}
