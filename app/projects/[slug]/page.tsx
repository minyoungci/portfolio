import type { Metadata } from 'next'
import { notFound } from 'next/navigation'
import Link from 'next/link'
import Image from 'next/image'
import { projects } from '@/data/projects'
import { homeProjects, labProjects } from '@/lib/sections'
import { papersOf, postsOf } from '@/lib/related'
import PageTransition from '@/components/PageTransition'
import ProjectVideo from '@/components/ProjectVideo'
import PaperRow from '@/components/PaperRow'
import { hasHangul } from '@/lib/site'

interface Props {
  params: Promise<{ slug: string }>
}

const isVideo = (src: string) => /\.(mp4|webm|mov)(\?|$)/i.test(src)

export function generateStaticParams() {
  return projects.map((p) => ({ slug: p.slug }))
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { slug } = await params
  const project = projects.find((p) => p.slug === slug)
  if (!project) return {}
  return { title: project.title, description: project.subtitle }
}

export default async function ProjectPage({ params }: Props) {
  const { slug } = await params
  const project = projects.find((p) => p.slug === slug)
  if (!project) notFound()

  // Prev/next and the back link stay inside the project's own group: home projects or /lab.
  const group = project.lab ? labProjects : homeProjects
  const currentIndex = group.findIndex((p) => p.slug === slug)
  const prev = group[currentIndex - 1] ?? null
  const next = group[currentIndex + 1] ?? null
  const back = project.lab ? { href: '/lab', label: 'Lab' } : { href: '/#projects', label: 'Projects' }
  const relatedPapers = papersOf(project)
  const relatedPosts = postsOf(project)

  const links = [
    { label: 'GitHub', href: project.links.github },
    { label: 'Demo', href: project.links.demo },
    { label: 'Paper', href: project.links.paper },
  ].filter((l): l is { label: string; href: string } => Boolean(l.href))

  const rows = [
    ...(project.role ? [{ label: 'Role', value: project.role }] : []),
    { label: 'Year', value: String(project.year) },
    ...(project.category.length ? [{ label: 'Category', value: project.category.join(', ') }] : []),
    ...(project.stack.length ? [{ label: 'Stack', value: project.stack.join(', ') }] : []),
  ]

  return (
    <PageTransition>
      <main className="detail-page min-h-screen">
        <Link href={back.href} className="detail-back">
          ← {back.label}
        </Link>

        <header className="mt-8">
          <h1 className={`text-3xl font-semibold leading-tight tracking-tight sm:text-4xl${hasHangul(project.title) ? ' has-hangul' : ''}`}>{project.title}</h1>
          {project.subtitle && <p className="mt-3 text-[15px] leading-7 text-muted-foreground">{project.subtitle}</p>}
        </header>

        {/* Cover */}
        <div className={`detail-cover relative w-full overflow-hidden bg-muted ring-1 ring-border${isVideo(project.thumbnail) ? ' detail-cover-video' : ''}`}>
          {project.thumbnail ? (
            isVideo(project.thumbnail) ? (
              <ProjectVideo src={project.thumbnail} poster={project.thumbnailPoster} title={project.title} />
            ) : (
              <Image src={project.thumbnail} alt={project.title} fill sizes="(max-width: 960px) 100vw, 912px" className="object-cover" priority />
            )
          ) : (
            <div className="album-placeholder">
              <span className="album-kicker">
                {project.category[0] ?? 'Project'}
              </span>
              <span className="album-title">{project.title}</span>
            </div>
          )}
        </div>
        {project.mediaCaption && <p className="mx-auto max-w-[680px] text-[12px] leading-6 text-muted-foreground">{project.mediaCaption}</p>}
        <dl className="mt-8 divide-y divide-border rounded-2xl border border-border bg-card px-5 text-[13px] shadow-card">
          {rows.map((row) => (
            <div key={row.label} className="flex justify-between gap-6 py-3">
              <dt className="shrink-0 text-muted-foreground">{row.label}</dt>
              <dd className="text-right font-medium">{row.value}</dd>
            </div>
          ))}
          {links.length > 0 && (
            <div className="flex justify-between gap-6 py-3">
              <dt className="shrink-0 text-muted-foreground">Links</dt>
              <dd className="flex flex-wrap justify-end gap-2">
                {links.map((l) => (
                  <a
                    key={l.label}
                    href={l.href}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex min-h-11 items-center rounded-full border border-border px-4 py-2 text-[13px] font-medium transition-colors hover:bg-muted"
                  >
                    {l.label}
                  </a>
                ))}
              </dd>
            </div>
          )}
        </dl>

        {project.recognition && project.recognition.length > 0 && (
          <section className="mt-10" aria-labelledby="project-recognition">
            <h2 id="project-recognition" className="text-[11px] font-medium uppercase tracking-[0.18em] text-muted-foreground">Recognition</h2>
            <p className="mt-2 text-sm text-muted-foreground">프로젝트·기업 선정 이력</p>
            <ul className="mt-4 grid gap-3 sm:grid-cols-3">
              {project.recognition.map((item) => (
                <li key={item} className="rounded-2xl border border-border bg-card p-5 text-sm font-medium leading-7">{item}</li>
              ))}
            </ul>
          </section>
        )}

        {project.description && (
          <div className="detail-body mt-10 whitespace-pre-wrap">{project.description}</div>
        )}

        {/* The evidence behind the project: papers and posts listed in projects.json (lib/related.ts). */}
        {relatedPapers.length > 0 && (
          <section className="mt-14" aria-labelledby="project-papers">
            <h2 id="project-papers" className="detail-label">
              Publications <span>{String(relatedPapers.length).padStart(2, '0')}</span>
            </h2>
            <ol className="pub-list is-compact">
              {relatedPapers.map((paper) => (
                <li key={paper.slug}>
                  <PaperRow paper={paper} />
                </li>
              ))}
            </ol>
          </section>
        )}

        {relatedPosts.length > 0 && (
          <section className="mt-14" aria-labelledby="project-posts">
            <h2 id="project-posts" className="detail-label">
              Writing <span>{String(relatedPosts.length).padStart(2, '0')}</span>
            </h2>
            <ul className="pub-list is-compact">
              {relatedPosts.map((post) => (
                <li key={post.slug}>
                  <Link href={`/posts/${post.slug}`} className="pub-row">
                    <span className="pub-year">{post.date}</span>
                    <span className="pub-main">
                      <span className="pub-title">{post.title}</span>
                      {post.summary && <span className="pub-venue">{post.summary}</span>}
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          </section>
        )}

        {/* 화면 캡처 갤러리. 로컬 경로라 next/image가 최적화한다. */}
        {project.images.length > 0 && (
          <section className="mt-14">
            <h2 className="text-[11px] font-medium uppercase tracking-[0.18em] text-muted-foreground">Screens</h2>
            <div className="mt-4 space-y-8">
              {project.images.map((img) => (
                <figure key={img.src}>
                  <div className="overflow-hidden rounded-2xl bg-muted ring-1 ring-border">
                    <Image
                      src={img.src}
                      alt={img.caption ?? project.title}
                      width={1280}
                      height={800}
                      sizes="(max-width: 672px) 100vw, 672px"
                      className="h-auto w-full"
                    />
                  </div>
                  {img.caption && (
                    <figcaption className="mt-2.5 text-[12px] leading-5 text-muted-foreground">{img.caption}</figcaption>
                  )}
                </figure>
              ))}
            </div>
          </section>
        )}

        <nav className="mt-16 flex justify-between gap-4 border-t border-border pt-8 text-[13px]">
          {prev ? (
            <Link href={`/projects/${prev.slug}`} className="text-muted-foreground transition-colors hover:text-foreground">
              ← {prev.title}
            </Link>
          ) : (
            <span />
          )}
          {next ? (
            <Link
              href={`/projects/${next.slug}`}
              className="text-right text-muted-foreground transition-colors hover:text-foreground"
            >
              {next.title} →
            </Link>
          ) : (
            <span />
          )}
        </nav>
      </main>
    </PageTransition>
  )
}
