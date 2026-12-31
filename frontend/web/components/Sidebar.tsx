'use client'
import { useState } from 'react'
import type { ChatInfo } from '@/lib/types'
import { Icon } from './Icons'

const capital = (s: string) => s.charAt(0).toUpperCase() + s.slice(1)

function group(chats: ChatInfo[]) {
  const today = new Date().setHours(0, 0, 0, 0)
  const day = 864e5
  const groups: [string, ChatInfo[]][] = [['Today', []], ['Yesterday', []], ['Last week', []], ['Earlier', []]]
  for (const c of chats) {
    const t = new Date(c.updated).getTime()
    groups[t >= today ? 0 : t >= today - day ? 1 : t >= today - 7 * day ? 2 : 3][1].push(c)
  }
  return groups.filter(([, list]) => list.length)
}

type Props = { chats: ChatInfo[]; current: string | null; open: boolean; folded: boolean; busy: boolean; onOpen: (id: string) => void; onNew: () => void; onClose: () => void }

export default function Sidebar({ chats, current, open, folded, busy, onOpen, onNew, onClose }: Props) {
  const [searching, setSearching] = useState(false)
  const [query, setQuery] = useState('')
  const found = chats.filter((c) => c.title.toLowerCase().includes(query.trim().toLowerCase()))
  return (
    <>
      {open && <button type="button" className="shade" aria-label="Close the list of chats" onClick={onClose} />}
      <nav className={`sidebar${open ? ' open' : ''}${folded ? ' folded' : ''}`} aria-label="Chats">
        <div className="top">
          <p className="logo">spend it right</p>
          <button type="button" className="icon-button" aria-label="Close the side panel" title="Close the side panel" onClick={onClose}><Icon name="panel" size={19} /></button>
        </div>
        {searching ? (
          <div className="item search">
            <Icon name="search" />
            <input autoFocus type="search" value={query} placeholder="Search chats" aria-label="Search chats" onChange={(e) => setQuery(e.target.value)} onKeyDown={(e) => { if (e.key === 'Escape') { setQuery(''); setSearching(false) } }} onBlur={() => { if (!query) setSearching(false) }} />
          </div>
        ) : <button type="button" className="item" onClick={() => setSearching(true)}><Icon name="search" />Search</button>}
        <button type="button" className="item" disabled={busy} onClick={onNew}><Icon name="edit" />New chat</button>
        <div className="chats">
          {group(found).map(([name, list]) => (
            <section key={name}>
              <h2>{name}</h2>
              {list.map((c) => (
                <button key={c.id} type="button" className="item" disabled={busy} aria-current={c.id === current ? 'page' : undefined} title={capital(c.title)} onClick={() => onOpen(c.id)}>
                  <Icon name={c.approved ? 'check' : 'doc'} /><span>{capital(c.title)}</span>
                </button>
              ))}
            </section>
          ))}
          {query && !found.length && <p className="none">No chat has “{query}” in its title.</p>}
        </div>
      </nav>
    </>
  )
}
