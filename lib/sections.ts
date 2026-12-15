import { projects } from '@/data/projects'
import { posts } from '@/data/posts'
import { pieces } from '@/data/pieces'
import { papers } from '@/data/papers'
import { awards } from '@/data/awards'
import { researchItems } from '@/data/research'

export interface HomeSection {
  id: string
  label: string
  /** Number of items, shown in the hero index. None for About and Contact. */
  count?: number
}

/** 홈 섹션의 정본 순서. 비어 있는 섹션은 숨긴다. nav, hero index, 페이지(app/page.tsx)가 같은 목록을 쓴다. */
const ORDER: { id: string; label: string; count?: () => number; visible: () => boolean }[] = [
  { id: 'projects', label: 'Projects', count: () => projects.length, visible: () => projects.length > 0 },
  { id: 'post', label: 'Post', count: () => posts.length, visible: () => posts.length > 0 },
  { id: 'research', label: 'Research', count: () => researchItems.length, visible: () => researchItems.length > 0 },
  { id: 'publications', label: 'Publications', count: () => papers.length, visible: () => papers.length > 0 || awards.length > 0 },
  { id: 'piece', label: 'Piece', count: () => pieces.length, visible: () => pieces.length > 0 },
  { id: 'about', label: 'About', visible: () => true },
  { id: 'contact', label: 'Contact', visible: () => true },
]

export function getHomeSections(): HomeSection[] {
  return ORDER.filter((s) => s.visible()).map(({ id, label, count }) => ({ id, label, ...(count ? { count: count() } : {}) }))
}
