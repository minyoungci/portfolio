import Link from 'next/link'
import type { AnchorHTMLAttributes, ButtonHTMLAttributes, ReactNode } from 'react'
import { cn } from '@/lib/utils'

type Variant = 'default' | 'solid' | 'quiet'

const cls = (variant: Variant, className?: string) =>
  cn('btn', variant === 'solid' && 'btn-solid', variant === 'quiet' && 'btn-quiet', className)

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & { variant?: Variant; children: ReactNode }

/** Plain pill button. Links use <ButtonLink>. */
export default function Button({ variant = 'default', className, type = 'button', ...rest }: ButtonProps) {
  return <button type={type} className={cls(variant, className)} {...rest} />
}

type LinkProps = AnchorHTMLAttributes<HTMLAnchorElement> & { href: string; variant?: Variant; children: ReactNode }

/** Pill link. Internal paths go through next/link; anything else is a plain <a>. */
export function ButtonLink({ href, variant = 'default', className, ...rest }: LinkProps) {
  const internal = href.startsWith('/') && !href.startsWith('//')
  if (internal) return <Link href={href} className={cls(variant, className)} {...rest} />
  return <a href={href} className={cls(variant, className)} {...rest} />
}
