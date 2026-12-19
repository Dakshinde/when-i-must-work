import { useEffect, useMemo, useState } from 'react'
import { apiGet } from '../services/api.js'
import { Card, PageHeading, PrimaryButton, StatusBadge } from '../components/common/ui.jsx'

const processClass = { CS: 'cs', ACC: 'acc', RET: 'ret', NDR: 'ndr' }
const brandClass = name => `brand-${(name || 'unknown').toLowerCase().replaceAll(' ', '-')}`

function SummaryCard({ title, value, caption, icon, danger = false, warning = false }) {
  return (
    <Card className={`summary-card${danger ? ' summary-danger' : ''}`}>
      <div>
        <h3>{title}</h3>
        <span className={`material-symbols-outlined ${danger ? 'danger-icon' : warning ? 'warning-icon' : ''}`}>{icon}</span>
      </div>
      <footer>
        <strong>{value}</strong>
        <small>{caption}</small>
      </footer>
    </Card>
  )
}

function Assignments({ assignments }) {
  const [pod, setPod] = useState('all')
  const [brand, setBrand] = useState('all')
  const [process, setProcess] = useState('all')

  const pods = useMemo(() => [...new Set(assignments.map(row => row.pod_name).filter(Boolean))].sort(), [assignments])
  const brands = useMemo(() => [...new Set(assignments.map(row => row.brand_name).filter(Boolean))].sort(), [assignments])
  const processes = useMemo(() => [...new Set(assignments.map(row => row.process_code).filter(Boolean))].sort(), [assignments])
  const rows = useMemo(() => assignments.filter(row =>
    (pod === 'all' || row.pod_name === pod) &&
    (brand === 'all' || row.brand_name === brand) &&
    (process === 'all' || row.process_code === process)
  ), [assignments, pod, brand, process])

  return (
    <section className="assignments-panel">
      <div className="section-toolbar">
        <div>
          <h3>Today's Assignments</h3>
          <p>Published roster · Filter specialists by pod, brand, or process</p>
        </div>
        <div className="filters">
          <select aria-label="Filter by Pod" value={pod} onChange={event => setPod(event.target.value)}>
            <option value="all">All Pods</option>
            {pods.map(value => <option key={value} value={value}>{value}</option>)}
          </select>
          <select aria-label="Filter by Brand" value={brand} onChange={event => setBrand(event.target.value)}>
            <option value="all">All Brands</option>
            {brands.map(value => <option key={value} value={value}>{value}</option>)}
          </select>
          <select aria-label="Filter by Process" value={process} onChange={event => setProcess(event.target.value)}>
            <option value="all">All Processes</option>
            {processes.map(value => <option key={value} value={value}>{value}</option>)}
          </select>
        </div>
      </div>
      <div className="table-wrap">
        <table className="assignments-table">
          <thead><tr>{['Employee', 'Pod', 'Brand', 'Process', 'Status'].map(value => <th key={value}>{value}</th>)}</tr></thead>
          <tbody>
            {rows.map(row => (
              <tr key={row.employee_id}>
                <td className="employee-name">{row.employee_name}<small className="employee-id">{row.employee_code}</small></td>
                <td>{row.pod_name || '—'}</td>
                <td>{row.brand_name ? <span className={`brand-badge ${brandClass(row.brand_name)}`}>{row.brand_name}</span> : '—'}</td>
                <td>{row.process_code ? <span className="process-label"><i className={`process-dot ${processClass[row.process_code] || ''}`} />{row.process_code}</span> : '—'}</td>
                <td><StatusBadge status={row.status} /></td>
              </tr>
            ))}
          </tbody>
        </table>
        {rows.length === 0 && <p className="empty-state">No roster entries match these filters.</p>}
      </div>
      <div className="table-footer">Showing {rows.length} of {assignments.length} roster entries</div>
    </section>
  )
}

function ValidationOverview({ issues, hasRoster, onNavigate }) {
  return (
    <section className="coverage-panel">
      <div className="coverage-heading">
        <div><h3>Roster Validation</h3><p>Unresolved issues from the published roster</p></div>
        <button type="button" onClick={() => onNavigate('Conflicts')}>View Issues</button>
      </div>
      {!hasRoster ? (
        <p className="empty-state">No published roster exists for today.</p>
      ) : issues.length === 0 ? (
        <p className="empty-state">No unresolved validation issues.</p>
      ) : (
        <div>
          {issues.map(issue => (
            <article className="coverage-row" key={issue.id}>
              <div className="coverage-info">
                <i className={`process-dot ${issue.severity === 'Error' ? 'ndr' : 'acc'}`} />
                <div><b>{issue.issue_type.replaceAll('_', ' ')}</b><small>{issue.message}</small></div>
              </div>
              <StatusBadge status={issue.severity} />
            </article>
          ))}
        </div>
      )}
    </section>
  )
}

function formatDate(value) {
  return new Intl.DateTimeFormat('en-IN', {
    weekday: 'short', day: '2-digit', month: 'short', year: 'numeric',
    timeZone: 'Asia/Kolkata',
  }).format(new Date(`${value}T12:00:00+05:30`))
}

export default function Dashboard({ onNavigate, onDateLoaded }) {
  const [dashboard, setDashboard] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const controller = new AbortController()

    async function loadDashboard() {
      setLoading(true)
      setError('')
      try {
        const data = await apiGet('/dashboard/today', { signal: controller.signal })
        setDashboard(data)
        onDateLoaded?.(formatDate(data.date))
      } catch (requestError) {
        if (requestError.name !== 'AbortError') setError(requestError.message || 'Unable to load dashboard data.')
      } finally {
        if (!controller.signal.aborted) setLoading(false)
      }
    }

    loadDashboard()
    return () => controller.abort()
  }, [onDateLoaded])

  if (loading) {
    return <main className="page-content"><PageHeading title="Today's Operations Snapshot" subtitle="Loading today's published workforce roster…" /><Card><p className="empty-state">Connecting to When I Must Work…</p></Card></main>
  }

  if (error) {
    return <main className="page-content"><PageHeading title="Today's Operations Snapshot" subtitle="Who is working today, and what are they working on?" /><Card role="alert"><p className="empty-state">Dashboard could not load: {error}. Check that the backend is running and the API is reachable.</p></Card></main>
  }

  const summary = dashboard.summary
  const hasRoster = dashboard.roster !== null

  return (
    <main className="page-content">
      <PageHeading title="Today's Operations Snapshot" subtitle="Who is working today, and what are they working on across the workforce?">
        <PrimaryButton onClick={() => onNavigate('Monthly Roster')}><span className="material-symbols-outlined">calendar_month</span>Open Monthly Roster</PrimaryButton>
      </PageHeading>
      {!hasRoster && <Card><p className="empty-state">There is no published roster for today. The dashboard only displays operational assignments from a published roster; draft schedules are not treated as confirmed work.</p></Card>}
      <section aria-label="Daily staffing summary" className="summary-grid">
        <SummaryCard title="Working Today" value={summary.working} caption={`of ${dashboard.assignments.length} roster entries`} icon="work" />
        <SummaryCard title="Weekly Off" value={summary.weekly_off} caption="From published roster" icon="weekend" />
        <SummaryCard title="On Leave" value={summary.on_leave} caption="Approved leave recorded in roster" icon="event_busy" warning />
        <SummaryCard title="Open Errors" value={summary.open_errors} caption={`${summary.warnings} warnings`} icon="error_outline" danger={summary.open_errors > 0} />
      </section>
      <div className="workspace-grid">
        <Assignments assignments={dashboard.assignments} />
        <ValidationOverview issues={dashboard.issues} hasRoster={hasRoster} onNavigate={onNavigate} />
      </div>
    </main>
  )
}
