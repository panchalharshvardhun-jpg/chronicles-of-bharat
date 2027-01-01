import React, { useState } from 'react'
import { api, fmt } from '../api.js'
import PubEditor, { PubRow } from '../components/PubEditor.jsx'
import ScheduleEditor from '../components/ScheduleEditor.jsx'
import { Card, Empty, Field, Modal, Toggle, run, useData } from '../components/ui.jsx'

const META = {
  youtube: { title: 'YouTube channels', noun: 'channel', start: '/api/oauth/google/start', configured: 'google_configured',
    redirect: 'google_redirect_uri', help: 'Google shows a channel picker: choose the channel (personal or Brand Account) to connect. Repeat for each channel.' },
  instagram: { title: 'Instagram accounts', noun: 'account', start: '/api/oauth/instagram/start', configured: 'instagram_configured',
    redirect: 'instagram_redirect_uri', help: 'Log in with the Instagram account to connect (Business or Creator). To add another account, log in with that one; each account gets its own token.' },
}

export default function Accounts({ platform }) {
  const m = META[platform]
  const { data: accounts, reload } = useData(() => api.get(`/api/accounts?platform=${platform}`), [platform], 20000)
  const { data: oauth } = useData(() => api.get('/api/oauth/status'), [])
  const [settingsFor, setSettingsFor] = useState(null)
  const [queueFor, setQueueFor] = useState(null)

  const configured = oauth?.[m.configured]
  return (
    <div className="page">
      <div className="page-head">
        <h1>{m.title}</h1>
        <a className={`btn primary ${configured ? '' : 'disabled'}`} href={configured ? m.start : undefined}>+ Connect {m.noun}</a>
      </div>
      {oauth && !configured && (
        <div className="alert warn">
          {platform === 'youtube' ? 'GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET are' : 'INSTAGRAM_APP_ID and INSTAGRAM_APP_SECRET are'} not set yet.
          Follow <code>docs/CREDENTIALS.md</code>, use this redirect URI: <code>{oauth[m.redirect]}</code>, then restart the app.
        </div>
      )}
      {configured && <p className="muted">{m.help}</p>}

      <div className="account-grid">
        {accounts?.map((a) => (
          <AccountCard key={a.id} a={a} reload={reload} onSettings={() => setSettingsFor(a)} onQueue={() => setQueueFor(a)} start={m.start} />
        ))}
      </div>
      {accounts && !accounts.length && <Empty>No {m.noun}s connected yet.</Empty>}
      {settingsFor && <AccountSettings a={settingsFor} onClose={() => { setSettingsFor(null); reload() }} />}
      {queueFor && <AccountQueue a={queueFor} onClose={() => { setQueueFor(null); reload() }} />}
    </div>
  )
}

function AccountCard({ a, reload, onSettings, onQueue, start }) {
  const s = a.stats || {}
  const statusClass = { connected: 'ok', expired: 'bad', error: 'bad', disconnected: 'muted' }[a.auth_status]
  return (
    <div className={`account-card ${a.paused ? 'paused' : ''}`}>
      <div className="row gap">
        {a.profile_image ? <img className="avatar" src={a.profile_image} alt="" referrerPolicy="no-referrer" /> : <div className="avatar placeholder">{a.name[0]}</div>}
        <div className="grow">
          <div className="account-name">{a.name}</div>
          <div className="muted small">{a.handle ? (a.platform === 'instagram' ? `@${a.handle}` : a.handle) : ''} · <code>{a.external_id}</code></div>
        </div>
        <span className={`pill ${statusClass}`}>{a.auth_status}</span>
      </div>
      {a.auth_error && <div className="alert error small">{a.auth_error}</div>}
      <div className="account-stats">
        <div><b>{s.waiting}</b><span>waiting</span></div>
        <div><b>{s.scheduled}</b><span>scheduled</span></div>
        <div><b>{s.published}</b><span>published</span></div>
        <div className={s.failed ? 'bad' : ''}><b>{s.failed}</b><span>failed</span></div>
      </div>
      <div className="small">
        <div><span className="muted">Schedule:</span> {a.schedule.times.join(', ')} · {a.schedule.days.length === 7 ? 'every day' : `${a.schedule.days.length} days/week`} {a.use_global_schedule && <span className="chip">global</span>}</div>
        <div><span className="muted">Next post:</span> {fmt.slot(a.next_post)} · <span className="muted">next free slot:</span> {fmt.slot(a.next_free_slot)}</div>
      </div>
      <div className="row gap wrap account-actions">
        <Toggle checked={!a.paused} label={a.paused ? 'Paused' : 'Active'} onChange={(on) => run(() => api.post(`/api/accounts/${a.id}/${on ? 'resume' : 'pause'}`), on ? 'Resumed' : 'Paused').then(reload)} />
        <span className="grow" />
        <button className="btn small" onClick={onQueue}>Queue</button>
        <button className="btn small" onClick={onSettings}>Settings</button>
        {a.auth_status === 'connected' && <button className="btn small" onClick={() => run(() => api.post(`/api/accounts/${a.id}/test`)).then((r) => { r.ok ? alert(`Connection OK\n${JSON.stringify(r, null, 2)}`) : alert(`Connection problem: ${r.error || 'token belongs to another account'}`); reload() })}>Test</button>}
        {a.auth_status !== 'connected' && <a className="btn small primary" href={`${start}?reconnect=${a.id}`}>Reconnect</a>}
      </div>
    </div>
  )
}

function AccountQueue({ a, onClose }) {
  const { data, reload } = useData(() => api.get(`/api/publications?account_id=${a.id}&limit=200`), [a.id])
  const [open, setOpen] = useState(null)
  return (
    <Modal wide title={`${a.name}: queue and history`} onClose={onClose}>
      {data?.length ? data.map((p) => <PubRow key={p.id} p={p} onOpen={setOpen} showAccount={false} showVideo />) : <Empty>Nothing assigned to this account yet.</Empty>}
      {open && <PubEditor pubId={open} onClose={() => setOpen(null)} onChanged={reload} />}
    </Modal>
  )
}

function AccountSettings({ a, onClose }) {
  const [acc, setAcc] = useState(a)
  const [st, setSt] = useState(a.settings || {})
  const save = async (patch, msg = 'Saved') => setAcc(await run(() => api.patch(`/api/accounts/${a.id}`, patch), msg))
  const yt = a.platform === 'youtube'
  const setting = (k, v) => setSt({ ...st, [k]: v })

  return (
    <Modal wide title={`${a.name}: settings`} onClose={onClose}>
      <div className="grid-2">
        <Card title="Publishing schedule">
          <Toggle checked={acc.use_global_schedule} label="Use the global default schedule" onChange={(v) => save({ use_global_schedule: v })} />
          {!acc.use_global_schedule && (
            <div style={{ marginTop: 12 }}>
              <ScheduleEditor value={acc.custom_schedule?.times ? acc.custom_schedule : acc.schedule} onSave={(sch) => save({ schedule: sch, use_global_schedule: false }, 'Schedule saved')} />
            </div>
          )}
          {acc.use_global_schedule && <p className="muted small">Currently {acc.schedule.times.join(', ')} ({acc.schedule.times.length} per day).</p>}
        </Card>
        <Card title="Account defaults" actions={<button className="btn primary small" onClick={() => save({ settings: st })}>Save</button>}>
          <Field label="Manual approval" hint="Default follows the global setting.">
            <select value={st.approval_required === undefined ? '' : String(st.approval_required)} onChange={(e) => setting('approval_required', e.target.value === '' ? null : e.target.value === 'true')}>
              <option value="">Global default</option><option value="true">Always ask me</option><option value="false">Publish automatically</option>
            </select>
          </Field>
          {yt && (
            <>
              <Field label="Default visibility">
                <select value={st.default_visibility || ''} onChange={(e) => setting('default_visibility', e.target.value || null)}>
                  <option value="">Global default</option><option value="public">Public</option><option value="unlisted">Unlisted</option><option value="private">Private</option>
                </select>
              </Field>
              <Field label="Category id" hint="27 Education, 24 Entertainment, 22 People & Blogs, 28 Science & Tech">
                <input value={st.category_id || ''} onChange={(e) => setting('category_id', e.target.value || null)} placeholder="global default" />
              </Field>
              <Toggle checked={!!st.contains_synthetic_media} label="Disclose altered/synthetic content (realistic AI content)" onChange={(v) => setting('contains_synthetic_media', v)} />
              <Toggle checked={!!st.made_for_kids} label="Made for kids" onChange={(v) => setting('made_for_kids', v)} />
            </>
          )}
          {!yt && <Toggle checked={st.share_to_feed !== false} label="Also share Reels to the main feed" onChange={(v) => setting('share_to_feed', v)} />}
          <Field label="Extra hashtags for this account (space separated)">
            <input value={(st.default_hashtags || []).join(' ')} onChange={(e) => setting('default_hashtags', e.target.value.split(/\s+/).filter(Boolean))} />
          </Field>
        </Card>
      </div>
      <div className="danger-zone">
        <div>
          <b>Disconnect</b>
          <div className="muted small">Revokes access. The queue is kept and continues if you reconnect.</div>
        </div>
        <div className="row gap">
          {acc.auth_status !== 'disconnected'
            ? <button className="btn danger-ghost" onClick={() => confirm(`Disconnect ${a.name}?`) && run(() => api.post(`/api/accounts/${a.id}/disconnect`), 'Disconnected').then(setAcc)}>Disconnect</button>
            : <button className="btn danger" onClick={() => confirm(`Remove ${a.name} with its whole queue and history?`) && run(() => api.del(`/api/accounts/${a.id}`), 'Removed').then(onClose)}>Remove account</button>}
        </div>
      </div>
    </Modal>
  )
}
