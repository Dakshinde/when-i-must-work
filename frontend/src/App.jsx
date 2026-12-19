import { useState } from 'react'
import { AppLayout } from './components/layout/AppLayout.jsx'
import { PageHeading, Card } from './components/common/ui.jsx'
import Dashboard from './pages/Dashboard.jsx'
import RosterPage from './pages/RosterPage.jsx'
import EmployeesPage from './pages/EmployeesPage.jsx'
import BrandsProcessesPage from './pages/BrandsProcessesPage.jsx'
import AvailabilityPage from './pages/AvailabilityPage.jsx'
import ConflictsPage from './pages/ConflictsPage.jsx'
const pages=['Dashboard','Monthly Roster','Employees','Brands & Processes','Availability','Conflicts']
function TemporaryPage({ page }) { return <main className="page-content"><PageHeading title={page}/><Card><p className="temporary-note">This screen will be implemented from its Stitch reference in a later iteration.</p></Card></main> }
export default function App() { const [page,setPage]=useState('Dashboard'); return <AppLayout page={page} onNavigate={setPage} context={page==='Dashboard'?'Fri 18 Dec 2026':'Dec 2026'}>{page==='Dashboard'?<Dashboard onNavigate={setPage}/>:page==='Monthly Roster'?<RosterPage/>:page==='Employees'?<EmployeesPage/>:page==='Brands & Processes'?<BrandsProcessesPage/>:page==='Availability'?<AvailabilityPage/>:page==='Conflicts'?<ConflictsPage onNavigate={setPage}/>:<TemporaryPage page={page}/>}</AppLayout> }
