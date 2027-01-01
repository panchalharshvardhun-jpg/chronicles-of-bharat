import React, { useEffect, useState } from 'react'
import { api, fmt } from '../api.js'
import { Badge, Field, Modal, PlatformDot, run, toast } from './ui.jsx'

const EDITABLE = ['draft', 'awaiting_approval', 'queued', 'failed']
const CATEGORIES = { '1': 'Film & Animation', '10': 'Music', '17': 'Sports', '19': 'Travel & Events', '20': 'Gaming', '22': 'People & Blogs', '23': 'Comedy', '24': 'Entertainment', '25': 'News & Politics', '26': 'Howto & Style', '27': 'Education', '28': 'Science & Technology' }

function toLocalInput(iso) {
  return iso ? iso.slice(0, 16) : ''
}

export default function PubEditor({ pubId, onClose, onChanged }) {
  const [p, setP] = useState(null)
  const [form, setForm] = useState({})
  const [busy, setBusy] = useState(false)
  const [thumbKey, setThumbKey] = useState(Date.now())

  const load = async () => {
    const data = await api.get(`/api/publications/${pubId}`)
    setP(data)
    setForm({
      title: data.title, description: data.description, tags: (data.tags || []).join(', '),
      hashtags: (data.hashtags || []).join(' '), category_id: data.category_id, caption: data.caption,
      cta: data.cta, visibility: data.visibility, scheduled_at: toLocalInput(data.scheduled_local),
      thumbnail_mode: data.thumbnail_mode, thumbnail_text: data.thumbnail_text, frame_time: data.frame_time,
    })
    setThumbKey(Date.now())
  }
  useEffect(() => { load() }, [pubId]) // eslint-disable-line react-hooks/exhaustive-deps

  if (!p) return <Modal title="Loading…" onClose={onClose}><div className="muted">Loading…</div></Modal>
  const editable = EDITABLE.includes(p.status)
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })
  const yt = p.platform === 'youtube'

  const act = async (fn, msg) => {
    setBusy(true)
    try { await run(fn, msg); await load(); onChanged && onChanged() } catch { /* toast shown */ } finally { setBusy(false) }
  }

  const save = () => act(() => api.patch(`/api/publications/${p.id}`, {
    ...(yt ? { title: form.title, description: form.description, category_id: form.category_id, visibility: form.visibility,
      tags: form.tags.split(',').map((t) => t.trim()).filter(Boolean) } : { caption: form.caption }),
    hashtags: form.hashtags.split(/[\s,]+/).map((t) => t.replace(/^#/, '')).filter(Boolean),
    cta: form.cta,
    scheduled_at: form.scheduled_at || 'auto',
    thumbnail_mode: form.thumbnail_mode,
    thumbnail_text: form.thumbnail_text,
    frame_time: Number(form.frame_time),
  }), 'Saved')

  const uploadThumb = (e) => {
    const f = e.target.files[0]
    if (!f) return
    const fd = new FormData(); fd.append('file', f)
    act(() => api.upload(`/api/publications/${p.id}/thumbnail/upload`, fd), 'Thumbnail uploaded')
  }

  const tagLen = form.tags ? form.tags.split(',').map((t) => t.trim()).filter(Boolean).join(',').length : 0

  return (
    <Modal wide onClose={onClose} title={<span><PlatformDot platform={p.platform} /> {p.account_name} · <span className="muted">{p.video_name}</span></span>}>
      <div className="editor">
        <div className="editor-main">
          <div className="row gap wrap">
            <Badge status={p.status} />
            {p.dry_run && <span className="chip">dry-run</span>}
            {p.remote_url && <a href={p.remote_url} target="_blank" rel="noreferrer">Open on {yt ? 'YouTube' : 'Instagram'} ↗</a>}
            <span className="muted">metadata: {p.metadata_source || '—'}</span>
          </div>
          {p.last_error && <div className="alert error">{p.last_error}</div>}
          {!editable && <div className="alert info">This publication is {p.status}; metadata can no longer be changed here.</div>}

          {yt ? (
            <>
              <Field label="Title" max={100} count={form.title?.length || 0}>
                <input value={form.title || ''} onChange={set('title')} disabled={!editable} />
              </Field>
              <Field label="Description" max={5000} count={form.description?.length || 0}>
                <textarea rows={6} value={form.description || ''} onChange={set('description')} disabled={!editable} />
              </Field>
              <Field label="Tags (comma separated)" max={500} count={tagLen}>
                <input value={form.tags || ''} onChange={set('tags')} disabled={!editable} />
              </Field>
              <div className="grid2">
                <Field label="Category">
                  <select value={form.category_id || '27'} onChange={set('category_id')} disabled={!editable}>
                    {Object.entries(CATEGORIES).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
                  </select>
                </Field>
                <Field label="Visibility">
                  <select value={form.visibility || 'public'} onChange={set('visibility')} disabled={!editable}>
                    <option value="public">Public (at the scheduled time)</option>
                    <option value="unlisted">Unlisted</option>
                    <option value="private">Private</option>
                  </select>
                </Field>
              </div>
            </>
          ) : (
            <Field label="Caption" max={2200} count={(form.caption || '').length + (form.hashtags || '').length}>
              <textarea rows={5} value={form.caption || ''} onChange={set('caption')} disabled={!editable} />
            </Field>
          )}
          <Field label="Hashtags (space separated, without #)" hint={yt ? 'Added at the end of the description.' : 'Added at the end of the caption (max 30).'}>
            <input value={form.hashtags || ''} onChange={set('hashtags')} disabled={!editable} />
          </Field>
          <Field label="Call to action">
            <input value={form.cta || ''} onChange={set('cta')} disabled={!editable} />
          </Field>
          <Field label="Publish at (app timezone)" hint="Leave empty for the account's next free slot.">
            <input type="datetime-local" value={form.scheduled_at || ''} onChange={set('scheduled_at')} disabled={!editable} />
          </Field>
        </div>

        <div className="editor-side">
          <div className={`thumb-preview ${p.shorts_ok || !yt ? 'vertical' : ''}`}>
            {p.has_thumbnail
              ? <img src={`/api/publications/${p.id}/thumbnail?k=${thumbKey}`} alt="thumbnail" />
              : <div className="muted center">No {yt ? 'thumbnail' : 'cover'} yet</div>}
          </div>
          <div className="muted small">{yt ? 'Thumbnail' : 'Reel cover'} · status: {p.thumbnail_status || '—'}</div>
          <Field label="Source">
            <select value={form.thumbnail_mode} onChange={set('thumbnail_mode')} disabled={!editable}>
              <option value="ai">Generated (image + headline)</option>
              <option value="frame">Frame from the video</option>
              <option value="manual">My own upload</option>
              <option value="none">None</option>
            </select>
          </Field>
          {form.thumbnail_mode === 'ai' && (
            <Field label="Headline"><input value={form.thumbnail_text || ''} onChange={set('thumbnail_text')} disabled={!editable} /></Field>
          )}
          {form.thumbnail_mode === 'frame' && (
            <Field label={`Frame time (s, 0–${Math.floor(p.video_duration)})`} hint="-1 = automatic">
              <input type="number" step="0.1" value={form.frame_time} onChange={set('frame_time')} disabled={!editable} />
            </Field>
          )}
          {editable && (
            <div className="row gap wrap">
              <button className="btn" disabled={busy} onClick={() => act(() => api.post(`/api/publications/${p.id}/thumbnail`), 'Thumbnail rebuilt')}>Rebuild</button>
              <label className="btn">Upload image<input type="file" accept="image/*" hidden onChange={uploadThumb} /></label>
            </div>
          )}
          <dl className="meta">
            <dt>Scheduled</dt><dd>{fmt.slot(p.scheduled_local)} {p.auto_slot ? <span className="chip">auto slot</span> : null}</dd>
            <dt>Published</dt><dd>{fmt.dateTime(p.published_at)}</dd>
            <dt>Attempts</dt><dd>{p.attempts}{p.next_attempt_at ? ` · next ${fmt.dateTime(p.next_attempt_at)}` : ''}</dd>
          </dl>
        </div>
      </div>

      <footer className="modal-foot">
        <div className="row gap wrap">
          {editable && <button className="btn" disabled={busy} onClick={() => act(() => api.post(`/api/publications/${p.id}/regenerate-metadata`), 'Metadata regenerated')}>Regenerate with AI</button>}
          {['draft', 'awaiting_approval', 'queued'].includes(p.status) && <button className="btn danger-ghost" disabled={busy} onClick={() => act(() => api.post(`/api/publications/${p.id}/cancel`), 'Cancelled')}>Cancel</button>}
          {['failed', 'simulated', 'cancelled'].includes(p.status) && <button className="btn" disabled={busy} onClick={() => act(() => api.post(`/api/publications/${p.id}/retry`), 'Re-queued')}>Retry / re-queue</button>}
        </div>
        <div className="row gap">
          {editable && <button className="btn" disabled={busy} onClick={save}>Save</button>}
          {['draft', 'awaiting_approval', 'queued'].includes(p.status) && (
            <button className="btn" disabled={busy} onClick={() => { if (confirm('Publish this now instead of at its slot?')) act(() => api.post(`/api/publications/${p.id}/publish-now`), 'Publishing now') }}>Publish now</button>
          )}
          {['draft', 'awaiting_approval'].includes(p.status) && (
            <button className="btn primary" disabled={busy} onClick={async () => { await save(); act(() => api.post(`/api/publications/${p.id}/approve`), 'Approved') }}>Save & approve</button>
          )}
        </div>
      </footer>
    </Modal>
  )
}

export function PubRow({ p, onOpen, showAccount = true, showVideo = false }) {
  return (
    <div className="pub-row" onClick={() => onOpen(p.id)}>
      <PlatformDot platform={p.platform} />
      <div className="pub-when">{fmt.slot(p.scheduled_local)}</div>
      <div className="pub-title">
        <div className="ellipsis">{p.title || <span className="muted">(metadata pending)</span>}</div>
        <div className="muted small ellipsis">{showAccount && p.account_name}{showVideo && p.video_name ? ` · ${p.video_name}` : ''}</div>
      </div>
      {p.status === 'uploading' && <div className="progress"><span style={{ width: `${Math.round((p.progress || 0) * 100)}%` }} /></div>}
      <Badge status={p.status} />
    </div>
  )
}

export { toast }
