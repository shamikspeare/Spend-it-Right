'use client'
import { useState } from 'react'
import type { Bill, Line, Quote } from '@/lib/types'
import { COLORS, Face, Icon, ReceiptArt } from './Icons'

export const number = (shown: string) => shown.replace(/ views$/, '')
export const keyOf = (l: Line) => l.creator + l.ad + l.topic
/** Lines by views. A line's place here is also its color, so the five in the chart never share one. */
export const byViews = (bill: Bill) => [...bill.lines].sort((a, b) => b.views.value - a.views.value)

const short = (v: number) => (v >= 1e7 ? `${(v / 1e7).toFixed(1)} crore` : v >= 1e5 ? `${(v / 1e5).toFixed(1)} lakh` : (Math.round(v / 100) * 100).toLocaleString('en-IN'))
const percent = (share: number) => (share < 0.01 ? 'under 1%' : `${Math.round(share * 100)}%`)

function QuoteThis({ quote, label, onQuote }: { quote: Quote; label: string; onQuote: (q: Quote) => void }) {
  return <button type="button" className="icon-button quote-this" title="Ask about this" aria-label={`Ask about ${label}`} onClick={() => onQuote(quote)}><Icon name="quote" size={17} /></button>
}

/** The forecast as a cone: one line now, opening up to where the total could end. The ends are to scale; the way there is only drawn. */
function Range({ low, views, high }: Pick<Bill['total'], 'low' | 'views' | 'high'>) {
  const W = 232, BASE = 128, TOP = 14
  const y = (v: number) => BASE - ((BASE - TOP) * v) / Math.max(high.value, 1)
  const path = (v: number) => `C${W * 0.3} ${y(v * 0.75)} ${W * 0.55} ${y(v * 0.97)} ${W} ${y(v)}`
  // Labels need room, even when two ends are close together.
  const lowY = Math.min(y(low.value), BASE - 4)
  const midY = Math.min(y(views.value), lowY - 21)
  const highY = Math.min(y(high.value), midY - 21)
  const ends = [
    { name: 'If it takes off', shown: high.shown, at: highY },
    { name: 'Expected', shown: number(views.shown), at: midY },
    { name: 'If it is slow', shown: low.shown, at: lowY },
  ]
  return (
    <div className="range" role="img" aria-label={`Expected ${views.shown}. If it is slow ${low.shown}, if it takes off ${high.shown}.`}>
      <svg viewBox={`0 0 ${W + 8} 136`} preserveAspectRatio="none" aria-hidden="true">
        <path d={`M0 ${BASE}${path(high.value)}L${W} ${y(low.value)}C${W * 0.55} ${y(low.value * 0.97)} ${W * 0.3} ${y(low.value * 0.75)} 0 ${BASE}z`} fill="#8dbbe8" fillOpacity=".45" />
        <g fill="none" stroke="#3b82c4" vectorEffect="non-scaling-stroke">
          <path d={`M0 ${BASE}${path(high.value)}`} strokeWidth="1.500" strokeDasharray="4 4" vectorEffect="non-scaling-stroke" />
          <path d={`M0 ${BASE}${path(low.value)}`} strokeWidth="1.500" strokeDasharray="4 4" vectorEffect="non-scaling-stroke" />
          <path d={`M0 ${BASE}${path(views.value)}`} strokeWidth="3" vectorEffect="non-scaling-stroke" />
        </g>
      </svg>
      <ul aria-hidden="true">
        {ends.map((e, i) => <li key={e.name} className={i === 1 ? 'mid' : undefined} style={{ top: e.at }}><b>{e.shown}</b><span>{e.name}</span></li>)}
      </ul>
    </div>
  )
}

type Slice = { key: string; name: string; value: number; shown: string; cost?: string; line?: Line; fill: string }

function Pie({ bill }: { bill: Bill }) {
  const [on, setOn] = useState<string | null>(null)
  const lines = byViews(bill)
  const total = lines.reduce((sum, l) => sum + l.views.value, 0) || 1
  const rest = lines.length > 6 ? lines.slice(5) : []
  const slices: Slice[] = lines.slice(0, lines.length - rest.length).map((l, i) => ({
    key: keyOf(l), name: l.creator, value: l.views.value, shown: number(l.views.shown), cost: l.cost.shown, line: l, fill: i < COLORS.length ? COLORS[i].bar : '#a9a8a4',
  }))
  if (rest.length) {
    const value = rest.reduce((sum, l) => sum + l.views.value, 0)
    slices.push({ key: 'rest', name: `${rest.length} others`, value, shown: short(value), fill: '#b9b8b4' })
  }
  const R = 88
  let from = -Math.PI / 2
  const drawn = slices.map((s) => {
    const share = s.value / total
    const to = from + share * 2 * Math.PI
    const middle = (from + to) / 2
    const [x1, y1, x2, y2] = [Math.cos(from) * R, Math.sin(from) * R, Math.cos(to) * R, Math.sin(to) * R]
    const d = share > 0.999 ? `M0 ${-R}A${R} ${R} 0 1 1 -.01 ${-R}z` : `M0 0L${x1} ${y1}A${R} ${R} 0 ${share > 0.5 ? 1 : 0} 1 ${x2} ${y2}z`
    from = to
    return { ...s, share, d, x: Math.cos(middle), y: Math.sin(middle) }
  })
  const active = drawn.find((s) => s.key === on)
  return (
    <div className="pie">
      <div className="disc" onPointerLeave={() => setOn(null)}>
        <svg viewBox="-100 -100 200 200" role="group" aria-label="Share of expected views">
          {drawn.map((s) => (
            <path
              key={s.key} d={s.d} fill={s.fill} tabIndex={0} role="img" aria-label={`${s.name}: ${s.shown} views, ${percent(s.share)}`}
              className={on && on !== s.key ? 'dim' : undefined} style={on === s.key && s.share < 0.999 ? { transform: `translate(${s.x * 6}px, ${s.y * 6}px)` } : undefined}
              onPointerEnter={() => setOn(s.key)} onClick={() => setOn(s.key)} onFocus={() => setOn(s.key)} onBlur={() => setOn(null)}
            />
          ))}
          {drawn.map((s) => s.share >= 0.07 && <text key={s.key} x={s.x * 60} y={s.y * 60} aria-hidden="true">{percent(s.share)}</text>)}
        </svg>
        {active && (
          <div className="tip" role="status" style={{ left: `${50 + active.x * 30}%`, top: `${50 + active.y * 30}%` }}>
            <b>{active.name}</b>
            <span>{active.shown} views, {percent(active.share)} of the total</span>
            {active.cost && <span>{active.cost}</span>}
          </div>
        )}
      </div>
      <ul>
        {drawn.map((s, i) => (
          <li key={s.key} className={on === s.key ? 'on' : undefined} onPointerEnter={() => setOn(s.key)} onPointerLeave={() => setOn(null)}>
            <i style={{ background: s.fill }} />
            {s.line ? <Face code={s.line.creator} color={i} size={24} /> : <span className="stack">+{rest.length}</span>}
            <span>{s.name}</span><b>{s.shown}</b>
          </li>
        ))}
      </ul>
    </div>
  )
}

export default function Widgets({ bill, budget, onQuote }: { bill: Bill; budget?: string; onQuote: (q: Quote) => void }) {
  const { cost, left, views, low, high } = bill.total
  const used = Math.min(100, (100 * cost.value) / Math.max(cost.value + Math.max(left.value, 0), 1))
  const costs = { text: `Total cost ${cost.shown}, ${left.shown} left${budget ? ` from ${budget}` : ''}` }
  const range = { text: `Total expected views ${number(views.shown)}, likely ${low.shown} to ${high.shown}` }
  const top = byViews(bill)[0]
  const split = { text: `Views by creator${top ? `, led by ${top.creator} with ${top.views.shown}` : ''}` }
  return (
    <div className="widgets">
      <section className="widget glow-green" data-quote={costs.text}>
        <h3>Total cost</h3>
        <QuoteThis quote={costs} label="the total cost" onQuote={onQuote} />
        <p className="big money">{cost.shown}</p>
        <ReceiptArt />
        <div className="foot">
          <div className="track" role="img" aria-label={`${Math.round(used)} percent of the budget used`}><span style={{ width: `${used}%` }} /></div>
          <p><span>{left.shown} left{budget && ` from ${budget}`}</span><b>{Math.round(used)}% used</b></p>
        </div>
      </section>
      <section className="widget glow-blue" data-quote={range.text}>
        <h3>Total expected views</h3>
        <QuoteThis quote={range} label="the expected views" onQuote={onQuote} />
        <p className="big">{number(views.shown)}</p>
        <Range low={low} views={views} high={high} />
        <p className="small">In 8 of 10 cases, the total should end inside the blue area.</p>
      </section>
      <section className="widget glow-gray" data-quote={split.text}>
        <h3>Views by creator</h3>
        <QuoteThis quote={split} label="the split between creators" onQuote={onQuote} />
        <Pie bill={bill} />
      </section>
    </div>
  )
}
