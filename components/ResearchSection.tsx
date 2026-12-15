'use client'

import { useState } from 'react'
import type { ResearchItem } from '@/types'
import Collapse from '@/components/Collapse'
import SectionHeading from '@/components/SectionHeading'

interface Props {
  no: number
  items: ResearchItem[]
}

/** Research threads as rows; the description opens in place. Hidden when there are none. */
export default function ResearchSection({ no, items }: Props) {
  const [openId, setOpenId] = useState<number | null>(null)

  if (items.length === 0) return null

  return (
    <section id="research" className="home-section site-container" aria-labelledby="research-title">
      <SectionHeading no={no} id="research-title" title="Research" count={items.length} />
      <ul className="research-list">
        {items.map((item) => {
          const open = openId === item.id
          return (
            <li key={item.id} data-reveal>
              <button type="button" aria-expanded={open} onClick={() => setOpenId(open ? null : item.id)} className="research-row">
                <span className={`research-status${item.status === 'ongoing' ? ' is-ongoing' : ''}`}>
                  {item.status === 'ongoing' ? 'Ongoing' : 'Completed'}
                </span>
                <span className="research-title">{item.title}</span>
                <span className="research-tags">{item.tags.map((tag) => <span key={tag}>{tag}</span>)}</span>
                <span className="research-toggle" aria-hidden="true">{open ? '−' : '+'}</span>
              </button>
              <Collapse open={open}>
                <p className="research-desc">{item.description}</p>
              </Collapse>
            </li>
          )
        })}
      </ul>
    </section>
  )
}
