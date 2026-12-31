'use client'
import { useState } from 'react'
import { doubts } from '@/lib/doubts'
import type { Bill as BillData, Outgoing, Piece, Quote, Reply, Section } from '@/lib/types'
import Bill from './Bill'
import Ending from './Ending'
import { Icon, PhoneArt, type IconName } from './Icons'

const capital = (s: string) => s.charAt(0).toUpperCase() + s.slice(1)
const PROPERTIES: { field: string; label: string; icon: IconName; color?: string }[] = [
  { field: 'goal', label: 'Goal', icon: 'target', color: 'blue' },
  { field: 'audience', label: 'Audience', icon: 'person', color: 'orange' },
  { field: 'language', label: 'Region', icon: 'pin', color: 'green' },
  { field: 'ads', label: 'Ad length', icon: 'play', color: 'gray' },
  { field: 'avoid', label: 'Avoid', icon: 'close', color: 'red' },
  { field: 'budget', label: 'Budget', icon: 'rupee' },
]

function Properties({ reply }: { reply: Reply }) {
  return (
    <dl className="properties">
      {PROPERTIES.map((p) => {
        const row = reply.understood?.find((u) => u.field === p.field)
        if (!row) return null
        const values = p.color ? row.value.split(', ') : [row.value]
        return (
          <div key={p.field}>
            <dt><Icon name={p.icon} size={17} />{p.label}</dt>
            <dd>
              {values.map((v) => <span key={v} className={p.color && `tag ${p.color}`}>{p.color ? capital(v) : v}</span>)}
              {row.from === 'assumed' && <small>my assumption</small>}
            </dd>
          </div>
        )
      })}
    </dl>
  )
}

/** A figure keeps its source: point at it to see where it comes from. */
function Text({ sentences, names }: { sentences: Piece[][]; names: Record<string, string> }) {
  return sentences.map((pieces, i) => (
    <span key={i} data-quote="">
      {pieces.map((p, j) => p.source ? <span key={j} className="figure" title={`Source: ${names[p.source] ?? p.source}`}>{p.text}</span> : p.text)}{' '}
    </span>
  ))
}

/** One point per sentence, so that a long explanation can be skimmed. */
function Points({ sentences, names }: { sentences: Piece[][]; names: Record<string, string> }) {
  if (sentences.length < 2) return <p><Text sentences={sentences} names={names} /></p>
  return <ul className="points">{sentences.map((s, i) => <li key={i}><Text sentences={[s]} names={names} /></li>)}</ul>
}

type Props = {
  reply: Reply
  first: boolean
  last: boolean
  active: boolean
  approved?: string
  busy: boolean
  /** The bill the talk is about now, and whether it can still be approved. */
  current?: BillData
  canApprove: boolean
  asked: string[]
  picking: boolean
  onPick: () => void
  onSend: (message: Outgoing, shown: string) => void
  onQuote: (quote: Quote) => void
}

export default function Answer({ reply, first, last, active, approved, busy, current, canApprove, asked, picking, onPick, onSend, onQuote }: Props) {
  const [tab, setTab] = useState((reply.kind === 'why_not' && reply.bills?.find((b) => b.id === 'with_creator')?.id) || reply.selected || reply.bills?.[0]?.id || '')
  const names = Object.fromEntries((reply.sources ?? []).map((s) => [s.id, s.name]))
  const get = (id: string) => reply.sections.find((s) => s.id === id)
  const value = (field: string) => reply.understood?.find((u) => u.field === field)?.value
  const bills = reply.kind === 'approved' ? [] : reply.bills ?? []
  const plan = reply.kind === 'plan'
  const approve = (b: BillData) => onSend({ press: { action: 'approve', bill: b.id } }, `Approve the ${b.name} plan`)
  const use = (b: BillData) => onSend({ press: { action: 'use_bill', bill: b.id } }, `Use the bill: ${b.name}`)
  const bill = bills.length > 0 && (
    <Bill
      bills={bills} selected={reply.selected} tab={tab} onTab={setTab} budget={value('budget')}
      approved={approved} active={active && !busy} onApprove={approve} onUse={use} onQuote={onQuote}
    />
  )
  const block = (s?: Section, title = s?.title) => s && (
    <section key={s.id}>
      {title && <h2>{title}</h2>}
      {s.id === 'answer' ? <p><Text sentences={s.sentences} names={names} /></p> : <Points sentences={s.sentences} names={names} />}
    </section>
  )
  /** The first sentence is always in sight. The rest opens on a click. */
  const reason = (title: string, icon: IconName, sentences: Piece[][] = []) => sentences.length > 0 && (
    <details key={title}>
      <summary><Icon name={icon} size={19} /><div><h3>{title}</h3><p><Text sentences={sentences.slice(0, 1)} names={names} /></p></div>{sentences.length > 1 && <Icon name="down" size={18} />}</summary>
      {sentences.length > 1 && <Points sentences={sentences.slice(1)} names={names} />}
    </details>
  )

  // The last answer ends with what to do next. It acts on the bill that is open in it, or else on the current one.
  const shown = bills.find((b) => b.id === tab) ?? current
  const next = last && !!shown && reply.kind !== 'approved'
  const primary = !next ? undefined : shown.id === 'with_creator'
    ? <button type="button" className="button accent" disabled={busy} onClick={() => use(shown)}>Use this {shown.total.cost.shown} bill</button>
    : canApprove && <button type="button" className="button accent" disabled={busy} onClick={() => approve(shown)}><Icon name="check" size={17} width={2.2} />Approve {shown.total.cost.shown} plan</button>
  const sources = bills.length > 0 || reply.sections.length > 0 ? reply.sources ?? [] : []

  return (
    <article className="answer">
      {plan && (
        <>
          <div className="title">{first && <PhoneArt />}{first ? <h1>{capital(value('product') ?? 'Your plan')}</h1> : <h1 className="again">{bills.length ? 'Updated plan' : 'No plan fits yet'}</h1>}</div>
          <Properties reply={reply} />
        </>
      )}
      {plan ? (
        <>
          {bill}
          <div className="prose">
            {block(get('changes'))}
            {bills.length > 0 && get('opening') && <section><h2>Why this bill</h2><p><Text sentences={get('opening')!.sentences} names={names} /></p></section>}
            {reply.sections.filter((s) => !['changes', 'agents', 'creators', 'given_up', 'prove_wrong', ...(bills.length ? ['opening', 'why'] : [])].includes(s.id)).map((s) => block(s))}
          </div>
          {bills.length > 0 && (
            <div className="reasons">
              {reason('Why these creators', 'person', [...(get('why')?.sentences ?? []), ...(get('creators')?.sentences ?? [])])}
              {reason('How the three agents shaped it', 'target', get('agents')?.sentences)}
              {reason('What we gave up', 'close', get('given_up')?.sentences)}
              {reason('What could prove this wrong', 'flag', get('prove_wrong')?.sentences)}
            </div>
          )}
        </>
      ) : (
        <>
          <div className="prose">
            {reply.text && <p data-quote="">{reply.text}</p>}
            {reply.sections.map((s) => block(s))}
          </div>
          {bill}
        </>
      )}
      {!!(reply.assumed?.length || reply.notes?.length) && (
        <div className="notes">
          {reply.assumed?.map((a) => <p key={a.field} data-quote="">{a.text}</p>)}
          {reply.notes?.map((n) => <p key={n} data-quote="">{n}</p>)}
        </div>
      )}
      {reply.question && (
        <div className="question">
          <p>{reply.question.text}</p>
          {last && <div>{reply.question.choices.map((c, i) => <button key={c.label} type="button" className="button" disabled={busy} onClick={() => onSend({ choice: i }, c.label)}>{c.label}</button>)}</div>}
        </div>
      )}
      {reply.read_by === 'simple rules' && <p className="caption">Read with simple rules, because the language model did not answer.</p>}
      {(next || sources.length > 0) && (
        <Ending
          sources={sources} doubts={next && current ? doubts(current, asked) : []} primary={primary} picking={picking} busy={busy}
          onDoubt={(d) => onSend({ text: d.question, quote: d.quote }, d.question)} onPick={next ? onPick : undefined}
        />
      )}
    </article>
  )
}
