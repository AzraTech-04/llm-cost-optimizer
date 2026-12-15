export function resolveRoutePath(pathname: string): '/' | '/optimizer' | '/report' {
  const normalizedPath = pathname.replace(/\/$/, '') || '/'
  if (/^\/reports?\/[^/]+$/i.test(normalizedPath)) return '/report'
  return normalizedPath === '/optimizer' ? '/optimizer' : '/'
}

export function getReportId(pathname: string): string | null {
  const match = pathname.match(/^\/reports?\/([^/]+)\/?$/i)
  return match?.[1] ?? null
}
