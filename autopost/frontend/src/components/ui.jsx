import React, { useCallback, useEffect, useState } from 'react'
import { STATUS_LABEL } from '../api.js'

// ---------------- toasts
let pushToast = () => {}
export function toast(message, kind = 'info') { pushToast({ message, kind, id: Math.random() }) }
export function Toasts() {
  const [items, setItems] = useState([])
  useEffect(() => {
    pushToast = (t) => {
      setItems((xs) => [...xs, t])
      setTimeout(() => setItems((xs) => xs.filter((x) => x.id !== t.id)), t.kind === 'error' ? 9000 : 4500)
    }
  }, [])
  return <div className="toasts">{items.map((t) => <div key={t.id} className={`toast ${t.kind}`}>{t.message}</div>)}</div>
}

// ---------------- data hook
export function useData(loader, deps = [], intervalMs = 0) {
  const [data, setData] = useState(null)
  const [error, setError] = useState(null)
  const reload = useCallback(async () => {
    try { setData(await loader()); setError(null) } catch (e) { setError(e.message) }
  }, deps) // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    reload()
    if (!intervalMs) return
    const t = setInterval(reload, intervalMs)
    return () => clearInterval(t)
  }, [reload, intervalMs])
  return { data, error, reload, setData }
}

export async function run(fn, success) {
  try {
    const r = await fn()
    if (success) toast(success, 'success')
    return r
  } catch (e) {
    toast(e.message, 'error')
    throw e
  }
}

// ---------------- small components
export function Badge({ status }) {
  return <span className={`badge st-${status}`}>{STATUS_LABEL[status] || status}</span>
}

export function PlatformDot({ platform }) {
  return <span className={`pdot ${platform}`} title={platform} />
}

export function Stat({ label, value, tone, hint }) {
  return (
    <div className={`stat ${tone || ''}`}>
      <div className="stat-value">{value ?? '—'}</div>
      <div className="stat-label">{label}</div>
      {hint && <div className="stat-hint">{hint}</div>}
    </div>
  )
}

export function Card({ title, actions, children, className = '' }) {
  return (
    <section className={`card ${className}`}>
      {(title || actions) && <header className="card-head"><h3>{title}</h3><div className="card-actions">{actions}</div></header>}
      {children}
    </section>
  )
}

export function Modal({ title, onClose, children, wide }) {
  useEffect(() => {
    const onKey = (e) => e.key === 'Escape' && onClose()
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [onClose])
  return (
    <div className="modal-bg" onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
      <div className={`modal ${wide ? 'wide' : ''}`}>
        <header className="modal-head"><h3>{title}</h3><button className="icon-btn" onClick={onClose}>✕</button></header>
        <div className="modal-body">{children}</div>
      </div>
    </div>
  )
}

export function Toggle({ checked, onChange, label, disabled }) {
  return (
    <label className={`toggle ${disabled ? 'disabled' : ''}`}>
      <input type="checkbox" checked={!!checked} disabled={disabled} onChange={(e) => onChange(e.target.checked)} />
      <span className="track"><span className="thumb" /></span>
      {label && <span>{label}</span>}
    </label>
  )
}

export function Field({ label, hint, children, count, max }) {
  return (
    <label className="field">
      <span className="field-label">{label}{max ? <em className={count > max ? 'over' : ''}>{count}/{max}</em> : null}</span>
      {children}
      {hint && <span className="field-hint">{hint}</span>}
    </label>
  )
}

export function Empty({ children }) {
  return <div className="empty">{children}</div>
}
