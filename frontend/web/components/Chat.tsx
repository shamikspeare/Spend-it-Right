'use client'
import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import * as api from '@/lib/api'
import { describe, fromUnderstood, type FilterKey } from '@/lib/filters'
import type { ChatInfo, Filters, Message, Outgoing, Quote, Reply } from '@/lib/types'
import Answer from './Answer'
import Composer from './Composer'
import { Icon } from './Icons'
import SelectToAsk, { creatorIn, tidy } from './SelectToAsk'
import Sidebar from './Sidebar'

const EXAMPLES = [
  'We are launching a sunscreen for college students and we have ₹10 lakh.',
  'Budget phone launch in Tamil Nadu, 12 lakhs, we want lots of comments.',
  'We want people to notice us.',
]
const isReply = (m: Message): m is Reply => m.role === 'assistant'

export default function Chat() {
  const [chats, setChats] = useState<ChatInfo[]>([])
  const [chat, setChat] = useState<string | null>(null)
  const [messages, setMessages] = useState<Message[]>([])
  const [text, setText] = useState('')
  const [quote, setQuote] = useState<Quote | null>(null)
  const [waiting, setWaiting] = useState<Filters>({}) // filters chosen before there is a plan to change
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [menu, setMenu] = useState(false) // the side panel on a phone, where it covers the page
  const [folded, setFolded] = useState(false) // the side panel on a computer
  const [picking, setPicking] = useState(false) // the next click quotes what it lands on
  const column = useRef<HTMLDivElement>(null)
  const box = useRef<HTMLTextAreaElement>(null)
  const newest = useRef<HTMLDivElement>(null)
  const sending = useRef(false)

  const refresh = useCallback(() => api.listChats().then(setChats).catch(() => {}), [])
  const remember = (id: string | null) => {
    setChat(id)
    if (id) localStorage.setItem('chat', id)
    else localStorage.removeItem('chat')
  }
  const open = useCallback(async (id: string) => {
    setMenu(false); setError('')
    try {
      const c = await api.loadChat(id)
      remember(id); setMessages(c.messages); setQuote(null); setWaiting({}); setText('')
    } catch (e) {
      if ((e as api.ApiError).status === 404) remember(null)
      else setError((e as Error).message)
    }
  }, [])

  useEffect(() => { setFolded(localStorage.getItem('panel') === 'closed') }, [])
  useEffect(() => {
    if (!picking) return
    const stop = (e: KeyboardEvent) => { if (e.key === 'Escape') setPicking(false) }
    addEventListener('keydown', stop)
    return () => removeEventListener('keydown', stop)
  }, [picking])
  useEffect(() => {
    api.listChats().then(setChats).catch((e: Error) => setError(e.message))
    const id = localStorage.getItem('chat')
    if (id) open(id)
  }, [open])

  useEffect(() => { newest.current?.scrollIntoView({ block: 'start' }) }, [messages.length, chat])

  // What the page needs to know about the talk so far.
  const now = useMemo(() => {
    const replies = messages.map((m, i) => ({ m, i })).filter((x): x is { m: Reply; i: number } => isReply(x.m))
    const last = replies.at(-1)?.m
    const plan = replies.findLast((x) => x.m.kind === 'plan')
    const offer = replies.findLast((x) => x.m.kind === 'why_not' && x.m.bills?.some((b) => b.id === 'with_creator'))
    const approved = replies.findLast((x) => x.m.kind === 'approved')
    return {
      last, first: replies.find((x) => x.m.kind === 'plan')?.i, plan: plan?.i,
      offer: offer && offer.i > (plan?.i ?? -1) ? offer.i : undefined,
      approved: approved && approved.i > (plan?.i ?? -1) ? approved.m.selected : undefined,
      bill: (offer && offer.i > (plan?.i ?? -1) ? offer.m : plan?.m)?.bills?.find((b) => b.id === plan?.m.selected) ?? plan?.m.bills?.[0],
      asked: messages.flatMap((m) => (m.role === 'manager' ? [m.text] : [])),
      ready: !!plan, filters: fromUnderstood(last?.understood),
      title: last?.understood?.find((u) => u.field === 'product')?.value,
    }
  }, [messages])
  const filters = { ...now.filters, ...waiting }

  async function send(message: Outgoing, shown: string) {
    if (sending.current) return
    sending.current = true
    const before = messages
    const extra = !message.press && message.choice === undefined && Object.keys(waiting).length ? { filters: { ...waiting, ...message.filters } } : {}
    const out = { ...message, ...extra }
    setBusy(true); setError(''); setQuote(null); setPicking(false)
    setMessages([...before, { role: 'manager', text: shown, quote: message.quote }])
    try {
      let id = chat
      if (!id) { id = (await api.newChat()).id; remember(id) }
      const reply = await api.send(id, out)
      setMessages((m) => [...m, reply]); setWaiting({})
    } catch (e) {
      const { message: why, status } = e as api.ApiError
      setMessages(before); setError(why)
      if (message.text) { setText(message.text); setQuote(message.quote ?? null) }
      if (status === 404) { remember(null); setMessages([]); setError('That chat no longer exists. Send again to start a new one.') }
    } finally {
      sending.current = false; setBusy(false); refresh()
    }
  }
  function submit() {
    const t = text.trim()
    if (!t || busy) return
    setText(''); send(quote ? { text: t, quote } : { text: t }, t)
  }
  function filter(key: FilterKey, values: string[]) {
    if (now.ready) send({ filters: { [key]: values } }, describe({ [key]: values }))
    else setWaiting((w) => ({ ...w, [key]: values }))
  }
  function ask(q: Quote) {
    setQuote(q); setPicking(false)
    box.current?.focus()
  }
  function pick(e: React.MouseEvent) {
    const at = e.target as Element
    if (!picking || at.closest('[data-pick]')) return
    e.preventDefault(); e.stopPropagation()
    const el = at.closest<HTMLElement>('[data-quote]')
    if (!el) return
    const words = tidy(el.dataset.quote || el.innerText)
    ask({ text: words, creator: el.dataset.creator ?? creatorIn(words) })
  }
  const phone = () => matchMedia('(max-width: 860px)').matches
  function panel(show: boolean) {
    if (phone()) return setMenu(show)
    setFolded(!show)
    localStorage.setItem('panel', show ? 'open' : 'closed')
  }
  function fresh() {
    remember(null); setMessages([]); setQuote(null); setWaiting({}); setText(''); setError(''); setMenu(false); setPicking(false)
    box.current?.focus()
  }

  const title = now.title && now.title.charAt(0).toUpperCase() + now.title.slice(1)
  const composer = <Composer text={text} onText={setText} quote={quote} onUnquote={() => setQuote(null)} filters={filters} onFilter={filter} hasPlan={now.ready} busy={busy} onSubmit={submit} box={box} />
  return (
    <div className="app">
      <Sidebar chats={chats} current={chat} open={menu} folded={folded} busy={busy} onOpen={open} onNew={fresh} onClose={() => panel(false)} />
      <main>
        <div className="bar">
          <button type="button" className={folded ? 'icon-button burger folded' : 'icon-button burger'} aria-label="Open the side panel" title="Open the side panel" onClick={() => panel(true)}><Icon name="panel" size={19} /></button>
          <span>{title ?? 'New chat'}</span>
        </div>
        <div className="scroll">
          <div className={picking ? 'column picking' : 'column'} ref={column} aria-live="polite" onClickCapture={pick}>
            {messages.length === 0 && (
              <div className="welcome">
                <h1>What are you launching?</h1>
                <p>Say it in a sentence with your budget. You get a bill: who to back, what it costs and what to expect.</p>
                <ul>{EXAMPLES.map((x) => <li key={x}><button type="button" onClick={() => { setText(x); box.current?.focus() }}>{x}</button></li>)}</ul>
              </div>
            )}
            {messages.map((m, i) => (
              <div key={`${chat}-${i}`} className="turn" ref={i === messages.length - 1 - (isReply(messages[messages.length - 1]) ? 1 : 0) ? newest : undefined}>
                {isReply(m)
                  ? <Answer reply={m} first={i === now.first} last={i === messages.length - 1} active={i === now.plan || i === now.offer} approved={i === now.plan ? now.approved : undefined} busy={busy} current={now.bill} canApprove={!now.approved} asked={now.asked} picking={picking} onPick={() => setPicking(!picking)} onSend={send} onQuote={ask} />
                  : (
                    <div className="mine">
                      {m.quote && <p className="quoted"><Icon name="quote" size={15} />{m.quote.text}</p>}
                      <p>{m.text || (m.filters ? describe(m.filters) : '')}</p>
                    </div>
                  )}
              </div>
            ))}
            {busy && <p className="thinking" role="status"><i /><i /><i /><span>Working it out</span></p>}
          </div>
        </div>
        <div className="dock">
          {error && <p className="error" role="alert">{error}</p>}
          {picking && <p className="pick" role="status"><Icon name="quote" size={17} /><span>Click any card, creator or sentence to quote it</span><button type="button" className="link" onClick={() => setPicking(false)}>Cancel</button></p>}
          {composer}
        </div>
      </main>
      <SelectToAsk area={column} onQuote={ask} />
    </div>
  )
}
