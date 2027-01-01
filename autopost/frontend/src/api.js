async function request(method, url, body, isForm = false) {
  const opts = { method, headers: {} }
  if (body !== undefined) {
    if (isForm) opts.body = body
    else {
      opts.headers['Content-Type'] = 'application/json'
      opts.body = JSON.stringify(body)
    }
  }
  const res = await fetch(url, opts)
  const text = await res.text()
  let data = null
  try { data = text ? JSON.parse(text) : null } catch { data = text }
  if (!res.ok) {
    const msg = (data && data.detail) ? (typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail)) : `${res.status} ${res.statusText}`
    throw new Error(msg)
  }
  return data
}

export const api = {
  get: (u) => request('GET', u),
  post: (u, b) => request('POST', u, b ?? {}),
  put: (u, b) => request('PUT', u, b),
  patch: (u, b) => request('PATCH', u, b),
  del: (u) => request('DELETE', u),
  upload: (u, form) => request('POST', u, form, true),
}

export const fmt = {
  dateTime(iso) {
    if (!iso) return '—'
    const d = new Date(iso)
    return d.toLocaleString(undefined, { weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })
  },
  // show the wall-clock time of a "local" ISO string (with offset) as written, i.e. in the app timezone
  slot(iso) {
    if (!iso) return '—'
    const [date, rest] = iso.split('T')
    const d = new Date(date + 'T12:00:00')
    return `${d.toLocaleDateString(undefined, { weekday: 'short', day: 'numeric', month: 'short' })} ${rest.slice(0, 5)}`
  },
  ago(iso) {
    if (!iso) return ''
    const s = (Date.now() - new Date(iso).getTime()) / 1000
    if (s < 60) return 'just now'
    if (s < 3600) return `${Math.floor(s / 60)} min ago`
    if (s < 86400) return `${Math.floor(s / 3600)} h ago`
    return `${Math.floor(s / 86400)} d ago`
  },
  duration(sec) {
    if (!sec && sec !== 0) return ''
    const m = Math.floor(sec / 60), s = Math.round(sec % 60)
    return `${m}:${String(s).padStart(2, '0')}`
  },
  bytes(n) {
    if (!n) return '0 B'
    const u = ['B', 'KB', 'MB', 'GB']; let i = 0
    while (n >= 1024 && i < u.length - 1) { n /= 1024; i++ }
    return `${n.toFixed(i ? 1 : 0)} ${u[i]}`
  },
}

export const STATUS_LABEL = {
  draft: 'Preparing', awaiting_approval: 'Needs approval', queued: 'Queued', uploading: 'Uploading',
  processing: 'Processing', scheduled: 'Scheduled', published: 'Published', simulated: 'Dry run',
  failed: 'Failed', cancelled: 'Cancelled',
}

export const DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
