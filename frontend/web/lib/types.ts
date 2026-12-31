// What the web service sends. The full contract is in docs/api.md.
export type Figure = { value: number; shown: string; source: string }
export type Piece = { text: string; source?: string; meaning?: string }
export type Section = { id: string; title: string; sentences: Piece[][] }

export type Line = {
  creator: string
  niche: string
  size: string
  size_text: string
  subscribers?: Figure // chats saved before 30 December 2026 only have the range in size_text
  ad: string
  ad_text: string
  topic: string
  related_topic: boolean
  topic_trend: string
  posts: number
  views: Figure
  views_per_post: Figure
  low: Figure
  high: Figure
  against_usual: { shown: string; source: string }
  videos_on_topic: Figure
  price: Figure
  cost: Figure
  price_label: string
  check: { label: string; reasons: string[]; notes: string[]; ask: string[] }
}

export type Bill = {
  id: string
  name: string
  prices: string
  lines: Line[]
  total: { creators: number; posts: number; views: Figure; low: Figure; high: Figure; cost: Figure; left: Figure; engagement: Figure }
}

export type Understood = { field: string; label: string; value: string; from: 'you' | 'filter' | 'assumed'; note?: string }

export type Quote = { text: string; creator?: string }
export type Filters = Partial<Record<'ads' | 'language' | 'audience', string[]>>

export type ManagerMessage = { role: 'manager'; text: string; quote?: Quote | null; filters?: Filters | null }
export type Reply = {
  role: 'assistant'
  kind: 'plan' | 'question' | 'why_not' | 'answer' | 'approved' | 'note'
  text?: string
  creator?: string
  bills?: Bill[]
  selected?: string
  sections: Section[]
  question?: { text: string; choices: { label: string }[] } | null
  understood?: Understood[]
  assumed?: { field: string; text: string }[]
  notes?: string[]
  read_by?: string
  sources?: { id: string; name: string; what: string; simulated: boolean }[]
}
export type Message = ManagerMessage | Reply

export type ChatInfo = { id: string; title: string; updated: string; approved: boolean }
export type Chat = { id: string; title: string; messages: Message[] }

export type Outgoing = {
  text?: string
  quote?: Quote
  filters?: Filters
  choice?: number
  press?: { action: 'approve' | 'use_bill'; bill?: string }
}
