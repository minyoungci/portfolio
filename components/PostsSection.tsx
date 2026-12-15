import Image from 'next/image'
import Link from 'next/link'
import type { Post } from '@/types'
import { isOptimizableImage } from '@/lib/site'
import SectionHeading from '@/components/SectionHeading'

interface Props {
  no: number
  posts: Post[]
}

/** Research notes as a list: date, title + summary, tags, cover. */
export default function PostsSection({ no, posts }: Props) {
  return (
    <section id="post" className="home-section site-container" aria-labelledby="post-title">
      <SectionHeading no={no} id="post-title" title="Post" count={posts.length} description="연구 노트와 가이드." />
      <ul className="note-list">
        {posts.map((post) => (
          <li key={post.slug} data-reveal>
            <Link href={`/posts/${post.slug}`} className="note-row">
              <time className="note-date" dateTime={post.date}>{post.date.replaceAll('-', '.')}</time>
              <div className="note-body">
                <h3 className="note-title">{post.title}</h3>
                {post.summary && <p className="note-summary">{post.summary}</p>}
                {post.tags.length > 0 && (
                  <p className="note-tags">{post.tags.slice(0, 4).map((t) => <span key={t}>{t}</span>)}</p>
                )}
              </div>
              {post.cover && (
                <div className="note-cover">
                  {isOptimizableImage(post.cover) ? (
                    <Image src={post.cover} alt="" fill sizes="220px" className="object-cover" />
                  ) : (
                    /* eslint-disable-next-line @next/next/no-img-element */
                    <img src={post.cover} alt="" loading="lazy" className="h-full w-full object-cover" />
                  )}
                </div>
              )}
              <span className="note-arrow" aria-hidden="true">→</span>
            </Link>
          </li>
        ))}
      </ul>
    </section>
  )
}
