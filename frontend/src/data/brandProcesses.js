const processInfo={CS:'Customer Support',ACC:'Abandoned Cart Conversions',RET:'Retention',NDR:'Non-Delivery Report Management'}
const initial=[
 ['boAt','BOAT','#1D4ED8','Mon–Sun',true,[['CS',3],['ACC',2],['RET',2],['NDR',1]]],
 ['Mamaearth','MAMAEARTH','#15803D','Mon–Sat',false,[['CS',2],['ACC',1],['NDR',1]]],
 ['Noise','NOISE','#6D28D9','Mon–Sun',true,[['CS',2],['ACC',2],['RET',1]]],
 ['Lenskart','LENSKART','#C2410C','Mon–Sun',true,[['CS',2],['ACC',1],['NDR',2]]],
 ['The Souled Store','SOULED','#B91C1C','Mon–Sat',false,[['CS',2],['RET',1],['NDR',1]]],
 ['Wakefit','WAKEFIT','#0F766E','Mon–Sat',false,[['CS',2],['ACC',1],['NDR',1]]],
 ['SUGAR Cosmetics','SUGAR','#BE185D','Mon–Sat',false,[['CS',1],['RET',2]]],
 ['Minimalist','MINIMALIST','#14532D','Mon–Sat',false,[['CS',2],['ACC',1],['RET',1]]],
]
let configs=initial.map(([name,code,color,days,sunday,processes],i)=>({id:`BR-${i+1}`,name,code,color,isActive:true,operatingDays:days==='Mon–Sun'?[1,2,3,4,5,6,0]:[1,2,3,4,5,6],sundayOperating:sunday,holidayOperating:false,processes:processes.map(([code,minStaff])=>({code,label:processInfo[code],minStaff,isActive:true,holidayOperating:false}))}))
const listeners=new Set();let version=0
export const subscribeBrands=listener=>{listeners.add(listener);return()=>listeners.delete(listener)}
export const getBrandVersion=()=>version
export const getBrandConfigs=()=>configs
export const processOptions=processInfo
function commit(next){configs=next;version++;listeners.forEach(listener=>listener())}
export function saveBrandConfig(next){commit(configs.map(brand=>brand.id===next.id?next:brand))}
export function addBrandProcess(brandId,entry){commit(configs.map(brand=>brand.id===brandId?{...brand,processes:[...brand.processes,entry]}:brand))}
export function toggleBrandProcess(brandId,code){commit(configs.map(brand=>brand.id===brandId?{...brand,processes:brand.processes.map(entry=>entry.code===code?{...entry,isActive:!entry.isActive}:entry)}:brand))}
export function setBrandActive(brandId,isActive){commit(configs.map(brand=>brand.id===brandId?{...brand,isActive}:brand))}
