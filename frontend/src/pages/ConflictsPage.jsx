import { useMemo, useState } from 'react'
import { getEmployees } from '../data/dashboard.js'
import { getConflicts } from '../data/conflicts.js'
import { getAvailabilityForDay } from '../data/availability.js'
import { PageHeading } from '../components/common/ui.jsx'
import './ConflictsPage.css'

const dateLabel = value => new Date(`${value}T12:00:00`).toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' })
const brandClass = name => name.toLowerCase().replaceAll(' ', '-')

function ConflictArticle({ conflict, onAssign, onNavigate }) {
  const [details, setDetails] = useState(false)
  const [employeeId, setEmployeeId] = useState('')
  const employees = getEmployees()
  const eligible = employees.filter(person => person.qualifiedProcesses.includes(conflict.process) && !getAvailabilityForDay(person.id, conflict.date))
  const gap = conflict.severity === 'gap'
  return <article className={`conflict-article ${gap ? 'conflict-gap' : 'conflict-warning'}`}>
    <div className="conflict-copy">
      <div className="conflict-tags"><span className="severity-tag">{gap ? 'Mandatory Coverage Gap' : 'Warning'}</span><span className={`conflict-brand brand-${brandClass(conflict.brand)}`}>{conflict.brand}</span><span className="conflict-process"><i className={`process-dot ${conflict.process.toLowerCase()}`}/>{conflict.process}</span><time>{dateLabel(conflict.date)}</time></div>
      <p>Required: <strong>{conflict.required}</strong> · Available: <strong className="available-count">{conflict.available}</strong> — {conflict.explanation}</p>
      {details && <div className="conflict-details"><b>Coverage detail</b><span>{gap ? `${conflict.required - conflict.available} additional available ${conflict.required - conflict.available === 1 ? 'specialist is' : 'specialists are'} needed for ${conflict.brand} ${conflict.process}.` : 'Review the roster before this leave date to confirm coverage.'}</span></div>}
      {gap && eligible.length > 0 && <div className="conflict-assign"><label htmlFor={`assign-${conflict.id}`}>Assign specialist</label><select id={`assign-${conflict.id}`} value={employeeId} onChange={event => setEmployeeId(event.target.value)}><option value="">Choose eligible employee</option>{eligible.map(person => <option key={person.id} value={person.id}>{person.name} ({person.id})</option>)}</select><button className="conflict-secondary" disabled={!employeeId} onClick={() => onAssign(conflict, employeeId)}>Assign Specialist</button></div>}
    </div>
    <div className="conflict-actions"><button className="conflict-detail-button" onClick={() => setDetails(value => !value)}>{details ? 'Hide details' : 'View details'}</button><button className={gap ? 'conflict-primary' : 'conflict-secondary'} onClick={() => onNavigate(conflict)}>{gap ? 'Resolve in Roster' : 'Review in Roster'}</button></div>
  </article>
}

export default function ConflictsPage({ onNavigate }) {
  const [extraAssignments, setExtraAssignments] = useState({})
  const [resolved, setResolved] = useState([])
  const [severity, setSeverity] = useState('all')
  const [brand, setBrand] = useState('all')
  const current = useMemo(() => getConflicts(extraAssignments), [extraAssignments])
  const all = [...current.map(item => resolved.some(done => done.id === item.id) ? { ...item, severity: 'resolved', ...resolved.find(done => done.id === item.id) } : item), ...resolved.filter(done => !current.some(item => item.id === done.id)).map(done => ({ ...done, severity: 'resolved' }))]
  const filtered = all.filter(item => (severity === 'all' || item.severity === severity) && (brand === 'all' || item.brand === brand))
  const counts = { gap: all.filter(item => item.severity === 'gap').length, warning: all.filter(item => item.severity === 'warning').length, resolved: all.filter(item => item.severity === 'resolved').length }
  function assign(conflict, employeeId) {
    const key = `${conflict.brand}:${conflict.process}`
    setExtraAssignments(value => ({ ...value, [key]: [...(value[key] || []), employeeId] }))
    setResolved(value => [...value, { ...conflict, available: conflict.available + 1, explanation: `Coverage restored by assigning ${getEmployees().find(person => person.id === employeeId)?.name}.` }])
  }
  function goToRoster(conflict) {
    onNavigate('Monthly Roster')
    window.setTimeout(() => window.dispatchEvent(new CustomEvent('roster-context', { detail: conflict })), 0)
  }
  return <main className="page-content conflicts-page">
    <div className="conflicts-heading"><PageHeading title="Scheduling Conflicts & Coverage Gaps" subtitle="December 2026 validation report — Resolve mandatory coverage gaps before publishing"/><div className="conflict-summary"><span className="summary-gap"><i/> {counts.gap} Mandatory Gaps</span><span className="summary-warning"><i/> {counts.warning} Warnings</span><span className="summary-resolved"><i/> {counts.resolved} Resolved</span></div></div>
    <div className="conflict-filters"><label>Severity<select value={severity} onChange={event => setSeverity(event.target.value)}><option value="all">All severities</option><option value="gap">Mandatory gaps</option><option value="warning">Warnings</option><option value="resolved">Resolved</option></select></label><label>Brand<select value={brand} onChange={event => setBrand(event.target.value)}><option value="all">All brands</option>{[...new Set(all.map(item => item.brand))].map(name => <option key={name}>{name}</option>)}</select></label></div>
    <section aria-label="Conflict items" className="conflict-list">{filtered.map(conflict => conflict.severity === 'resolved' ? <article key={conflict.id} className="conflict-article conflict-resolved"><div className="conflict-copy"><div className="conflict-tags"><span className="severity-tag">Resolved</span><span className={`conflict-brand brand-${brandClass(conflict.brand)}`}>{conflict.brand}</span>{conflict.process&&<span className="conflict-process">{conflict.process}</span>}<time>{dateLabel(conflict.date)}</time></div><p>Required: <strong>{conflict.required}</strong> · Available: <strong>{conflict.available}</strong> — {conflict.explanation}</p></div><span className="verified-label">Verified</span></article> : <ConflictArticle key={conflict.id} conflict={conflict} onAssign={assign} onNavigate={goToRoster}/>)}{filtered.length === 0 && <p className="conflict-empty">No conflicts match these filters.</p>}</section>
  </main>
}
