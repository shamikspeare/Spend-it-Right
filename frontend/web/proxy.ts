import { NextResponse, type NextRequest } from 'next/server'

// Optional lock for the hosted page. Off unless SITE_PASSWORD is set; then the browser asks for it once (any user name works).
export function proxy(request: NextRequest) {
  const wanted = process.env.SITE_PASSWORD
  if (!wanted) return NextResponse.next()
  const [kind, code] = (request.headers.get('authorization') ?? '').split(' ')
  if (kind === 'Basic' && code) {
    const given = Buffer.from(code, 'base64').toString('utf8')
    if (given.slice(given.indexOf(':') + 1) === wanted) return NextResponse.next()
  }
  return new NextResponse('This page needs a password.', { status: 401, headers: { 'WWW-Authenticate': 'Basic realm="Spend It Right"' } })
}
