import React, { useMemo, useState } from 'react'
import { api, DAYS } from '../api.js'
import PubEditor from '../components/PubEditor.jsx'
import { PlatformDot, useData } from '../components/ui.jsx'

const pad = (n) => String(n).padStart(2, '0')
const ymd = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`

export default function Calendar() {
  const [month, setMonth] = useState(() => { const d = new Date(); return new Date(d.getFullYear(), d.getMonth(), 1) })
  const [platform, setPlatform] = useState('')
  const [open, setOpen] = useState(null)

  const gridStart = useMemo(() => { const d = new Date(month); d.setDate(1 - ((d.getDay() + 6) % 7)); return d }, [month])
  const days = useMemo(() => Array.from({ length: 42 }, (_, i) => { const d = new Date(gridStart); d.setDate(d.getDate() + i); return d }), [gridStart])
  const start = ymd(days[0]) + 'T00:00', end = ymd(new Date(days[41].getTime() + 86400000)) + 'T00:00'
  const { data: items, reload } = useData(() => api.get(`/api/calendar?start=${start}&end=${end}${platform ? `&platform=${platform}` : ''}`), [start, end, platform], 30000)

  const byDay = useMemo(() => {
    const m = {}
    for (const p of items || []) { const k = p.scheduled_local.slice(0, 10); (m[k] = m[k] || []).push(p) }
    return m
  }, [items])
  const today = ymd(new Date())
  const shift = (n) => setMonth(new Date(month.getFullYear(), month.getMonth() + n, 1))

  return (
    <div className="page">
      <div className="page-head">
        <h1>Publishing Calendar</h1>
        <div className="row gap">
          <select value={platform} onChange={(e) => setPlatform(e.target.value)}>
            <option value="">All platforms</option><option value="youtube">YouTube</option><option value="instagram">Instagram</option>
          </select>
          <button className="btn" onClick={() => shift(-1)}>‹</button>
          <div className="month-label">{month.toLocaleDateString(undefined, { month: 'long', year: 'numeric' })}</div>
          <button className="btn" onClick={() => shift(1)}>›</button>
          <button className="btn" onClick={() => { const d = new Date(); setMonth(new Date(d.getFullYear(), d.getMonth(), 1)) }}>Today</button>
        </div>
      </div>
      <div className="calendar">
        {DAYS.map((d) => <div key={d} className="cal-head">{d}</div>)}
        {days.map((d) => {
          const k = ymd(d), list = byDay[k] || []
          return (
            <div key={k} className={`cal-day ${d.getMonth() !== month.getMonth() ? 'other' : ''} ${k === today ? 'today' : ''}`}>
              <div className="cal-date">{d.getDate()}</div>
              {list.slice(0, 6).map((p) => (
                <button key={p.id} className={`cal-item st-${p.status}`} onClick={() => setOpen(p.id)} title={`${p.account_name}: ${p.title}`}>
                  <PlatformDot platform={p.platform} /> {p.scheduled_local.slice(11, 16)} <span className="ellipsis">{p.account_name}</span>
                </button>
              ))}
              {list.length > 6 && <div className="muted small">+{list.length - 6} more</div>}
            </div>
          )
        })}
      </div>
      <div className="legend small muted">
        <span><span className="swatch st-awaiting_approval" /> needs approval</span>
        <span><span className="swatch st-queued" /> queued</span>
        <span><span className="swatch st-scheduled" /> scheduled on platform</span>
        <span><span className="swatch st-published" /> published</span>
        <span><span className="swatch st-failed" /> failed</span>
      </div>
      {open && <PubEditor pubId={open} onClose={() => setOpen(null)} onChanged={reload} />}
    </div>
  )
}
