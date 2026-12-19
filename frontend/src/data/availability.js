import { todayAssignments } from './dashboard.js'
let leaves=[
 {id:'LV-101',employeeId:'EMP-104',start:'2026-12-18',end:'2026-12-18',reason:'Personal leave',status:'Approved'},
 {id:'LV-102',employeeId:'EMP-106',start:'2026-12-18',end:'2026-12-18',reason:'Personal leave',status:'Approved'},
 {id:'LV-103',employeeId:'EMP-112',start:'2026-12-21',end:'2026-12-22',reason:'Family commitment',status:'Approved'},
 {id:'LV-104',employeeId:'EMP-110',start:'2026-12-29',end:'2026-12-30',reason:'',status:'Pending'},
]
let holidays=[
 {id:'PH-1',name:'Christmas Day',date:'2026-12-25',type:'Gazetted Holiday'},
 {id:'PH-2',name:'Republic Day',date:'2027-01-26',type:'National Holiday'},
 {id:'PH-3',name:'Holi',date:'2027-03-04',type:'Gazetted Holiday'},
]
let version=0;const listeners=new Set();const notify=()=>{version++;listeners.forEach(listener=>listener())}
export const subscribeAvailability=listener=>{listeners.add(listener);return()=>listeners.delete(listener)}
export const getAvailabilityVersion=()=>version
export const getPlannedLeaves=()=>leaves
export const getPublicHolidays=()=>holidays
export function savePlannedLeave(leave){if(leave.id)leaves=leaves.map(item=>item.id===leave.id?leave:item);else leaves=[...leaves,{...leave,id:`LV-${Date.now()}`}];notify()}
export function cancelPlannedLeave(id){leaves=leaves.map(leave=>leave.id===id?{...leave,status:'Cancelled'}:leave);notify()}
export function savePublicHoliday(holiday){if(holiday.id)holidays=holidays.map(item=>item.id===holiday.id?holiday:item);else holidays=[...holidays,{...holiday,id:`PH-${Date.now()}`}];notify()}
export function deletePublicHoliday(id){holidays=holidays.filter(holiday=>holiday.id!==id);notify()}
export function getAvailabilityForDay(employeeId,isoDate){const employee=todayAssignments.find(person=>person.id===employeeId);if(!employee)return null;const weekday=new Date(`${isoDate}T12:00:00`).toLocaleDateString('en-US',{weekday:'long'});if(employee.weeklyOff===weekday)return 'OFF';if(leaves.some(leave=>leave.employeeId===employeeId&&leave.status==='Approved'&&leave.start<=isoDate&&leave.end>=isoDate))return 'LEAVE';return null}
