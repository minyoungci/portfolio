import { projects } from '@/data/projects'
import { papers } from '@/data/papers'
import { awards } from '@/data/awards'
import { researchItems } from '@/data/research'
import { posts } from '@/data/posts'
import { pieces } from '@/data/pieces'
import { getHomeSections } from '@/lib/sections'
import Opening from '@/components/Opening'
import Hero from '@/components/Hero'
import ProjectsSection from '@/components/ProjectsSection'
import PostsSection from '@/components/PostsSection'
import PieceShelf from '@/components/PieceShelf'
import ResearchSection from '@/components/ResearchSection'
import PublicationsSection from '@/components/PublicationsSection'
import AboutSection from '@/components/AboutSection'
import ContactSection from '@/components/ContactSection'
import AdminAccess from '@/components/AdminAccess'
import PageTransition from '@/components/PageTransition'

export default function HomePage() {
  // 섹션 순서·표시 여부·번호의 정본은 lib/sections.ts. 아래 렌더 순서도 그 ORDER와 같게 둔다.
  const sections = getHomeSections()
  const no = (id: string) => sections.findIndex((s) => s.id === id) + 1
  const visible = (id: string) => no(id) > 0

  return (
    <>
      <Opening />
      <PageTransition>
        <main className="home">
          <Hero index={sections} />
          {visible('projects') && <ProjectsSection no={no('projects')} projects={projects} />}
          {visible('post') && <PostsSection no={no('post')} posts={posts} />}
          {visible('research') && <ResearchSection no={no('research')} items={researchItems} />}
          {visible('publications') && <PublicationsSection no={no('publications')} papers={papers} awards={awards} />}
          {visible('piece') && <PieceShelf no={no('piece')} pieces={pieces} />}
          <AboutSection no={no('about')} />
          <ContactSection no={no('contact')} />
        </main>
        <AdminAccess />
      </PageTransition>
    </>
  )
}
