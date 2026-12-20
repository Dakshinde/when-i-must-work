import { useEffect, useMemo, useState } from 'react'
import { apiGet, apiPost, apiPatch } from '../services/api.js'
import { PageHeading } from '../components/common/ui.jsx'
import './RosterPage.css'
import RosterActionBar from '../components/roster/RosterActionBar.jsx'
import Toast from '../components/common/Toast.jsx'

const brands=['boAt','Mamaearth','Noise','Lenskart','The Souled Store','Wakefit','SUGAR Cosmetics','Minimalist']
const processColors={CS:'cs',ACC:'acc',RET:'ret',NDR:'ndr'}
const states=['ASSIGNED','OFF','LEAVE','HOLIDAY','GAP','UNASSIGNED']
const monthNames=['January','February','March','April','May','June','July','August','September','October','November','December']

function mapEmployees(data) {
  return data
    .filter(employee => employee.is_active)
    .map(employee => ({
      id: employee.id,
      name: employee.name,
      pod: employee.pod_name || 'No Pod',
      employeeCode: employee.employee_code,
    }))
}

function mapRosterToSchedule(roster) {
  const schedule = {}

  if (!roster) return schedule

  const statusMap = {
    Assigned: 'ASSIGNED',
    'Weekly Off': 'OFF',
    'Planned Leave': 'LEAVE',
    'Public Holiday': 'HOLIDAY',
    Unassigned: 'UNASSIGNED',
  }

  for (const entry of roster.entries) {
    const employeeId = entry.employee_id
    const day = Number(entry.work_date.slice(8, 10))

    if (!schedule[employeeId]) {
      schedule[employeeId] = {}
    }

    schedule[employeeId][day] = {
      state: statusMap[entry.status] || 'UNASSIGNED',
      brand: entry.brand_name,
      process: entry.process_name,
      brandProcessId: entry.brand_process_id,
      entryId: entry.id,
    }
  }

  return schedule
}

function RosterToolbar({
  year, month, setYear, setMonth,
  view, setView, pod, setPod, onGenerate
}) {
  return (
    <section className="roster-toolbar">
      <div className="roster-controls">
        <select aria-label="Month selector" value={month} onChange={e => setMonth(Number(e.target.value))}>
          {monthNames.map((name, i) => (
            <option value={i} key={name}>{name}</option>
          ))}
        </select>

        <select aria-label="Year selector" value={year} onChange={e => setYear(Number(e.target.value))}>
          {[2026, 2027].map(y => <option key={y}>{y}</option>)}
        </select>

        <div className="view-switch" role="group" aria-label="View selector">
          <button className={view === 'monthly' ? 'selected' : ''} onClick={() => setView('monthly')}>Monthly</button>
          <button className={view === 'weekly' ? 'selected' : ''} onClick={() => setView('weekly')}>Weekly</button>
        </div>

        <select aria-label="Filter by Pod" value={pod} onChange={e => setPod(e.target.value)}>
          <option value="all">All Pods (32)</option>
          {['Alpha', 'Beta', 'Gamma', 'Delta'].map(name => (
            <option key={name} value={`Pod ${name}`}>Pod {name} (8)</option>
          ))}
        </select>
      </div>

      <div className="roster-actions">
        <button className="secondary-action" onClick={onGenerate}>
          <span className="material-symbols-outlined">auto_awesome</span>
          Generate Roster
        </button>
      </div>
    </section>
  )
}

function RosterLegend(){return <section className="roster-legend"><div><b>Brands:</b>{brands.map(name=><span key={name} className={`legend-brand brand-${name.toLowerCase().replaceAll(' ','-')}`}>{name.toUpperCase()}</span>)}</div><div><b>Process:</b>{Object.entries(processColors).map(([name,cls])=><span key={name} className="legend-process"><i className={`process-dot ${cls}`}/>{name}</span>)}</div><div className="state-legend"><span><i className="off-state"/>Off</span><span><i className="leave-state"/>Leave</span><span><i className="holiday-state"/>Holiday</span><span><i className="gap-state"/>Gap</span><span><i className="unassigned-state"/>Unassigned</span></div></section>}
function RosterDateHeader({day,year,month}){const date=new Date(year,month,day);const today=year===2026&&month===11&&day===18;const holiday=day===25;return <th className={`roster-date${today?' today':''}${holiday?' public-holiday':''}`}><span>{date.toLocaleDateString('en',{weekday:'short'}).toUpperCase()}</span><b>{day}</b>{(day===18||day===21)&&<i className="gap-marker" title="Coverage gap"/>}</th>}
function RosterEmployeeCell({employee}){return <th scope="row" className="roster-employee"><b>{employee.name}</b><span>{employee.pod}</span></th>}
function RosterAssignmentCell({entry,onClick}){const content=entry.state==='ASSIGNED'?<><b>{entry.brand}</b><span className="assignment-process"><i className={`process-dot ${processColors[entry.process]}`}/>{entry.process}</span></>:<span>{({OFF:'OFF',LEAVE:'LEAVE',HOLIDAY:'HOLIDAY',GAP:'GAP',UNASSIGNED:'—'})[entry.state]}</span>;return <td className={`roster-cell-wrap state-${entry.state.toLowerCase()}`}>{entry.state==='HOLIDAY'?<div className="roster-cell holiday-cell">{content}</div>:<button type="button" className={`roster-cell ${entry.state==='ASSIGNED'?`brand-${entry.brand.toLowerCase().replaceAll(' ','-')}`:''}`} onClick={onClick}>{content}</button>}</td>}
function RosterGrid({employees,schedule,year,month,view,pod,onEdit,weekStart}){const daysCount=new Date(year,month+1,0).getDate();const days=useMemo(()=>Array.from({length:daysCount},(_,i)=>i+1).filter(day=>view==='monthly'||day>=weekStart&&day<weekStart+7),[daysCount,view,weekStart]);const people=employees.filter(person=>pod==='all'||person.pod===pod);return <section aria-label="Monthly Roster Grid" className="roster-grid-card"><div className="roster-scroll"><table className="roster-table"><thead><tr><th className="roster-corner">Employee / Pod</th>{days.map(day=><RosterDateHeader key={day} day={day} year={year} month={month}/>)}</tr></thead><tbody>{people.map(employee=><tr key={employee.id}><RosterEmployeeCell employee={employee}/>{days.map(day=><RosterAssignmentCell key={day} entry={schedule[employee.id]?.[day]||{state:'UNASSIGNED'}} onClick={()=>onEdit(employee,day)}/>)}</tr>)}</tbody></table></div></section>}

function RosterEditDialog({ edit, brandProcesses = [], onClose, onSave }) {
  const [brandProcessId, setBrandProcessId] = useState('')

  useEffect(() => {
    if (edit) {
      setBrandProcessId(
        String(edit.entry?.brandProcessId || brandProcesses[0]?.id || '')
      )
    }
  }, [edit, brandProcesses])

  if (!edit) return null

  const selected = brandProcesses.find(
    item => item.id === Number(brandProcessId)
  )

  return (
    <div
      className="dialog-backdrop"
      onMouseDown={e => e.target === e.currentTarget && onClose()}
    >
      <section
        role="dialog"
        aria-modal="true"
        aria-labelledby="roster-edit-title"
        className="roster-dialog"
      >
        <div className="dialog-heading">
          <div>
            <h3 id="roster-edit-title">Edit Daily Assignment</h3>
            <p>
              {edit.employee.name} ({edit.employee.pod}) — {edit.day}{' '}
              {monthNames[edit.month]} {edit.year}
            </p>
          </div>
          <button aria-label="Close editor" onClick={onClose}>×</button>
        </div>

        <label>
          Brand & Process
          <select
            value={brandProcessId}
            onChange={e => setBrandProcessId(e.target.value)}
          >
            {brandProcesses.map(item => (
              <option key={item.id} value={item.id}>
                {item.brand_name} — {item.process_name}
              </option>
            ))}
          </select>
        </label>

        {selected && (
          <p>
            Minimum staffing: {selected.min_staff}
          </p>
        )}

        <footer>
          <button className="secondary-action" onClick={onClose}>
            Cancel
          </button>
          <button
            className="publish-action"
            disabled={!brandProcessId}
            onClick={() => onSave(Number(brandProcessId))}
          >
            Save Assignment
          </button>
        </footer>
      </section>
    </div>
  )
}

export default function RosterPage() {
  const [year, setYear] = useState(2026)
  const [month, setMonth] = useState(11)
  const [view, setView] = useState('monthly')
  const [weekStart, setWeekStart] = useState(14)
  const [pod, setPod] = useState('all')

  const [employees, setEmployees] = useState([])
  const [brandProcesses, setBrandProcesses] = useState([])
  const [roster, setRoster] = useState(null)
  const [schedule, setSchedule] = useState({})
  const [edit, setEdit] = useState(null)

  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [toast, setToast] = useState(null)

  async function loadRoster() {
    setLoading(true)
    setError('')

    try {
      const [employeeData, brandProcessData, rosterData] = await Promise.all([
        apiGet('/employees'),
        apiGet('/brand-processes'),
        apiGet(`/rosters?year=${year}&month=${month + 1}`),
      ])

      const activeEmployees = mapEmployees(employeeData)
      setEmployees(activeEmployees)

      const activeBrandProcesses = brandProcessData.filter(item => item.is_active)
      setBrandProcesses(activeBrandProcesses)

      setRoster(rosterData)
      setSchedule(mapRosterToSchedule(rosterData))
    } catch (requestError) {
      setError(requestError.message || 'Unable to load roster.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadRoster()
  }, [year, month])

  useEffect(() => {
    const openContext = event => {
      const date = new Date(`${event.detail.date}T12:00:00`)
      setYear(date.getFullYear())
      setMonth(date.getMonth())
      setWeekStart(Math.max(1, date.getDate() - ((date.getDay() + 6) % 7)))
      setView('weekly')
    }

    window.addEventListener('roster-context', openContext)
    return () => window.removeEventListener('roster-context', openContext)
  }, [])

  const validation = useMemo(() => {
    const gaps = roster?.issues?.filter(
      issue => issue.issue_type === 'COVERAGE_GAP' && !issue.is_resolved
    ).length || 0

    return {
      gaps,
      valid: roster?.status === 'Validated' && gaps === 0,
    }
  }, [roster])

  function changeMonth(next) {
    const date = new Date(year, month + next, 1)
    setYear(date.getFullYear())
    setMonth(date.getMonth())
  }


  async function generateRoster() {
  try {
    const result = await apiPost('/rosters/generate', {
      year,
      month: month + 1,
    })

    setToast({
      type: 'success',
      message: `Roster version ${result.version} generated successfully.`,
    })

    await loadRoster()
  } catch (requestError) {
    setToast({
      type: 'error',
      message: requestError.message,
    })
  }
}

async function validateCurrentRoster() {
  if (!roster) return

  try {
    const result = await apiPost(
      `/rosters/${roster.roster_id}/validate`
    )

    setToast({
      type: result.summary.unresolved_errors ? 'warning' : 'success',
      message: result.summary.unresolved_errors
        ? `Validation found ${result.summary.unresolved_errors} unresolved errors.`
        : 'Roster validation successful.',
    })

    await loadRoster()
  } catch (requestError) {
    setToast({
      type: 'error',
      message: requestError.message,
    })
  }
}

async function publish() {
  if (!roster) {
    setToast({
      type: 'warning',
      message: 'Generate a roster before publishing.',
    })
    return
  }

  try {
    const result = await apiPost(
      `/rosters/${roster.roster_id}/publish`
    )

    setToast({
      type: 'success',
      message: `Roster version ${result.version} published successfully.`,
    })

    await loadRoster()
  } catch (requestError) {
    setToast({
      type: 'error',
      message: requestError.message,
    })
  }
}

async function saveEntry(brandProcessId) {
  if (!edit?.entry?.entryId) {
    setToast({
      type: 'error',
      message: 'Roster entry not found.',
    })
    return
  }

  try {
    await apiPatch(
      `/rosters/${roster.roster_id}/entries/${edit.entry.entryId}`,
      {
        employee_id: edit.employee.id,
        brand_process_id: brandProcessId,
      }
    )

    setEdit(null)

    setToast({
      type: 'success',
      message: 'Assignment updated successfully.',
    })

    await loadRoster()
  } catch (requestError) {
    setToast({
      type: 'error',
      message: requestError.message || 'Unable to update assignment.',
    })
  }
}


  return (
    <main className="page-content roster-page">
      <div className="roster-title-row">
        <PageHeading
          title="Monthly Roster"
          subtitle="Build, review and publish employee assignments for the selected month."
        />
        <div className="month-stepper">
          <button aria-label="Previous month" onClick={() => changeMonth(-1)}>‹</button>
          <b>{monthNames[month]} {year}</b>
          <button aria-label="Next month" onClick={() => changeMonth(1)}>›</button>
        </div>
      </div>

      {loading ? (
        <p className="empty-state">Loading monthly roster…</p>
      ) : error ? (
        <p className="empty-state" role="alert">{error}</p>
      ) : (
        <>
          <RosterToolbar
            year={year}
            month={month}
            setYear={setYear}
            setMonth={setMonth}
            view={view}
            setView={setView}
            pod={pod}
            setPod={setPod}

            onGenerate={generateRoster}

          />

          <RosterLegend />

          {!roster && (
            <p className="empty-state">
              No roster exists for {monthNames[month]} {year}. Generate one to get started.
            </p>
          )}

          <RosterGrid
            employees={employees}
            schedule={schedule}
            year={year}
            month={month}
            view={view}
            pod={pod}
            weekStart={weekStart}
            onEdit={(employee, day) =>
              setEdit({
                employee,
                day,
                entry: schedule[employee.id]?.[day],
                year,
                month,
              })
            }
          />

          {roster && (
            <div className="roster-actions">
              <button className="secondary-action" onClick={validateCurrentRoster}>
                Validate Roster
              </button>
              <span>Version {roster.version} · {roster.status}</span>
            </div>
          )}
        </>
      )}


      <RosterActionBar
        roster={roster}
        validation={validation}
        onValidate={validateCurrentRoster}
        onPublish={publish}
      />

      <Toast
        toast={toast}
        onDismiss={() => setToast(null)}
      />

      <RosterEditDialog
      edit={edit}
      brandProcesses={brandProcesses}
      onClose={() => setEdit(null)}
      onSave={saveEntry}
      />
    </main>
  )
}
