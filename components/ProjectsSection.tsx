import Image from 'next/image'
import Link from 'next/link'
import type { Project } from '@/types'
import { isOptimizableImage, isVideoSrc } from '@/lib/site'
import { papersOf, postsOf } from '@/lib/related'
import SectionHeading from '@/components/SectionHeading'

interface Props {
  no: number
  projects: Project[]
  /** Section id (anchor). The home uses "projects"; /lab reuses this grid under its own id. */
  id?: string
  title?: string
  description?: string
}

/** Projects as a two-column grid of cards. Order is the order of data/projects.json. */
export default function ProjectsSection({
  no,
  projects,
  id = 'projects',
  title = 'Projects',
  description = '만들고 있는 것. 연구에서 나온 아이디어를 도구로 옮깁니다.',
}: Props) {
  return (
    <section id={id} className="home-section site-container" aria-labelledby={`${id}-title`}>
      <SectionHeading no={no} id={`${id}-title`} title={title} count={projects.length} description={description} />
      <ul className="work-grid">
        {projects.map((project, i) => (
          <li key={project.slug} data-reveal>
            <Link href={`/projects/${project.slug}`} className="work-card">
              <div className="work-media">
                <ProjectMedia project={project} index={i} />
              </div>
              <div className="work-caption">
                <p className="work-meta">
                  <span>{String(i + 1).padStart(2, '0')}</span>
                  <span>{project.year}</span>
                  <span>{project.category.slice(0, 2).join(' / ')}</span>
                  <Evidence project={project} />
                </p>
                <h3 className="work-title">{project.title}<span className="work-arrow" aria-hidden="true">↗</span></h3>
                {project.subtitle && <p className="work-sub">{project.subtitle}</p>}
              </div>
            </Link>
          </li>
        ))}
      </ul>
    </section>
  )
}

/** "4 papers" / "2 posts": how much published work stands behind the project (lib/related.ts). */
function Evidence({ project }: { project: Project }) {
  const papers = papersOf(project).length
  const posts = postsOf(project).length
  const count = (n: number, one: string) => `${n} ${one}${n === 1 ? '' : 's'}`
  return (
    <>
      {papers > 0 && <span className="work-evidence">{count(papers, 'paper')}</span>}
      {posts > 0 && <span className="work-evidence">{count(posts, 'post')}</span>}
    </>
  )
}

function ProjectMedia({ project, index }: { project: Project; index: number }) {
  const src = project.thumbnail
  if (src && isVideoSrc(src)) {
    // Video thumbnails are shown as their poster on the grid; the detail page plays them.
    if (project.thumbnailPoster) {
      return <Image src={project.thumbnailPoster} alt="" fill sizes="(max-width: 860px) 92vw, 600px" className="object-cover" />
    }
    return <video src={src} muted loop playsInline autoPlay preload="metadata" className="h-full w-full object-cover" aria-hidden="true" />
  }
  if (src) {
    return isOptimizableImage(src) ? (
      <Image src={src} alt="" fill sizes="(max-width: 860px) 92vw, 600px" className="object-cover" />
    ) : (
      /* eslint-disable-next-line @next/next/no-img-element */
      <img src={src} alt="" loading="lazy" decoding="async" className="h-full w-full object-cover" />
    )
  }
  // No image yet: an index card in the lab's own type, not a blank gradient.
  return (
    <div className="work-placeholder" aria-hidden="true">
      <span className="work-placeholder-no">{String(index + 1).padStart(2, '0')}</span>
      <span className="work-placeholder-kicker">{project.category[0] ?? 'Project'}</span>
      <span className="work-placeholder-title">{project.title}</span>
      <span className="work-placeholder-grid" />
    </div>
  )
}
