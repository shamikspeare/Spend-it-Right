'use client'
import { useEffect, type RefObject } from 'react'
import { FILTERS, type FilterKey } from '@/lib/filters'
import type { Filters, Quote } from '@/lib/types'
import Filter from './Filter'
import { Icon } from './Icons'

type Props = {
  text: string
  onText: (text: string) => void
  quote: Quote | null
  onUnquote: () => void
  filters: Filters
  onFilter: (key: FilterKey, values: string[]) => void
  hasPlan: boolean
  busy: boolean
  onSubmit: () => void
  box: RefObject<HTMLTextAreaElement | null>
}

export default function Composer({ text, onText, quote, onUnquote, filters, onFilter, hasPlan, busy, onSubmit, box }: Props) {
  // The box grows with the text, up to the limit in the stylesheet.
  useEffect(() => {
    const el = box.current
    if (el) { el.style.height = 'auto'; el.style.height = `${el.scrollHeight}px` }
  }, [text, box])

  return (
    <form className="composer" onSubmit={(e) => { e.preventDefault(); onSubmit() }}>
      {quote && (
        <div className="quote"><Icon name="quote" size={17} /><span>{quote.text}</span><button type="button" aria-label="Remove the quote" onClick={onUnquote}><Icon name="close" size={15} /></button></div>
      )}
      <div className="write">
        <textarea
          ref={box} rows={1} maxLength={2000} value={text} aria-label="Your message"
          placeholder={quote ? 'What do you want to know about this?' : hasPlan ? 'Ask anything, or select text above to quote it' : 'What are you launching, and how much can you spend?'}
          onChange={(e) => onText(e.target.value)}
          onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) { e.preventDefault(); onSubmit() } }}
        />
        <button type="submit" className="send" aria-label="Send" disabled={busy || !text.trim()}><Icon name="send" size={19} width={2.2} /></button>
      </div>
      <div className="filters">
        {FILTERS.map((f) => <Filter key={f.key} filter={f} values={filters[f.key] ?? []} hasPlan={hasPlan} disabled={busy} onApply={(v) => onFilter(f.key, v)} />)}
      </div>
    </form>
  )
}
