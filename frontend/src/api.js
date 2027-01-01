export async function api(path,body,accessCode=""){
 const options=body===undefined?{cache:'no-store'}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body),cache:'no-store'}
 if(accessCode&&(path==='analyze'||path==='reply')) options.headers['X-BriefReady-Access']=accessCode
 let response
 try {response=await fetch('/api/'+path,options)} catch {throw new Error('Backend is not reachable. Start BriefReady with the Python server.')}
 if(!response.headers.get('content-type')?.includes('application/json') && !(path==='pdf'&&response.ok)) throw new Error('Backend is not connected. Start BriefReady with the Python server.')
 if(!response.ok){let data;try{data=await response.json()}catch{};throw new Error(typeof data?.detail==='string'?data.detail:'Request failed. Check the input and retry.')}
 return path==='pdf'?response.blob():response.json()
}
export function liveRows(data){
 return data.result.requirements.map(r=>({id:r.id,title:r.title,category:r.category,status:r.conflict?'Conflict':r.status,quote:r.verified?r.evidence:'',detail:[r.description,r.validation_note].filter(Boolean).join(' '),question:r.question,priority:r.priority,source:r.verified?Number(r.source_id.replace(/^M/,'')):null,verified:r.verified}))
}
export function saveBlob(blob,filename){const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download=filename;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)}
