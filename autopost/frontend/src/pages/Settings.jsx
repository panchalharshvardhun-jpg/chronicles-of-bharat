import React, { useEffect, useState } from 'react'
import { api } from '../api.js'
import ScheduleEditor from '../components/ScheduleEditor.jsx'
import { Card, Field, Toggle, run, useData } from '../components/ui.jsx'

export default function Settings() {
  const { data, reload } = useData(() => api.get('/api/settings'), [])
  const { data: oauth } = useData(() => api.get('/api/oauth/status'), [])
  const { data: accounts } = useData(() => api.get('/api/accounts'), [])
  const [local, setLocal] = useState(null)
  useEffect(() => { if (data) setLocal(structuredClone(data.settings)) }, [data])
  if (!local) return <div className="page"><h1>Automation Settings</h1><div className="muted">Loading…</div></div>

  const put = (key, value, msg = 'Saved') => run(() => api.put(`/api/settings/${key}`, value), msg).then(reload)
  const upd = (key, field, value) => setLocal({ ...local, [key]: { ...local[key], [field]: value } })
  const { ai, thumbnails: th, youtube: yt, instagram: ig, library: lib } = local

  return (
    <div className="page">
      <div className="page-head"><h1>Automation Settings</h1></div>

      <div className="grid-2">
        <Card title="Safety">
          <Toggle checked={local.dry_run} label={<span><b>Dry-run mode</b>: simulate everything, upload nothing</span>}
            onChange={(v) => { if (!v && !confirm('Turn off dry-run? Approved posts will really be uploaded and published.')) return; put('dry_run', v, v ? 'Dry-run on' : 'Dry-run off: live publishing') }} />
          <Toggle checked={local.approval_required} label={<span><b>Manual approval</b>: nothing is published until you approve it</span>}
            onChange={(v) => put('approval_required', v)} />
          <p className="muted small">Accounts can override approval in their own settings.</p>
        </Card>
        <Card title="Global default schedule">
          <ScheduleEditor value={local.global_schedule} onSave={(s) => put('global_schedule', s, 'Schedule saved')} />
          <Field label="Timezone">
            <div className="row gap">
              <input value={local.timezone} onChange={(e) => setLocal({ ...local, timezone: e.target.value })} />
              <button className="btn small" onClick={() => put('timezone', local.timezone)}>Save</button>
            </div>
          </Field>
        </Card>
      </div>

      <div className="grid-2">
        <Card title="AI metadata (Anthropic)" actions={<button className="btn primary small" onClick={() => put('ai', ai)}>Save</button>}>
          {!oauth?.anthropic_configured && <div className="alert warn small">ANTHROPIC_API_KEY is not set: simple metadata is built from the file name and your description instead.</div>}
          <Toggle checked={ai.enabled} label="Generate metadata with AI" onChange={(v) => upd('ai', 'enabled', v)} />
          <Toggle checked={ai.use_vision} label="Let the AI look at frames from the video" onChange={(v) => upd('ai', 'use_vision', v)} />
          <div className="grid2">
            <Field label="Model"><input value={ai.model} onChange={(e) => upd('ai', 'model', e.target.value)} /></Field>
            <Field label="Language"><input value={ai.language} onChange={(e) => upd('ai', 'language', e.target.value)} /></Field>
          </div>
          <Field label="Tone"><input value={ai.tone} onChange={(e) => upd('ai', 'tone', e.target.value)} /></Field>
          <Field label="About your channels" hint="Context for every video, e.g. 'Faceless Indian history Shorts for a global audience'.">
            <textarea rows={2} value={ai.channel_context} onChange={(e) => upd('ai', 'channel_context', e.target.value)} />
          </Field>
          <Field label="Default call to action"><input value={ai.default_cta} onChange={(e) => upd('ai', 'default_cta', e.target.value)} /></Field>
        </Card>

        <Card title="Thumbnails and covers" actions={<button className="btn primary small" onClick={() => put('thumbnails', th)}>Save</button>}>
          <Field label="Default source">
            <select value={th.default_mode} onChange={(e) => upd('thumbnails', 'default_mode', e.target.value)}>
              <option value="ai">Generated (image + headline)</option><option value="frame">Frame from the video</option><option value="none">None</option>
            </select>
          </Field>
          <Field label="Image provider" hint="Built-in uses the sharpest video frame as background (free, no API). OpenAI generates a new background image (needs OPENAI_API_KEY).">
            <select value={th.provider} onChange={(e) => upd('thumbnails', 'provider', e.target.value)}>
              <option value="template">Built-in (video frame + headline)</option>
              <option value="openai" disabled={!oauth?.openai_configured}>OpenAI Images {oauth?.openai_configured ? '' : '(not configured)'}</option>
            </select>
          </Field>
          <Field label="Accent colour"><input type="color" value={th.accent_color} onChange={(e) => upd('thumbnails', 'accent_color', e.target.value)} /></Field>
          <Toggle checked={th.upload_shorts_thumbnail} label="Also send thumbnails for Shorts" onChange={(v) => upd('thumbnails', 'upload_shorts_thumbnail', v)} />
          <p className="muted small">YouTube applies API thumbnails to long videos; for Shorts the Shorts feed may still show a frame. Instagram custom covers need a public server URL (PUBLIC_BASE_URL){oauth?.public_base_url ? ` — set: ${oauth.public_base_url}` : ' — not set, Instagram picks a frame'}.</p>
        </Card>
      </div>

      <div className="grid-2">
        <Card title="YouTube defaults" actions={<button className="btn primary small" onClick={() => put('youtube', yt)}>Save</button>}>
          <div className="grid2">
            <Field label="Visibility">
              <select value={yt.default_visibility} onChange={(e) => upd('youtube', 'default_visibility', e.target.value)}>
                <option value="public">Public</option><option value="unlisted">Unlisted</option><option value="private">Private</option>
              </select>
            </Field>
            <Field label="Category id"><input value={yt.category_id} onChange={(e) => upd('youtube', 'category_id', e.target.value)} /></Field>
          </div>
          <Field label="Upload ahead (hours)" hint="Videos are uploaded this early as private and go public at the slot via YouTube's own scheduler.">
            <input type="number" min="0" max="72" value={yt.upload_lead_hours} onChange={(e) => upd('youtube', 'upload_lead_hours', Number(e.target.value))} />
          </Field>
          <Toggle checked={yt.made_for_kids} label="Made for kids" onChange={(v) => upd('youtube', 'made_for_kids', v)} />
          <Toggle checked={yt.contains_synthetic_media} label="Disclose altered/synthetic content by default" onChange={(v) => upd('youtube', 'contains_synthetic_media', v)} />
        </Card>
        <Card title="Instagram defaults" actions={<button className="btn primary small" onClick={() => put('instagram', ig)}>Save</button>}>
          <Toggle checked={ig.share_to_feed} label="Share Reels to the main feed" onChange={(v) => upd('instagram', 'share_to_feed', v)} />
          <Field label="Prepare ahead (minutes)" hint="The Reel is uploaded and processed this long before its slot, then published exactly on time.">
            <input type="number" min="5" max="600" value={ig.prepare_minutes} onChange={(e) => upd('instagram', 'prepare_minutes', Number(e.target.value))} />
          </Field>
        </Card>
      </div>

      <div className="grid-2">
        <Card title="Library and retries" actions={<button className="btn primary small" onClick={() => put('library', lib)}>Save</button>}>
          <Field label="Assign new videos automatically to">
            <div className="account-pick">
              {accounts?.map((a) => (
                <label key={a.id} className="pick">
                  <input type="checkbox" checked={lib.auto_assign_accounts.includes(a.id)} onChange={(e) => upd('library', 'auto_assign_accounts', e.target.checked ? [...lib.auto_assign_accounts, a.id] : lib.auto_assign_accounts.filter((x) => x !== a.id))} />
                  <span className={`pdot ${a.platform}`} /> {a.name}
                </label>
              ))}
            </div>
          </Field>
          <Field label="Retries for temporary errors"><input type="number" min="0" max="20" value={lib.max_retries} onChange={(e) => upd('library', 'max_retries', Number(e.target.value))} /></Field>
        </Card>
        <Card title="Integrations">
          <ul className="checklist">
            <li className={oauth?.google_configured ? 'ok' : 'bad'}>Google OAuth (YouTube) <code>{oauth?.google_redirect_uri}</code></li>
            <li className={oauth?.instagram_configured ? 'ok' : 'bad'}>Instagram Login <code>{oauth?.instagram_redirect_uri}</code></li>
            <li className={oauth?.anthropic_configured ? 'ok' : 'bad'}>Anthropic API (metadata)</li>
            <li className={oauth?.openai_configured ? 'ok' : 'off'}>OpenAI Images (optional)</li>
            <li className={oauth?.public_base_url ? 'ok' : 'off'}>Public URL for Instagram covers (optional)</li>
          </ul>
          <p className="muted small">Keys live in the <code>.env</code> file on the server and are never shown here. Quota: {data.static.youtube_daily_quota.toLocaleString()} YouTube units/day, {data.static.youtube_upload_cost} per upload.</p>
        </Card>
      </div>
    </div>
  )
}
