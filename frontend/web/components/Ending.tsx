'use client'
import { useId, useState, type ReactNode } from 'react'
import type { Doubt } from '@/lib/doubts'
import type { Reply } from '@/lib/types'
import { Icon } from './Icons'

type Props = {
  sources: NonNullable<Reply['sources']>
  doubts: Doubt[]
  primary?: ReactNode
  picking: boolean
  busy: boolean
  onDoubt: (d: Doubt) => void
  onPick?: () => void
}

/** The end of an answer: a few questions to ask, then one row of buttons. */
export default function Ending({ sources, doubts, primary, picking, busy, onDoubt, onPick }: Props) {
  const [open, setOpen] = useState(false)
  const id = useId()
  return (
    <footer className="ending">
      {doubts.length > 0 && (
        <ul className="doubts" aria-label="Questions you could ask">
          {doubts.map((d) => <li key={d.question}><button type="button" disabled={busy} title={`About: ${d.quote.text}`} onClick={() => onDoubt(d)}><Icon name="quote" size={14} />{d.question}</button></li>)}
        </ul>
      )}
      <div className="actions">
        {primary}
        {onPick && (
          <button type="button" className="quiet" data-pick aria-pressed={picking} disabled={busy} onClick={onPick}><Icon name="quote" size={17} />Quote</button>
        )}
        {sources.length > 0 && (
          <button type="button" className="quiet" aria-expanded={open} aria-controls={id} onClick={() => setOpen(!open)}><Icon name="book" size={15} />Sources<b>{sources.length}</b></button>
        )}
      </div>
      {open && <ul className="sources" id={id}>{sources.map((s) => <li key={s.id}><b>{s.name}</b>{s.simulated && ' (simulated)'}. {s.what}</li>)}</ul>}
    </footer>
  )
}
