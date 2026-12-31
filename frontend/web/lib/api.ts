import type { Chat, ChatInfo, Outgoing, Reply } from './types'

export class ApiError extends Error {
  constructor(message: string, readonly status = 0) {
    super(message)
  }
}

// A random id this browser keeps, so that everyone sees only their own chats.
function visitor() {
  let id = localStorage.getItem('visitor')
  if (!id) {
    id = Array.from(crypto.getRandomValues(new Uint8Array(16)), (b) => b.toString(16).padStart(2, '0')).join('')
    localStorage.setItem('visitor', id)
  }
  return id
}

async function call<T>(path: string, body?: object): Promise<T> {
  const down = 'The co-pilot is not answering. Check that start.sh is still running, then send again.'
  let res: Response
  try {
    res = await fetch('/api' + path, {
      method: body ? 'POST' : 'GET',
      headers: { 'Content-Type': 'application/json', 'X-Visitor': visitor() },
      body: body && JSON.stringify(body),
    })
  } catch {
    throw new ApiError(down)
  }
  const data = await res.json().catch(() => null)
  if (res.ok && data) return data as T
  throw new ApiError(typeof data?.detail === 'string' ? data.detail : data ? 'That message could not be read. Try wording it differently.' : down, res.status)
}

export const listChats = () => call<ChatInfo[]>('/chats')
export const loadChat = (id: string) => call<Chat>('/chats/' + id)
export const newChat = () => call<Chat>('/chats', {})
export const send = (id: string, message: Outgoing) => call<Reply>(`/chats/${id}/messages`, message)
