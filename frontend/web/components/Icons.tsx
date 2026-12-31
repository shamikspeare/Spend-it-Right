// Line icons and small drawings from the design.
const PATHS = {
  search: <><circle cx="11" cy="11" r="6.5" /><path d="M16 16l4 4" /></>,
  edit: <path d="M4 20l1-4.500L16 4.500l3.500 3.500L8.500 19z" />,
  doc: <><path d="M6 3h8l4 4v14H6z" /><path d="M9 12h6M9 16h6" /></>,
  target: <><circle cx="12" cy="12" r="8.500" /><circle cx="12" cy="12" r="4" /></>,
  person: <><circle cx="12" cy="8" r="4" /><path d="M4.500 20c1-4.500 4-6 7.500-6s6.500 1.500 7.500 6" /></>,
  rupee: <path d="M7 4h10M7 8.500h10M7 13h3a4.500 4.500 0 0 0 0-9M7 13l7 7" />,
  tag: <><path d="M4 4h8l8 8-8 8-8-8z" /><circle cx="8.500" cy="8.500" r="1" /></>,
  play: <><rect x="3" y="5" width="18" height="14" rx="3" /><path d="M10.500 9.500l4 2.500-4 2.500z" /></>,
  eye: <><path d="M2.500 12S6 5.500 12 5.500 21.500 12 21.500 12 18 18.500 12 18.500 2.500 12 2.500 12z" /><circle cx="12" cy="12" r="2.800" /></>,
  pin: <><path d="M12 21s7-6.500 7-11.500a7 7 0 0 0-14 0C5 14.500 12 21 12 21z" /><circle cx="12" cy="9.500" r="2.300" /></>,
  down: <path d="M7 10l5 5 5-5" />,
  send: <path d="M5 12h14M13 6l6 6-6 6" />,
  flag: <path d="M6 21V4M6 5h11l-2.500 4L17 13H6" />,
  check: <path d="M5 12.500l4.500 4.500L19 7.500" />,
  close: <path d="M6 6l12 12M18 6L6 18" />,
  menu: <path d="M4 7h16M4 12h16M4 17h16" />,
  quote: <path d="M9.500 7C6.500 8 5 10.200 5 13.500V17h5v-5H7.500M18.500 7c-3 1-4.500 3.200-4.500 6.500V17h5v-5h-2.500" />,
  panel: <><rect x="3.500" y="4.500" width="17" height="15" rx="3" /><path d="M9.500 4.500v15" /></>,
  book: <><path d="M5 5.500A2.500 2.500 0 0 1 7.500 3H19v15H7.500A2.500 2.500 0 0 0 5 20.500z" /><path d="M5 20.500A2.500 2.500 0 0 0 7.500 21H19v-3" /></>,
  reply: <path d="M9 7L4 12l5 5M4 12h9a7 7 0 0 1 7 7" />,
}
export type IconName = keyof typeof PATHS

export function Icon({ name, size = 18, width = 1.7 }: { name: IconName; size?: number; width?: number }) {
  return (
    <svg className="icon" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={width} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      {PATHS[name]}
    </svg>
  )
}

const INK = '#2c2c2b'
export const COLORS = [
  { bar: '#ec8a3e', back: '#fbe4d0' },
  { bar: '#e2b43a', back: '#f9edc4' },
  { bar: '#a274cf', back: '#ece0f5' },
  { bar: '#e2719f', back: '#f9e0ea' },
  { bar: '#5b9bd0', back: '#dcebf7' },
]
const hash = (code: string) => Number(code.replace(/\D/g, '')) || 0

/** A drawn stand-in for a creator, always the same for the same code. It says nothing about the real person. */
export function Face({ code, color, size = 32 }: { code: string; color: number; size?: number }) {
  const { bar, back } = COLORS[color % COLORS.length]
  const hair = hash(code) % 4
  return (
    <svg className="face" width={size} height={size} viewBox="0 0 40 40" aria-hidden="true" style={{ background: back }}>
      {hair === 3 && <path d="M9 33C7 18 9 6.500 20 6.500S33 18 31 33z" fill={INK} />}
      <g stroke={INK} strokeWidth="1.400">
        <path d="M5 42c.8-7.500 6-10.500 11-11v-4h8v4c5 .5 10.200 3.500 11 11z" fill={bar} />
        <path d="M16.300 27v4c2 2 5.400 2 7.400 0v-4z" fill="#fff" />
        <path d="M12 17c0-5 3.500-8 8-8s8 3 8 8v4.500c0 4.500-3.500 7.500-8 7.500s-8-3-8-7.500z" fill="#fff" />
      </g>
      {hair === 0 && <path d="M11.300 19C9.500 10.500 13.500 6 20.500 6c6 0 9 4.500 8.200 12.500-.7-3.300-2-5.500-4-6.200-3.500 1.200-7.500.6-10 .9-2 1-2.800 3.300-3.400 5.800z" fill={INK} />}
      {hair === 1 && <g fill={INK}><circle cx="20" cy="5" r="3.600" /><path d="M11.300 19.500C10 11.500 14 7.500 20 7.500s10 4 8.700 12c-1.300-4-3.700-7-8.700-7s-7.400 3-8.700 7z" /></g>}
      {hair === 2 && (
        <g stroke={INK}>
          <path d="M12 17c0-6 3-9.500 8-9.500s8 3.500 8 9.500c-3-3.500-5-4.500-8-4.500s-5 1-8 4.500z" fill={INK} stroke="none" />
          <path d="M10 20C9.500 10 14 5 20 5s10.500 5 10 15" fill="none" strokeWidth="1.800" />
          <rect x="8" y="18" width="4" height="7" rx="2" fill={bar} strokeWidth="1.200" />
          <rect x="28" y="18" width="4" height="7" rx="2" fill={bar} strokeWidth="1.200" />
        </g>
      )}
      {hair === 3 && (
        <>
          <path d="M11.500 18C12 11.500 15 9 20 9s8 2.500 8.500 9c-4-1-7-3-8.500-6-1.500 3-4.500 5-8.500 6z" fill={INK} />
          <g fill="none" stroke={INK} strokeWidth="1.100"><circle cx="16.500" cy="20.500" r="2.700" /><circle cx="23.500" cy="20.500" r="2.700" /><path d="M19.200 20.500h1.600" /></g>
        </>
      )}
      <circle cx="16.600" cy="20.500" r="1" fill={INK} />
      <circle cx="23.400" cy="20.500" r="1" fill={INK} />
      <path d="M20 21l.9 2.300h-1.400M17.800 25.500c1.300 1.200 3.100 1.200 4.400 0" fill="none" stroke={INK} strokeWidth="1.100" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}

export const PhoneArt = () => (
  <svg width="50" height="50" viewBox="0 0 56 56" aria-hidden="true"><rect x="13" y="3" width="30" height="50" rx="7" fill="#e5604d" /><rect x="17" y="10" width="22" height="33" rx="2.500" fill="#fff" /><path d="M24.500 20.500v12l9.500-6z" fill="#e5604d" /><rect x="24" y="46.500" width="8" height="2.500" rx="1.200" fill="#fff" /></svg>
)
export const ReceiptArt = () => (
  <svg className="receipt" width="54" height="59" viewBox="0 0 62 68" aria-hidden="true"><g stroke={INK} strokeWidth="1.600" strokeLinejoin="round" strokeLinecap="round"><path d="M12 5h36v50l-4.500-4-4.500 4-4.500-4-4.500 4-4.500-4-4.500 4-4.500-4-4.500 4z" fill="#fff" /><path d="M19 15h13M19 23h20M19 31h16" fill="none" /><circle cx="46" cy="50" r="12" fill="#a9dcc0" /><path d="M42 45h8M42 49h8M42 53h2a4 4 0 0 0 0-8M43 53l5 4" fill="none" strokeWidth="1.400" /></g></svg>
)
