'use client'
import { useEffect, useState, type RefObject } from 'react'
import type { Quote } from '@/lib/types'
import { Icon } from './Icons'

/** The one creator a piece of text is about, if there is exactly one. */
export function creatorIn(text: string) {
  const all = new Set(text.match(/Creator \d{1,4}/g))
  return all.size === 1 ? [...all][0] : undefined
}
export const tidy = (text: string) => {
  const t = text.replace(/\s+/g, ' ').trim()
  return t.length > 280 ? `${t.slice(0, 279)}…` : t
}

/** Select any text in an answer and a button appears next to it. */
export default function SelectToAsk({ area, onQuote }: { area: RefObject<HTMLElement | null>; onQuote: (q: Quote) => void }) {
  const [spot, setSpot] = useState<{ x: number; y: number; quote: Quote } | null>(null)
  useEffect(() => {
    let timer = 0
    const look = () => {
      const s = document.getSelection()
      const text = s ? tidy(s.toString()) : ''
      if (!s || s.isCollapsed || text.length < 2) return setSpot(null)
      const range = s.getRangeAt(0)
      const node = range.commonAncestorContainer
      const el = node instanceof Element ? node : node.parentElement
      if (!el || !area.current?.contains(el) || !(el.closest('.answer') || el.querySelector('.answer'))) return setSpot(null)
      const r = range.getBoundingClientRect()
      const touch = matchMedia('(pointer: coarse)').matches // phones put their own menu above the text
      setSpot({
        x: Math.min(Math.max(r.left + r.width / 2, 76), innerWidth - 76),
        y: touch || r.top < 110 ? Math.min(r.bottom + 10, innerHeight - 60) : r.top - 46,
        quote: { text, creator: creatorIn(text) ?? el.closest<HTMLElement>('[data-creator]')?.dataset.creator },
      })
    }
    const wait = () => { clearTimeout(timer); timer = window.setTimeout(look, 160) }
    const hide = () => setSpot(null)
    const scroller = area.current?.parentElement
    document.addEventListener('selectionchange', wait)
    scroller?.addEventListener('scroll', hide)
    addEventListener('resize', hide)
    return () => {
      clearTimeout(timer)
      document.removeEventListener('selectionchange', wait)
      scroller?.removeEventListener('scroll', hide)
      removeEventListener('resize', hide)
    }
  }, [area])
  if (!spot) return null
  return (
    <button
      type="button" className="ask-this" style={{ left: spot.x, top: spot.y }} onPointerDown={(e) => e.preventDefault()}
      onClick={() => { onQuote(spot.quote); document.getSelection()?.removeAllRanges(); setSpot(null) }}
    ><Icon name="quote" size={17} />Ask about this</button>
  )
}
