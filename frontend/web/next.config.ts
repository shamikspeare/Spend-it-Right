import type { NextConfig } from 'next'

// The page passes /api on to the co-pilot's web service, so the browser only ever talks to one address.
const API = process.env.API_URL ?? 'http://127.0.0.1:8000'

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
