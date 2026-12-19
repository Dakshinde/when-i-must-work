const pods = ['Pod Alpha', 'Pod Beta', 'Pod Gamma', 'Pod Delta']
const names = [
  'Rahul Sharma', 'Priya Patel', 'Amit Verma', 'Sneha Deshmukh', 'Arjun Mehta', 'Siddharth Rao', 'Neha Shah', 'Diya Nair',
  'Karan Malhotra', 'Anjali Menon', 'Vikram Iyer', 'Aditya Saxena', 'Ishita Banerjee', 'Nikhil Sengupta', 'Shreya Chatterjee', 'Pooja Joshi',
  'Rohan Kulkarni', 'Meera Krishnan', 'Pranav Reddy', 'Kavya Hegde', 'Tanvi Gupta', 'Manish Tiwari', 'Ritu Choudhary', 'Varun Bhatia',
  'Aarav Mehta', 'Diya Shah', 'Kabir Nair', 'Isha Kapoor', 'Dev Malhotra', 'Mira Joshi', 'Yash Rao', 'Zoya Khan',
]
const assignments = [
  ['boAt','CS'],['boAt','CS'],['boAt','CS'],['boAt','RET'],['boAt','RET'],
  ['Mamaearth','CS'],['Mamaearth','CS'],['Mamaearth','ACC'],
  ['Noise','ACC'],['Noise','ACC'],['Lenskart','NDR'],['Lenskart','NDR'],
  ['The Souled Store','CS'],['The Souled Store','CS'],['Wakefit','CS'],['Wakefit','CS'],
  ['SUGAR Cosmetics','RET'],['SUGAR Cosmetics','RET'],['Minimalist','CS'],['Minimalist','CS'],
  ['boAt','ACC'],['Mamaearth','NDR'],['Noise','CS'],['Lenskart','CS'],
  ['The Souled Store','NDR'],['Wakefit','NDR'],['SUGAR Cosmetics','CS'],['Minimalist','ACC'],
  ['boAt','NDR'],['Mamaearth','RET'],['Noise','NDR'],['Lenskart','RET'],
]
const statusFor = index => index === 3 || index === 5 ? 'On Leave' : index >= 27 && index <= 29 ? 'Weekly Off' : 'Working'
export const todayAssignments = names.map((name,index) => ({
  id: `EMP-${String(101+index).padStart(3,'0')}`,
  name,
  pod: pods[Math.floor(index/8)],
  brand: assignments[index][0],
  process: assignments[index][1],
  status: statusFor(index),
}))

const coverageTargets = [
  ['boAt','CS',3], ['boAt','RET',2], ['Mamaearth','CS',2], ['Noise','ACC',2],
  ['Lenskart','NDR',2], ['The Souled Store','CS',2], ['Wakefit','CS',2],
  ['SUGAR Cosmetics','RET',2], ['Minimalist','CS',2],
]
export const coverage = coverageTargets.map(([brand,process,required]) => {
  const active = todayAssignments.filter(person => person.brand === brand && person.process === process && person.status === 'Working').length
  const gap = Math.max(required-active,0)
  return { brand, process, active, required, gap }
})

export const dashboardSummary = todayAssignments.reduce((summary, person) => {
  summary[person.status] += 1
  return summary
}, { Working: 0, 'Weekly Off': 0, 'On Leave': 0 })


const podLeads = Object.fromEntries(pods.map(pod => [pod, todayAssignments.find(person => person.pod === pod)?.name]))
const days = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday']
todayAssignments.forEach((person,index) => Object.assign(person, {
  lead: podLeads[person.pod],
  weeklyOff: person.weeklyOff || days[index % days.length],
  assignedBrands: [person.brand, ...(index % 3 === 0 ? [['boAt','Mamaearth','Noise','Lenskart','The Souled Store','Wakefit','SUGAR Cosmetics','Minimalist'][(index+1)%8]] : [])],
  qualifiedProcesses: [person.process, ...(index % 4 === 0 ? [['CS','ACC','RET','NDR'][(index+1)%4]] : [])],
}))

const employeeListeners = new Set()
let employeeVersion = 0
const notifyEmployeeChange = () => { employeeVersion += 1; employeeListeners.forEach(listener => listener()) }
export const subscribeEmployees = listener => { employeeListeners.add(listener); return () => employeeListeners.delete(listener) }
export const getEmployeeVersion = () => employeeVersion
export const getEmployees = () => todayAssignments
export function updateEmployeeEligibility(id, field, value) {
  const employee = todayAssignments.find(person => person.id === id)
  if (!employee || !['assignedBrands','qualifiedProcesses'].includes(field)) return
  employee[field] = employee[field].includes(value) ? employee[field].filter(item => item !== value) : [...employee[field], value]
  notifyEmployeeChange()
}
export function addEmployee(employee) {
  todayAssignments.push(employee)
  notifyEmployeeChange()
}
export function updateEmployeeWeeklyOff(id, weeklyOff) {
  const employee = todayAssignments.find(person => person.id === id)
  if (!employee) return
  employee.weeklyOff = weeklyOff
  notifyEmployeeChange()
}
