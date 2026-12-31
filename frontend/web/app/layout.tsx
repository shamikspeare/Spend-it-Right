import type { Metadata, Viewport } from 'next'
import '@fontsource-variable/inter'
import '@fontsource-variable/space-grotesk'
import './globals.css'

export const metadata: Metadata = {
  title: 'Spend It Right',
  description: 'Say what you are launching and what you can spend. Get a creator plan you can question, change and approve.',
}
export const viewport: Viewport = { width: 'device-width', initialScale: 1 }

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
