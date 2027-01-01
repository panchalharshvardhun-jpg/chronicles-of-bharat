import React, { useRef, useState } from 'react'
import { api, fmt } from '../api.js'
import PubEditor, { PubRow } from '../components/PubEditor.jsx'
import { Card, Empty, Field, Modal, PlatformDot, Toggle, run, toast, useData } from '../components/ui.jsx'

export default function Library() {
  const { data: videos, reload } = useData(() => api.get('/api/videos'), [], 20000)
  const { data: settings } = useData(() => api.get('/api/settings'), [])
  const [open, setOpen] = useState(null)
  const [uploading, setUploading] = useState([])
  const [drag, setDrag] = useState(false)
  const input = useRef()

  const uploadFiles = async (files) => {
    for (const f of files) {
      setUploading((u) => [...u, f.name])
      const fd = new FormData(); fd.append('file', f)
      try {
        await api.upload('/api/videos/upload', fd)
        toast(`Imported ${f.name}`, 'success')
      } catch (e) { toast(`${f.name}: ${e.message}`, 'error') }
      setUploading((u) => u.filter((n) => n !== f.name))
      reload()
    }
  }

  return (
    <div className="page">
      <div className="page-head">
        <h1>Video Library</h1>
        <button className="btn primary" onClick={() => input.current.click()}>+ Add videos</button>
        <input ref={input} type="file" accept="video/mp4" multiple hidden onChange={(e) => uploadFiles([...e.target.files])} />
      </div>
      <div className={`dropzone ${drag ? 'drag' : ''}`}
        onDragOver={(e) => { e.preventDefault(); setDrag(true) }} onDragLeave={() => setDrag(false)}
        onDrop={(e) => { e.preventDefault(); setDrag(false); uploadFiles([...e.dataTransfer.files].filter((f) => f.name.toLowerCase().endsWith('.mp4'))) }}>
        Drop MP4 files here, or copy them into the watch folder <code>{settings?.static.inbox_dir}</code>; they are imported automatically.
        {uploading.length > 0 && <div className="muted">Uploading: {uploading.join(', ')}…</div>}
      </div>

      <div className="video-grid">
        {videos?.map((v) => <VideoCard key={v.id} v={v} onOpen={() => setOpen(v.id)} />)}
      </div>
      {videos && !videos.length && <Empty>No videos yet.</Empty>}
      {open && <VideoDetail id={open} onClose={() => { setOpen(null); reload() }} />}
    </div>
  )
}

function VideoCard({ v, onOpen }) {
  const counts = v.publications.reduce((acc, p) => { acc[p.status] = (acc[p.status] || 0) + 1; return acc }, {})
  return (
    <div className="video-card" onClick={onOpen}>
      <div className={`video-thumb ${v.height > v.width ? 'vertical' : ''}`}>
        {v.has_preview ? <img src={`/api/videos/${v.id}/preview`} alt="" /> : <div className="muted center">no preview</div>}
        <span className="duration">{fmt.duration(v.duration)}</span>
      </div>
      <div className="video-info">
        <div className="ellipsis strong">{v.original_name}</div>
        <div className="row gap-s wrap small">
          {v.shorts_ok && <span className="chip yt">Shorts ✓</span>}
          {v.reels_ok && <span className="chip ig">Reels ✓</span>}
          <span className="muted">{v.width}×{v.height}</span>
        </div>
        <div className="row gap-s wrap small">
          {v.publications.map((p) => <PlatformDot key={p.id} platform={p.platform} />)}
          {Object.entries(counts).map(([k, n]) => <span key={k} className="muted">{n} {k.replace('_', ' ')}</span>)}
          {!v.publications.length && <span className="muted">not assigned</span>}
        </div>
      </div>
    </div>
  )
}

function VideoDetail({ id, onClose }) {
  const { data: v, reload } = useData(() => api.get(`/api/videos/${id}`), [id], 10000)
  const { data: accounts } = useData(() => api.get('/api/accounts'), [])
  const [topic, setTopic] = useState(null)
  const [selected, setSelected] = useState([])
  const [when, setWhen] = useState('')
  const [allowDup, setAllowDup] = useState(false)
  const [busy, setBusy] = useState(false)
  const [openPub, setOpenPub] = useState(null)
  if (!v) return <Modal title="Loading…" onClose={onClose}><div className="muted">Loading…</div></Modal>

  const assignedIds = new Set(v.publications.filter((p) => !['cancelled', 'failed'].includes(p.status)).map((p) => p.account_id))
  const s = v.ai_suggestions || {}
  const busyRun = async (fn, msg) => { setBusy(true); try { await run(fn, msg); await reload() } catch { /* shown */ } finally { setBusy(false) } }

  return (
    <Modal wide title={v.original_name} onClose={onClose}>
      <div className="editor">
        <div className="editor-side">
          <video className={v.height > v.width ? 'vertical' : ''} src={`/api/videos/${v.id}/file`} controls preload="metadata" />
          <dl className="meta">
            <dt>Duration</dt><dd>{fmt.duration(v.duration)}</dd>
            <dt>Size</dt><dd>{v.width}×{v.height} · {fmt.bytes(v.size_bytes)} · {v.fps} fps</dd>
            <dt>Codecs</dt><dd>{v.video_codec} / {v.audio_codec || 'no audio'}</dd>
            <dt>Shorts</dt><dd>{v.shorts_ok ? 'suitable' : 'no'}</dd>
            <dt>Reels</dt><dd>{v.reels_ok ? 'suitable' : 'no'}</dd>
          </dl>
          {v.suitability_notes.map((n) => <div key={n} className="alert warn small">{n}</div>)}
          <button className="btn danger-ghost small" onClick={() => confirm('Remove this video? If it was already assigned it is archived instead.') && run(() => api.del(`/api/videos/${v.id}`), 'Removed').then(onClose)}>Remove from library</button>
        </div>
        <div className="editor-main">
          <Card title="What is this video about?" actions={<button className="btn small" disabled={busy} onClick={() => busyRun(async () => {
            if (topic !== null) await api.patch(`/api/videos/${v.id}`, { topic })
            return api.post(`/api/videos/${v.id}/generate-metadata`)
          }, 'Metadata generated')}>{s.source ? 'Regenerate metadata' : 'Generate metadata'}</button>}>
            <Field hint="Optional. Helps the AI; frames from the video are also analysed when vision is enabled.">
              <textarea rows={2} value={topic ?? v.topic} onChange={(e) => setTopic(e.target.value)} onBlur={() => topic !== null && api.patch(`/api/videos/${v.id}`, { topic })} />
            </Field>
            {s.source && (
              <div className="suggestions small">
                <div><b>YouTube:</b> {s.youtube_title}</div>
                <div><b>Instagram:</b> {s.instagram_caption}</div>
                <div><b>Thumbnail headline:</b> {s.thumbnail_text} <span className="muted">({s.source})</span></div>
              </div>
            )}
          </Card>

          <Card title="Publish to">
            <div className="account-pick">
              {accounts?.filter((a) => a.auth_status !== 'disconnected').map((a) => {
                const assigned = assignedIds.has(a.id)
                const warn = (a.platform === 'youtube' && !v.shorts_ok) || (a.platform === 'instagram' && !v.reels_ok)
                return (
                  <label key={a.id} className={`pick ${assigned ? 'assigned' : ''}`}>
                    <input type="checkbox" disabled={assigned && !allowDup} checked={selected.includes(a.id)}
                      onChange={(e) => setSelected(e.target.checked ? [...selected, a.id] : selected.filter((x) => x !== a.id))} />
                    <PlatformDot platform={a.platform} /> {a.name} <span className="muted small">{a.platform === 'youtube' ? 'YouTube' : 'Instagram'}</span>
                    {assigned && <span className="chip">assigned</span>}
                    {warn && <span className="chip warn" title="Not ideal for this platform">check format</span>}
                    {a.paused && <span className="chip">paused</span>}
                  </label>
                )
              })}
              {accounts && !accounts.length && <Empty>Connect accounts first (YouTube / Instagram pages).</Empty>}
            </div>
            <div className="row gap wrap" style={{ marginTop: 10 }}>
              <Field label="When (optional)" hint="Empty = each account's next free slot">
                <input type="datetime-local" value={when} onChange={(e) => setWhen(e.target.value)} />
              </Field>
              <Toggle checked={allowDup} label="Allow publishing again where already assigned" onChange={setAllowDup} />
            </div>
            <button className="btn primary" disabled={busy || !selected.length} onClick={() => busyRun(() => api.post(`/api/videos/${v.id}/assign`, { account_ids: selected, scheduled_at: when || null, allow_duplicate: allowDup }), 'Assigned').then(() => setSelected([]))}>
              Assign to {selected.length || ''} account{selected.length === 1 ? '' : 's'}
            </button>
          </Card>

          <Card title="Destinations">
            {v.publications.length ? v.publications.map((p) => <PubRow key={p.id} p={p} onOpen={setOpenPub} />) : <Empty>Not assigned yet.</Empty>}
          </Card>
        </div>
      </div>
      {openPub && <PubEditor pubId={openPub} onClose={() => setOpenPub(null)} onChanged={reload} />}
    </Modal>
  )
}
