'use client'
import { Fragment, useState } from 'react'
import type { Bill as BillData, Line, Quote } from '@/lib/types'
import { Face, Icon } from './Icons'
import Widgets, { byViews, keyOf, number } from './Widgets'

const AD: Record<string, string> = { youtube_short: 'Short', short_mention: 'Shout-out', segment: 'Segment', full_video: 'Full video' }
const NICHE: Record<string, string> = {
  'Beauty and fashion': 'pink', 'Education and science': 'red', 'Entertainment and comedy': 'orange', 'Finance and business': 'green', Food: 'orange',
  Gaming: 'purple', 'Health and fitness': 'green', 'Lifestyle and vlogs': 'yellow', Tech: 'blue', Travel: 'blue',
}
const subscribers = (l: Line) => (l.subscribers ? `${l.subscribers.shown} subscribers` : l.size_text)
const Tier = ({ size }: { size: string }) => <span className={`tier t${size[0]}${size[1] ? 'plus' : ''}`} title={`${size} tier`}>{size}</span>

function Details({ line, onAsk }: { line: Line; onAsk: (line: Line) => void }) {
  const clear = line.check.label === 'clear'
  return (
    <div className="details">
      <ul>
        <li><span>Views for one post</span><b className="views">{number(line.views_per_post.shown)}</b><small>Likely {line.low.shown} to {line.high.shown}</small></li>
        <li><span>Price for one post</span><b className="money">{line.price.shown}</b><small>{line.price_label === 'simulated' ? 'Simulated price' : 'Your quote'}</small></li>
        <li><span>Topic</span><b>{line.topic}</b><small>{line.related_topic ? 'Related topic, ' : 'Interest is '}{line.topic_trend}</small></li>
      </ul>
      <p><Icon name="eye" size={17} />Expected views are {line.against_usual.shown}.</p>
      <p className={clear ? 'ok' : 'warn'}><Icon name={clear ? 'check' : 'flag'} size={17} width={2} />{clear ? 'Nothing suspicious in their numbers.' : line.check.reasons.join('. ') || 'Look at the numbers before you pay.'}</p>
      <button type="button" className="button" onClick={() => onAsk(line)}><Icon name="quote" size={17} />Ask about {line.creator}</button>
    </div>
  )
}

type Props = {
  bills: BillData[]
  selected?: string
  tab: string
  onTab: (id: string) => void
  budget?: string
  approved?: string
  active: boolean
  onApprove: (bill: BillData) => void
  onUse: (bill: BillData) => void
  onQuote: (quote: Quote) => void
}

const quoteOf = (l: Line): Quote => ({ text: `${l.creator}, ${l.views.shown}, ${l.cost.shown}`, creator: l.creator })

export default function Bill({ bills, selected, tab, onTab, budget, approved, active, onApprove, onUse, onQuote }: Props) {
  const [open, setOpen] = useState<string | null>(null)
  const bill = bills.find((b) => b.id === tab) ?? bills[0]
  const rank = byViews(bill).map(keyOf)
  const rebuilt = bill.id === 'with_creator'
  return (
    <>
      <Widgets bill={bill} budget={budget} onQuote={onQuote} />
      <section className="bill" aria-label="Bill">
        <header>
          <h2>Bill</h2>
          <div className="tabs" role="group" aria-label="Choose a bill">
            {bills.length > 1 && bills.map((b) => (
              <button key={b.id} type="button" aria-pressed={b.id === bill.id} onClick={() => { onTab(b.id); setOpen(null) }}>{b.name}</button>
            ))}
          </div>
          {approved === bill.id && <span className="approved"><Icon name="check" size={16} width={2.2} />Approved</span>}
          {active && !approved && (rebuilt
            ? <button type="button" className="button accent" onClick={() => onUse(bill)}>Use this bill</button>
            : <button type="button" className="button accent" onClick={() => onApprove(bill)}>Approve plan</button>)}
        </header>
        <table>
          <thead>
            <tr>
              <th scope="col"><span><Icon name="person" size={16} />Creator</span></th>
              <th scope="col" className="mid">Tier</th>
              <th scope="col" className="wide"><span><Icon name="tag" size={16} />Niche</span></th>
              <th scope="col" className="wide"><span><Icon name="play" size={16} />Ad</span></th>
              <th scope="col" className="n"><span><Icon name="eye" size={16} /><i>Expected</i> views</span></th>
              <th scope="col" className="n"><span><Icon name="rupee" size={16} /><i>Expected</i> price</span></th>
            </tr>
          </thead>
          <tbody>
            {bill.lines.map((l) => {
              const key = keyOf(l)
              const on = open === key
              return (
                <Fragment key={key}>
                  <tr className={on ? 'row on' : 'row'} data-quote={quoteOf(l).text} data-creator={l.creator} onClick={() => { if (document.getSelection()?.isCollapsed !== false) setOpen(on ? null : key) }}>
                    <td>
                      <div className="cell">
                      <button type="button" className="creator" aria-expanded={on} onClick={(e) => { e.stopPropagation(); setOpen(on ? null : key) }}>
                        <Face code={l.creator} color={rank.indexOf(key)} />
                        <span className="who"><span>{l.creator}{l.check.label !== 'clear' && <em className="tag red">Check first</em>}</span><small>{subscribers(l)}</small></span>
                        <Icon name="down" size={15} />
                      </button>
                        <button type="button" className="icon-button" title={`Ask about ${l.creator}`} aria-label={`Ask about ${l.creator}`} onClick={(e) => { e.stopPropagation(); onQuote(quoteOf(l)) }}><Icon name="quote" size={17} /></button>
                      </div>
                    </td>
                    <td className="mid"><Tier size={l.size} /></td>
                    <td className="wide"><span className={`tag ${NICHE[l.niche] ?? 'gray'}`}>{l.niche}</span></td>
                    <td className="wide"><span className="tag gray">{l.posts > 1 && `${l.posts} × `}{AD[l.ad] ?? l.ad_text}</span></td>
                    <td className="n views">{number(l.views.shown)}</td>
                    <td className="n money">{l.cost.shown}</td>
                  </tr>
                  {on && <tr className="more" data-creator={l.creator}><td colSpan={6}><Details line={l} onAsk={(x) => onQuote(quoteOf(x))} /></td></tr>}
                </Fragment>
              )
            })}
          </tbody>
          <tfoot>
            <tr><td colSpan={2}>Total<small>{bill.prices === 'simulated' ? 'Prices are simulated' : 'Prices are your quotes'}</small></td><td className="wide" /><td className="wide" /><td className="n views">{number(bill.total.views.shown)}</td><td className="n money">{bill.total.cost.shown}</td></tr>
          </tfoot>
        </table>
        {selected && selected !== bill.id && !rebuilt && bills.some((b) => b.id === selected) && (
          <p className="other">The text below is about the {bills.find((b) => b.id === selected)!.name} bill.{active && <> <button type="button" className="link" onClick={() => onUse(bill)}>Explain this one instead</button></>}</p>
        )}
      </section>
    </>
  )
}
