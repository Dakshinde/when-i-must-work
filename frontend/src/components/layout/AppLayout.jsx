import { Sidebar } from './Sidebar.jsx'
import { Header } from './Header.jsx'
export function AppLayout({ page, onNavigate, context, children }) { return <div className="app-shell"><Sidebar page={page} onNavigate={onNavigate}/><div className="main-column"><Header title={page} context={context}/>{children}</div></div> }
