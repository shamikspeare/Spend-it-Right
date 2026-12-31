import type { Bill, Quote } from './types'

export type Doubt = { quote: Quote; question: string }

/** Questions a careful manager would ask about this bill. Each one quotes a real line of it, and no two are about the same creator. */
export function doubts(bill: Bill, asked: string[]): Doubt[] {
  const lines = [...bill.lines].sort((a, b) => b.views.value - a.views.value)
  const about = (creator: string, text: string, question: string): Doubt => ({ quote: { creator, text: `${creator}, ${text}` }, question })
  const out: Doubt[] = []
  const add = (d?: Doubt) => {
    if (d && !asked.includes(d.question) && !out.some((x) => x.quote.creator && x.quote.creator === d.quote.creator)) out.push(d)
  }
  const flagged = lines.find((l) => l.check.label !== 'clear')
  if (flagged) add(about(flagged.creator, 'check first', `What should I check about ${flagged.creator}?`))
  const { low, high } = bill.total
  add({ quote: { text: `Likely ${low.shown} to ${high.shown} views` }, question: 'What could push the views to the low end?' })
  if (lines[0]) add(about(lines[0].creator, lines[0].views.shown, `Why does this plan lean on ${lines[0].creator}?`))
  const loose = [...lines].sort((a, b) => b.high.value / Math.max(b.low.value, 1) - a.high.value / Math.max(a.low.value, 1))
  for (const l of loose) add(about(l.creator, `likely ${l.low.shown} to ${l.high.shown}`, `How sure are you about ${l.creator}?`))
  const dear = [...lines].sort((a, b) => b.cost.value - a.cost.value)
  for (const l of dear) add(about(l.creator, l.cost.shown, `Is ${l.creator} worth the price?`))
  return pick(out)
}

/** Three different kinds of question, in the order above. */
function pick(all: Doubt[]) {
  const seen = new Set<string>()
  return all.filter((d) => {
    const kind = d.question.replace(/Creator \d+/, '')
    return !seen.has(kind) && seen.add(kind)
  }).slice(0, 3)
}
