import type { Metadata } from 'next'
import Link from 'next/link'
import { pieces } from '@/data/pieces'
import { labProjects } from '@/lib/sections'
import PageTransition from '@/components/PageTransition'
import ProjectsSection from '@/components/ProjectsSection'
import PieceShelf from '@/components/PieceShelf'

export const metadata: Metadata = {
  title: 'Lab',
  description: 'Side projects and image experiments by Minyoung Kim, kept apart from the research portfolio.',
}

/**
 * Work outside the research: personal tools (projects with `lab: true`) and the Piece gallery.
 * Linked from the site footer only, so the home page stays about the research.
 */
export default function LabPage() {
  const sections = [
    labProjects.length > 0 && 'tools',
    pieces.length > 0 && 'piece',
  ].filter(Boolean)
  const no = (id: string) => sections.indexOf(id) + 1

  return (
    <PageTransition>
      <main className="home lab-page">
        <header className="lab-head site-container">
          <Link href="/" className="detail-back">← Home</Link>
          <h1 className="lab-title">Lab</h1>
          <p className="lab-lede">연구 밖에서 만든 것들입니다. 개인 도구와 이미지 실험을 모아 둡니다.</p>
        </header>
        {labProjects.length > 0 && (
          <ProjectsSection no={no('tools')} id="tools" title="Tools" projects={labProjects}
            description="연구와 별도로 만든 개인 도구." />
        )}
        {pieces.length > 0 && <PieceShelf no={no('piece')} pieces={pieces} />}
      </main>
    </PageTransition>
  )
}
