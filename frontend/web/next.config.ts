import type { NextConfig } from 'next'

// The page passes /api on to the co-pilot's web service, so the browser only ever talks to one address.
// On Vercel, API_URL is the address of the hosted backend. It is read while the page is built, so redeploy after changing it.
const given = (process.env.API_URL ?? '').trim().replace(/\/+$/, '')
const API = !given ? 'http://127.0.0.1:8000' : given.includes('://') ? given : `https://${given}`

const config: NextConfig = {
  devIndicators: false,
  turbopack: { root: __dirname },
  // The language model can take a while when its free plan makes us wait. The default limit is 30 seconds.
  experimental: { proxyTimeout: 180_000 },
  async rewrites() {
    return [{ source: '/api/:path*', destination: `${API}/api/:path*` }]
  },
}

export default config
