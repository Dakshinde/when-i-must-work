import { useState } from 'react'
export function PageHeading({ title, subtitle, children }) { return <div className="page-heading"><div><h2>{title}</h2>{subtitle&&<p>{subtitle}</p>}</div>{children}</div> }
export function PrimaryButton({ children, ...props }) { return <button className="primary-button" {...props}>{children}</button> }
export function IconButton({ label, children }) { return <button type="button" aria-label={label} className="icon-button">{children}</button> }
export function Card({ className='', children, ...props }) { return <section className={`card ${className}`} {...props}>{children}</section> }
export function StatusBadge({ status }) { return <span className={`status-badge status-${status.toLowerCase().replaceAll(' ','-')}`}>{status}</span> }
export function NavigationItem({ label, icon, active, onClick, count }) { return <button type="button" className={`navigation-item${active?' active':''}`} aria-current={active?'page':undefined} onClick={onClick}><span className="material-symbols-outlined" aria-hidden="true">{icon}</span><span>{label}</span>{count&&<span className="nav-count">{count}</span>}</button> }
