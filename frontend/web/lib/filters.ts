import type { Filters, Understood } from './types'

export type FilterKey = keyof Filters
export type Option = { value: string; label: string; hint?: string; shown: string }

// "shown" is the wording the co-pilot uses for the same value, so a filter follows what the manager says in the chat.
export const FILTERS: { key: FilterKey; label: string; any: string; icon: 'play' | 'pin' | 'person'; note?: string; options: Option[] }[] = [
  {
    key: 'ads', label: 'Ad length', any: 'Any', icon: 'play',
    options: [
      { value: 'youtube_short', label: 'Short', hint: 'A YouTube Short', shown: 'YouTube Short' },
      { value: 'short_mention', label: 'Shout-out', hint: 'A quick mention in a video', shown: 'shout-out in a video' },
      { value: 'segment', label: 'Segment', hint: 'A sponsored part of a video', shown: 'sponsored segment in a video' },
      { value: 'full_video', label: 'Full video', hint: 'The whole video is about you', shown: 'full video' },
    ],
  },
  {
    key: 'language', label: 'Region', any: 'All India', icon: 'pin',
    note: 'Chosen by the language of the videos. YouTube does not publish where viewers live.',
    options: [
      { value: 'hi', label: 'Hindi', hint: 'All India', shown: 'Hindi' },
      { value: 'en', label: 'English', hint: 'All India', shown: 'English' },
      { value: 'ta', label: 'Tamil', hint: 'Tamil Nadu', shown: 'Tamil' },
      { value: 'te', label: 'Telugu', hint: 'Andhra Pradesh, Telangana', shown: 'Telugu' },
      { value: 'ml', label: 'Malayalam', hint: 'Kerala', shown: 'Malayalam' },
      { value: 'kn', label: 'Kannada', hint: 'Karnataka', shown: 'Kannada' },
      { value: 'mr', label: 'Marathi', hint: 'Maharashtra', shown: 'Marathi' },
      { value: 'bn', label: 'Bengali', hint: 'West Bengal', shown: 'Bengali' },
      { value: 'gu', label: 'Gujarati', hint: 'Gujarat', shown: 'Gujarati' },
      { value: 'or', label: 'Odia', hint: 'Odisha', shown: 'Odia' },
      { value: 'pa', label: 'Punjabi', hint: 'Punjab', shown: 'Punjabi' },
    ],
  },
  {
    key: 'audience', label: 'Audience', any: 'Everyone', icon: 'person',
    note: 'Estimated from video titles.',
    options: [
      { value: 'kids', label: 'Kids', shown: 'kids' },
      { value: 'students', label: 'Students', shown: 'students' },
      { value: 'young_adults', label: 'Young adults', shown: 'young adults' },
      { value: 'families', label: 'Families', shown: 'families' },
      { value: 'professionals', label: 'Working professionals', shown: 'working professionals' },
      { value: 'patients', label: 'People with a health concern', shown: 'people with a health concern' },
    ],
  },
]

/** The filter values behind what the co-pilot understood so far. */
export function fromUnderstood(rows: Understood[] = []): Filters {
  const out: Filters = {}
  for (const f of FILTERS) {
    const said = rows.find((r) => r.field === f.key)?.value.split(', ') ?? []
    out[f.key] = f.options.filter((o) => said.includes(o.shown)).map((o) => o.value)
  }
  return out
}

/** The button's text: "Tamil", or "Tamil +2" for several. */
export function summary(key: FilterKey, values: string[] = []) {
  const f = FILTERS.find((x) => x.key === key)!
  const names = f.options.filter((o) => values.includes(o.value)).map((o) => o.label)
  return names.length === 0 ? f.any : names[0] + (names.length > 1 ? ` +${names.length - 1}` : '')
}

/** A filter change in words, for the manager's side of the chat. */
export function describe(filters: Filters) {
  return FILTERS.filter((f) => filters[f.key])
    .map((f) => `${f.label}: ${f.options.filter((o) => filters[f.key]!.includes(o.value)).map((o) => o.label).join(', ') || f.any}`)
    .join('. ')
}
