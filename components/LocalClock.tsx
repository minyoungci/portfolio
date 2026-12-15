'use client'

import { useEffect, useState } from 'react'

/** "SUWON 21:04 KST": the local time where the work happens. Renders a placeholder on the server. */
export default function LocalClock({ label, timeZone }: { label: string; timeZone: string }) {
  const [time, setTime] = useState<string | null>(null)

  useEffect(() => {
    const fmt = new Intl.DateTimeFormat('en-GB', { timeZone, hour: '2-digit', minute: '2-digit', hour12: false })
    const tick = () => setTime(fmt.format(new Date()))
    tick()
    const id = window.setInterval(tick, 20_000)
    return () => window.clearInterval(id)
  }, [timeZone])

  return (
    <p className="local-clock">
      <span className="local-clock-dot" aria-hidden="true" />
      {label} <time suppressHydrationWarning>{time ?? '--:--'}</time> KST
    </p>
  )
}
