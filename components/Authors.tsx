import { profile } from '@/data/profile'

/**
 * An author list with the site owner's name in bold, so a reader finds him among 6–11 names.
 * Matches the exact name in profile.json; other spellings are left as they are.
 */
export default function Authors({ authors }: { authors: string }) {
  const parts = authors.split(profile.name)
  return (
    <>
      {parts.map((part, i) => (
        <span key={i}>
          {part}
          {i < parts.length - 1 && <strong className="author-self">{profile.name}</strong>}
        </span>
      ))}
    </>
  )
}
