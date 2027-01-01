import React, { useState } from 'react'
import { api, fmt } from '../api.js'
import { navigate } from '../App.jsx'
import PubEditor, { PubRow } from '../components/PubEditor.jsx'
import { Card, Empty, Stat, run, useData } from '../components/ui.jsx'

export default function Overview() {
  const { data: d, reload } = useData(() => api.get('/api/dashboard'), [], 15000)
  const { data: pending, reload: reloadPending } = useData(() => api.get('/api/publications?status=awaiting_approval&limit=50'), [], 15000)
  const [open, setOpen] = useState(null)
  const refresh = () => { reload(); reloadPending() }
  if (!d) return <div className="page"><h1>Overview</h1><div className="muted">Loading…</div></div>
  const q = d.quota.youtube
  return (
    <div className="page">
      <div className="page-head">
        <h1>Overview</h1>
        <button className="btn" onClick={() => run(() => api.post('/api/worker/run'), 'Worker ran').then(refresh)}>Run worker now</button>
      </div>

      {d.dry_run && <div className="alert warn"><b>Dry-run mode is on.</b> Everything runs except the real uploads, so nothing reaches YouTube or Instagram. Turn it off in <a href="/settings" onClick={(e) => { e.preventDefault(); navigate('/settings') }}>Automation Settings</a> once you have tested.</div>}
      {d.needs_attention.map((a) => (
        <div key={a.id} className="alert error"><b>{a.name}</b> needs to be reconnected ({a.platform}). {a.auth_error}</div>
      ))}
      {!d.worker.running && <div className="alert error">The background worker is not running: scheduled posts will not go out.</div>}

      <div className="stats">
        <Stat label="YouTube channels" value={d.youtube_channels} tone="yt" />
        <Stat label="Instagram accounts" value={d.instagram_accounts} tone="ig" />
        <Stat label="Videos in library" value={d.videos} />
        <Stat label="Awaiting publication" value={d.awaiting_publication} hint={d.awaiting_approval ? `${d.awaiting_approval} need approval` : null} />
        <Stat label="Scheduled" value={d.scheduled} />
        <Stat label="Published" value={d.published} tone="ok" />
        <Stat label="Failed" value={d.failed} tone={d.failed ? 'bad' : ''} />
      </div>

      <div className="grid-2">
        <Card title={`Needs approval (${pending?.length || 0})`} actions={pending?.length ? (
          <button className="btn primary small" onClick={() => { if (confirm(`Approve all ${pending.length}?`)) run(() => api.post('/api/publications/approve', { ids: pending.map((p) => p.id) }), 'Approved').then(refresh) }}>Approve all</button>
        ) : null}>
          {pending?.length ? pending.map((p) => <PubRow key={p.id} p={p} onOpen={setOpen} />) : <Empty>Nothing waiting for approval.</Empty>}
        </Card>
        <Card title="Upcoming">
          {d.upcoming.length ? d.upcoming.map((p) => <PubRow key={p.id} p={p} onOpen={setOpen} />) : <Empty>No posts scheduled. Add videos in the Video Library and assign them to accounts.</Empty>}
        </Card>
      </div>

      <div className="grid-2">
        <Card title="Recent activity" actions={<a href="/logs" onClick={(e) => { e.preventDefault(); navigate('/logs') }}>All logs →</a>}>
          <ul className="activity">
            {d.recent_activity.map((l) => (
              <li key={l.id} className={`lv-${l.level}`}><span className="dot" /><span className="msg">{l.message}</span><span className="muted small">{fmt.ago(l.ts)}</span></li>
            ))}
            {!d.recent_activity.length && <Empty>No activity yet.</Empty>}
          </ul>
        </Card>
        <Card title="API quota today">
          <div className="quota">
            <div className="row between"><span>YouTube (shared by all channels)</span><span>{q.used.toLocaleString()} / {q.limit.toLocaleString()} units</span></div>
            <div className="bar"><span style={{ width: `${Math.min(100, (q.used / q.limit) * 100)}%` }} /></div>
            <div className="muted small">About {q.uploads_left_today} more uploads today at {q.upload_cost} units each · resets {q.resets}</div>
            <div className="row between" style={{ marginTop: 14 }}><span>Instagram</span><span>{d.quota.instagram.per_account_limit} posts / 24 h per account</span></div>
          </div>
          <div className="muted small" style={{ marginTop: 10 }}>Approval mode: <b>{d.approval_required ? 'on' : 'off'}</b> · Worker last ran {d.worker.last_tick ? fmt.ago(new Date(d.worker.last_tick * 1000).toISOString()) : 'never'}</div>
        </Card>
      </div>
      {open && <PubEditor pubId={open} onClose={() => setOpen(null)} onChanged={refresh} />}
    </div>
  )
}
