import { getEmployees } from './dashboard.js'
import { getAvailabilityForDay, getPlannedLeaves } from './availability.js'
import { getBrandConfigs } from './brandProcesses.js'

const reportDate = '2026-12-18'

export function getConflicts(extraAssignments = {}) {
  const employees = getEmployees()
  const configs = getBrandConfigs()
  const conflicts = []
  configs.filter(brand => brand.isActive).forEach(brand => brand.processes.filter(process => process.isActive).forEach(process => {
    const assigned = employees.filter(person => person.brand === brand.name && person.process === process.code)
    if (!assigned.length) return
    const extras = extraAssignments[`${brand.name}:${process.code}`] || []
    const available = assigned.filter(person => !getAvailabilityForDay(person.id, reportDate)).length + extras.length
    if (assigned.length >= process.minStaff && available < process.minStaff) conflicts.push({
      id: `gap:${brand.name}:${process.code}`, severity: 'gap', brand: brand.name, process: process.code,
      date: reportDate, required: process.minStaff, available,
      explanation: `${assigned.filter(person => getAvailabilityForDay(person.id, reportDate)).map(person => `${person.name} (${person.id}) is unavailable`).join('; ')}.`,
    })
  }))
  getPlannedLeaves().filter(leave => leave.status === 'Approved' && leave.start > reportDate).forEach(leave => {
    const employee = employees.find(person => person.id === leave.employeeId)
    if (!employee) return
    const process = configs.find(brand => brand.name === employee.brand)?.processes.find(item => item.code === employee.process)
    if (!process || !process.isActive) return
    conflicts.push({ id: `leave:${leave.id}`, severity: 'warning', brand: employee.brand, process: employee.process,
      date: leave.start, required: process.minStaff,
      available: employees.filter(person => person.brand === employee.brand && person.process === employee.process && !getAvailabilityForDay(person.id, leave.start)).length,
      explanation: `${employee.name} (${employee.id}) has approved leave on ${new Date(`${leave.start}T12:00:00`).toLocaleDateString('en-GB',{day:'numeric',month:'short'})}.`, employeeId: employee.id })
  })
  return conflicts
}
