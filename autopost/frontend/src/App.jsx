import React, { useCallback, useEffect, useState } from 'react'
import Overview from './pages/Overview.jsx'
import Accounts from './pages/Accounts.jsx'
import Library from './pages/Library.jsx'
import Calendar from './pages/Calendar.jsx'
import Settings from './pages/Settings.jsx'
import Logs from './pages/Logs.jsx'
import { Toasts, toast } from './components/ui.jsx'

const NAV = [
  { path: '/', label: 'Overview', icon: '◎' },
  { path: '/youtube', label: 'YouTube', icon: '▶' },
  { path: '/instagram', label: 'Instagram', icon: '◉' },
  { path: '/library', label: 'Video Library', icon: '▦' },
  { path: '/calendar', label: 'Calendar', icon: '▤' },
  { path: '/settings', label: 'Automation', icon: '⚙' },
  { path: '/logs', label: 'Activity Logs', icon: '≡' },
]

export function navigate(path) {
  window.history.pushState({}, '', path)
  window.dispatchEvent(new PopStateEvent('popstate'))
}

export default function App() {
  const [path, setPath] = useState(window.location.pathname)
  useEffect(() => {
    const onPop = () => setPath(window.location.pathname)
    window.addEventListener('popstate', onPop)
    return () => window.removeEventListener('popstate', onPop)
  }, [])

  // OAuth result banner (?oauth=ok|error&message=...)
  useEffect(() => {
    const q = new URLSearchParams(window.location.search)
    if (q.get('oauth')) {
      toast(q.get('message') || '', q.get('oauth') === 'ok' ? 'success' : 'error')
      window.history.replaceState({}, '', window.location.pathname)
    }
  }, [path])

  const go = useCallback((p) => (e) => { e.preventDefault(); navigate(p) }, [])
  let page
  if (path.startsWith('/youtube')) page = <Accounts platform="youtube" key="yt" />
  else if (path.startsWith('/instagram')) page = <Accounts platform="instagram" key="ig" />
  else if (path.startsWith('/library')) page = <Library />
  else if (path.startsWith('/calendar')) page = <Calendar />
  else if (path.startsWith('/settings')) page = <Settings />
  else if (path.startsWith('/logs')) page = <Logs />
  else page = <Overview />

  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="brand"><span className="brand-mark">▶</span> AutoPost</div>
        <nav>
          {NAV.map((n) => {
            const active = n.path === '/' ? path === '/' : path.startsWith(n.path)
            return (
              <a key={n.path} href={n.path} onClick={go(n.path)} className={active ? 'active' : ''}>
                <span className="nav-icon">{n.icon}</span>{n.label}
              </a>
            )
          })}
        </nav>
        <div className="sidebar-foot">YouTube Data API v3 · Instagram Graph API</div>
      </aside>
      <main className="content">{page}</main>
      <Toasts />
    </div>
  )
}
