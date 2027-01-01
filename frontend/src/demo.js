export const SOURCE = 'Build an online store with 50 products and UPI payments. Our budget is ₹25,000. Launch by 15 January, but the manager says 25 January. We will provide product photos. Do not include customer login. Make it modern and fast.'
export const REPLY = 'The final launch date is 25 January. Use a minimal blue-and-white design. Include Home, Products, Cart, Checkout and Contact pages. Mobile browsing and successful UPI payments must work before final approval.'
const row=(id,title,category,status,quote,detail,question='',priority='Medium',source=1)=>({id,title,category,status,quote,detail,question,priority,source})
export const ORIGINAL=[
 row('scope','Online store','Scope','Confirmed','Build an online store','The client explicitly requested an online store.'),
 row('catalog','Product catalogue','Deliverables','Confirmed','50 products','The catalogue must contain 50 products.'),
 row('payments','UPI payments','Deliverables','Confirmed','UPI payments','The requested payment method is explicitly stated.'),
 row('budget','Project budget','Budget','Confirmed','Our budget is ₹25,000','The client provided a budget of ₹25,000.'),
 row('content','Product photos','Responsibility','Confirmed','We will provide product photos','The client will provide product photos.'),
 row('login','Customer login exclusion','Constraint','Confirmed','Do not include customer login','Customer login is explicitly out of scope.'),
 row('launch','Launch date','Timeline','Conflict','Launch by 15 January, but the manager says 25 January','Two conflicting dates appear in the same request.','Which launch date is final: 15 or 25 January?','High'),
 row('design','Design direction','Design','Unclear','modern','The desired visual style is subjective.','Which color palette or visual references should we use?'),
 row('speed','Performance target','Quality','Unclear','fast','No measurable performance target is stated.','What measurable load-time or performance target should we meet?'),
 row('pages','Page scope','Scope','Missing','','Page list is not stated.','Which pages and sections are required?','High'),
 row('accept','Acceptance criteria','Quality','Missing','','The client has not defined what must work before approval.','What must work before the client approves the project?','High'),
]
const CLARIFIED={
 launch:row('launch','Launch date','Timeline','Confirmed','The final launch date is 25 January','The reply resolves the conflicting launch dates.','','High',2),
 design:row('design','Design direction','Design','Confirmed','Use a minimal blue-and-white design','The visual direction was clarified.','','Medium',2),
 pages:row('pages','Page scope','Scope','Confirmed','Include Home, Products, Cart, Checkout and Contact pages','The client clarified the page scope.','','High',2),
 accept:row('accept','Acceptance criteria','Quality','Confirmed','Mobile browsing and successful UPI payments must work before final approval','The reply provides acceptance checks.','','High',2),
}
export const updatedRows=applied=>ORIGINAL.map(r=>applied&&CLARIFIED[r.id]?CLARIFIED[r.id]:r)
export const confirmedRows=rows=>rows.filter(r=>r.status==='Confirmed')
export const openRows=rows=>rows.filter(r=>r.status!=='Confirmed').sort((a,b)=>({High:0,Medium:1,Low:2}[a.priority]??3)-({High:0,Medium:1,Low:2}[b.priority]??3)||Number(b.status==='Conflict')-Number(a.status==='Conflict'))
export const counts=rows=>Object.fromEntries(['Confirmed','Unclear','Missing','Conflict'].map(s=>[s,rows.filter(r=>r.status===s).length]))
export const quoteMatches=(row,applied)=>Boolean(row.quote&&(row.source===1?SOURCE:applied?REPLY:'').includes(row.quote))
export function makeBrief(rows){
 const out=['E-COMMERCE PROJECT','Draft for client review • Prepared sample','']
 for(const [title,cats] of [['CONFIRMED SCOPE',['Scope','Deliverables']],['COMMERCIAL TERMS',['Budget','Timeline']],['RESPONSIBILITIES & CONSTRAINTS',['Responsibility','Constraint']],['DESIGN & ACCEPTANCE',['Design','Quality']]]){
  const rr=confirmedRows(rows).filter(r=>cats.includes(r.category));if(rr.length)out.push(title,...rr.map(r=>'• '+r.quote+' [M'+r.source+']'),'')
 }
 out.push('OPEN DECISIONS',...openRows(rows).map(r=>'• '+r.title+': To be confirmed. '+r.question),'','Review every item before client approval. Exact quotation matching does not guarantee semantic accuracy.')
 return out.join('\n')
}
