import { projects } from '@/data/projects'
import { posts } from '@/data/posts'
import { papers } from '@/data/papers'
import { awards } from '@/data/awards'
import { researchItems } from '@/data/research'

export interface HomeSection {
  id: string
  label: string
  /** Number of items, shown in the hero index. None for About and Contact. */
  count?: number
}

/** 홈에 오르는 프로젝트와 /lab(개인 도구·실험)으로 가는 프로젝트. 기준은 projects.json의 `lab`. */
export const homeProjects = projects.filter((p) => !p.lab)
export const labProjects = projects.filter((p) => p.lab)

/**
 * 홈 섹션의 정본 순서. 비어 있는 섹션은 숨긴다. nav, hero index, 페이지(app/page.tsx)가 같은 목록을 쓴다.
 * 근거(논문·수상)를 히어로 바로 뒤에 둔다. Piece는 홈이 아니라 /lab에 있다.
 */
const ORDER: { id: string; label: string; count?: () => number; visible: () => boolean }[] = [
  { id: 'publications', label: 'Publications', count: () => papers.length, visible: () => papers.length > 0 || awards.length > 0 },
  { id: 'projects', label: 'Projects', count: () => homeProjects.length, visible: () => homeProjects.length > 0 },
  { id: 'research', label: 'Research', count: () => researchItems.length, visible: () => researchItems.length > 0 },
  { id: 'post', label: 'Post', count: () => posts.length, visible: () => posts.length > 0 },
  { id: 'about', label: 'About', visible: () => true },
  { id: 'contact', label: 'Contact', visible: () => true },
]

export function getHomeSections(): HomeSection[] {
  return ORDER.filter((s) => s.visible()).map(({ id, label, count }) => ({ id, label, ...(count ? { count: count() } : {}) }))
}
