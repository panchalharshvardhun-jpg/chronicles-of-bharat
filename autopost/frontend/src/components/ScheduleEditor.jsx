import React, { useEffect, useState } from 'react'
import { DAYS } from '../api.js'

export default function ScheduleEditor({ value, onSave, saving, saveLabel = 'Save schedule' }) {
  const [times, setTimes] = useState(value?.times || [])
  const [days, setDays] = useState(value?.days || [0, 1, 2, 3, 4, 5, 6])
  const [newTime, setNewTime] = useState('09:00')
  useEffect(() => { setTimes(value?.times || []); setDays(value?.days || []) }, [JSON.stringify(value)]) // eslint-disable-line

  const toggleDay = (d) => setDays(days.includes(d) ? days.filter((x) => x !== d) : [...days, d].sort())
  const add = () => { if (newTime && !times.includes(newTime)) setTimes([...times, newTime].sort()) }

  return (
    <div className="schedule-editor">
      <div className="field-label">Publishing times · {times.length} per day</div>
      <div className="row gap wrap">
        {times.map((t) => (
          <span key={t} className="time-chip">{t}<button onClick={() => setTimes(times.filter((x) => x !== t))} title="remove">✕</button></span>
        ))}
        <span className="row gap-s">
          <input type="time" value={newTime} onChange={(e) => setNewTime(e.target.value)} />
          <button className="btn small" onClick={add}>Add time</button>
        </span>
      </div>
      <div className="field-label" style={{ marginTop: 12 }}>Publishing days</div>
      <div className="row gap-s wrap">
        {DAYS.map((d, i) => (
          <button key={d} className={`day ${days.includes(i) ? 'on' : ''}`} onClick={() => toggleDay(i)}>{d}</button>
        ))}
      </div>
      <div className="row" style={{ marginTop: 12 }}>
        <button className="btn primary small" disabled={saving || !times.length || !days.length} onClick={() => onSave({ times, days })}>{saveLabel}</button>
      </div>
    </div>
  )
}
