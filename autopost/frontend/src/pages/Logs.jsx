import React, { useState } from 'react'
import { api } from '../api.js'
import { useData } from '../components/ui.jsx'

const CATEGORIES = ['', 'upload', 'retry', 'auth', 'library', 'ai', 'thumbnail', 'approval', 'schedule', 'settings', 'quota', 'system']

export default function Logs() {
  const [level, setLevel] = useState('')
  const [category, setCategory] = useState('')
  const [extra, setExtra] = useState([])
  const [expanded, setExpanded] = useState(null)
  const qs = `level=${level}&category=${category}&limit=200`
  React.useEffect(() => setExtra([]), [qs])
  const { data } = useData(() => api.get(`/api/logs?${qs}`), [qs], extra.length ? 0 : 15000)
  const rows = [...(data || []), ...extra]
  const more = async () => {
    const last = rows[rows.length - 1]
    if (last) setExtra([...extra, ...(await api.get(`/api/logs?${qs}&before_id=${last.id}`))])
  }
  return (
    <div className="page">
      <div className="page-head">
        <h1>Activity Logs</h1>
        <div className="row gap">
          <select value={level} onChange={(e) => setLevel(e.target.value)}>
            <option value="">All levels</option><option value="error">Errors</option><option value="warning,error">Warnings + errors</option><option value="success">Successes</option>
          </select>
          <select value={category} onChange={(e) => setCategory(e.target.value)}>
            {CATEGORIES.map((c) => <option key={c} value={c}>{c || 'All categories'}</option>)}
          </select>
        </div>
      </div>
      <div className="card">
        <table className="logs">
          <thead><tr><th>Time</th><th>Level</th><th>Category</th><th>Message</th></tr></thead>
          <tbody>
            {rows.map((l) => (
              <React.Fragment key={l.id}>
                <tr className={`lv-${l.level}`} onClick={() => setExpanded(expanded === l.id ? null : l.id)}>
                  <td className="nowrap">{new Date(l.ts).toLocaleString()}</td>
                  <td><span className={`lvl ${l.level}`}>{l.level}</span></td>
                  <td>{l.category}</td>
                  <td>{l.message}</td>
                </tr>
                {expanded === l.id && Object.keys(l.details || {}).length > 0 && (
                  <tr><td colSpan={4}><pre>{JSON.stringify(l.details, null, 2)}</pre></td></tr>
                )}
              </React.Fragment>
            ))}
          </tbody>
        </table>
        {rows.length >= 200 && <button className="btn" onClick={more}>Load more</button>}
      </div>
    </div>
  )
}
