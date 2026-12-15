import type { Paper, Post, Project } from '@/types'
import { papers } from '@/data/papers'
import { posts } from '@/data/posts'
import { projects } from '@/data/projects'
import { byYearThenLead } from '@/lib/papers'

/**
 * Links between a project and the papers and posts that came out of it.
 * The project owns the link (`relatedPapers` / `relatedPosts`, lists of slugs in projects.json);
 * the paper and post pages find their project by looking the slug up here.
 */

/** Papers listed by the project, in the publication list's order (newest, then lead author first). */
export const papersOf = (project: Project): Paper[] => {
  const slugs = new Set(project.relatedPapers ?? [])
  return papers.filter((p) => slugs.has(p.slug)).sort(byYearThenLead)
}

/** Posts listed by the project, newest first. */
export const postsOf = (project: Project): Post[] => {
  const slugs = new Set(project.relatedPosts ?? [])
  return posts.filter((p) => slugs.has(p.slug)).sort((a, b) => b.date.localeCompare(a.date))
}

export const projectOfPaper = (slug: string) => projects.find((p) => p.relatedPapers?.includes(slug))
export const projectOfPost = (slug: string) => projects.find((p) => p.relatedPosts?.includes(slug))

// A mistyped slug would silently drop a paper from the page, so say so in the dev and build logs.
for (const project of projects) {
  for (const slug of project.relatedPapers ?? []) {
    if (!papers.some((p) => p.slug === slug)) console.warn(`[related] ${project.slug}: no paper with slug "${slug}"`)
  }
  for (const slug of project.relatedPosts ?? []) {
    if (!posts.some((p) => p.slug === slug)) console.warn(`[related] ${project.slug}: no post with slug "${slug}"`)
  }
}
