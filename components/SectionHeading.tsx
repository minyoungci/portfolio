interface SectionHeadingProps {
  /** Position in the home index, shown as "02". */
  no?: number
  title: string
  description?: string
  count?: number
  id?: string
}

/** A section's masthead: hairline, index number, serif title, a short note on the right. */
export default function SectionHeading({ no, title, description, count, id }: SectionHeadingProps) {
  return (
    <header className="section-head" data-reveal>
      <p className="section-no" aria-hidden="true">{no !== undefined ? String(no).padStart(2, '0') : ''}</p>
      <h2 className="section-title" id={id}>
        {title}
        {count !== undefined && <span className="section-count">{String(count).padStart(2, '0')}</span>}
      </h2>
      {description && <p className="section-note">{description}</p>}
    </header>
  )
}
