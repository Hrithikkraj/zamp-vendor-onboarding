import { useEffect, useState } from 'react'

export type Page = 'dashboard' | 'new' | 'run' | 'vendors'
export type Route = { page: Page; runId?: number }

export function parseHash(hash: string): Route {
  const value = ((hash || '#/').replace(/^#/, '') || '/').split('?')[0]
  if (value === '/' || value === '') return { page: 'dashboard' }
  if (value === '/new') return { page: 'new' }
  if (value === '/vendors') return { page: 'vendors' }
  const match = /^\/run\/(\d+)\/?$/.exec(value)
  if (match) return { page: 'run', runId: Number(match[1]) }
  return { page: 'run' }
}

export function navigate(path: string) {
  window.location.hash = path
}

export function useRoute() {
  const [route, setRoute] = useState<Route>(() => parseHash(window.location.hash))
  useEffect(() => {
    const onHash = () => setRoute(parseHash(window.location.hash))
    window.addEventListener('hashchange', onHash)
    return () => window.removeEventListener('hashchange', onHash)
  }, [])
  return route
}
