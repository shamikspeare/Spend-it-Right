'use client'
import { useEffect, useRef, useState } from 'react'
import { FILTERS, summary } from '@/lib/filters'
import { Icon } from './Icons'

type Props = { filter: (typeof FILTERS)[number]; values: string[]; hasPlan: boolean; disabled: boolean; onApply: (values: string[]) => void }

export default function Filter({ filter, values, hasPlan, disabled, onApply }: Props) {
  const [open, setOpen] = useState(false)
  const [picked, setPicked] = useState<string[]>([])
  const box = useRef<HTMLDivElement>(null)
  const button = useRef<HTMLButtonElement>(null)

  useEffect(() => {
    if (!open) return
    const outside = (e: PointerEvent) => { if (!box.current?.contains(e.target as Node)) setOpen(false) }
    const escape = (e: KeyboardEvent) => { if (e.key === 'Escape') { setOpen(false); button.current?.focus() } }
    document.addEventListener('pointerdown', outside)
    document.addEventListener('keydown', escape)
    return () => { document.removeEventListener('pointerdown', outside); document.removeEventListener('keydown', escape) }
  }, [open])

  const same = picked.length === values.length && picked.every((v) => values.includes(v))
  const toggle = (v: string) => setPicked((p) => p.includes(v) ? p.filter((x) => x !== v) : [...p, v])
  const id = `filter-${filter.key}`
  return (
    <div className="filter" ref={box}>
      <button ref={button} type="button" className={values.length ? 'chip set' : 'chip'} aria-expanded={open} aria-controls={id} disabled={disabled} onClick={() => { setPicked(values); setOpen(!open) }}>
        <Icon name={filter.icon} size={17} /><span className="name">{filter.label}</span><b>{summary(filter.key, values)}</b><Icon name="down" size={15} />
      </button>
      {open && (
        <div className="menu" id={id} role="group" aria-label={filter.label}>
          <div className="options">
            {filter.options.map((o) => (
              <label key={o.value}>
                <input type="checkbox" checked={picked.includes(o.value)} onChange={() => toggle(o.value)} />
                <span>{o.label}</span>{o.hint && <small>{o.hint}</small>}
              </label>
            ))}
          </div>
          {filter.note && <p>{filter.note}</p>}
          <footer>
            <button type="button" className="button plain" disabled={!picked.length} onClick={() => setPicked([])}>Clear</button>
            <button type="button" className="button dark" disabled={same} onClick={() => { setOpen(false); onApply(picked) }}>{hasPlan ? 'Update bill' : 'Set'}</button>
          </footer>
        </div>
      )}
    </div>
  )
}
