import {useState} from 'react';

function Result({children}:{children:React.ReactNode}){
 return <div className="lesson-output" aria-live="polite"><small>Simulated result</small><pre>{children}</pre></div>;
}
function Choice({label,value,onChange,options}:{label:string;value:string;onChange:(s:string)=>void;options:string[]}){
 return <label className="field">{label}<select value={value} onChange={e=>onChange(e.target.value)}>{options.map(v=><option key={v}>{v}</option>)}</select></label>;
}
function Anatomy(){
 const [status,setStatus]=useState('open'),[page,setPage]=useState('1');
 const params=new URLSearchParams({status,page});
 return <div className="lab file-lab"><h4>Build a GET request</h4><p>Fixed synthetic CRM origin; query parameters are encoded separately.</p><Choice label="Ticket status filter" value={status} onChange={setStatus} options={['open','resolved']}/><Choice label="Page number" value={page} onChange={setPage} options={['1','2','3']}/><Result>{'GET https://crm.example.test/tickets?'+params.toString()+'\nHTTP 200\n'+JSON.stringify({status,page:Number(page),tickets:[{id:101,title:'Server down'}]},null,2)}</Result><small>Response echoes the filter in this fixture; it is not a real paginated CRM.</small></div>;
}
function Methods(){
 const [ticket,setTicket]=useState<string|null>(null),[title,setTitle]=useState('Server down'),[method,setMethod]=useState('POST'),[result,setResult]=useState('Ready');
 function send(){
  if(method==='POST'){if(title.length<3){setResult('HTTP 422 — invalid title');return}setTicket(title);setResult('HTTP 201 — created');return}
  if(ticket===null){setResult('HTTP 404 — missing ticket');return}
  if(method==='GET'){setResult('HTTP 200 — '+ticket);return}
  if(method==='PATCH'){if(title.length<3){setResult('HTTP 422 — invalid title');return}setTicket(title);setResult('HTTP 200 — updated');return}
  setTicket(null);setResult('HTTP 204 — no content');
 }
 return <div className="lab file-lab"><h4>HTTP CRUD lifecycle</h4><p>Single-ticket toy fixture; no persistent writes.</p><Choice label="HTTP method" value={method} onChange={setMethod} options={['POST','GET','PATCH','DELETE']}/><label className="field">Ticket title<input value={title} onChange={e=>setTitle(e.target.value)}/></label><div className="section-actions"><button className="button primary" onClick={send}>Send mock request</button><button className="button secondary" onClick={()=>{setTicket(null);setResult('Ready')}}>Reset ticket</button></div><Result>{result+'\nCurrent ticket: '+(ticket??'absent')}</Result></div>;
}
function Client(){
 const [scenario,setScenario]=useState('Valid 200');
 const results:Record<string,string>={'Valid 200':'HTTP 200 → JSON parsed → Customer 101 Parth','Unavailable 503':'HTTPStatusError: 503','Invalid schema':'ValidationError: invalid schema','Invalid JSON':'ValueError: invalid JSON','Read timeout':'TimeoutException: no confirmed response'};
 return <div className="lab file-lab"><h4>HTTP client validation boundary</h4><Choice label="Upstream scenario" value={scenario} onChange={setScenario} options={Object.keys(results)}/><ol className="lab-step-list"><li>Send request with timeout</li><li>Check HTTP status</li><li>Decode JSON then validate schema</li></ol><Result>{results[scenario]}</Result><small>Browser simulation; actual HTTPX behavior is tested in the Python example.</small></div>;
}
function Auth(){
 const [credential,setCredential]=useState('Valid demo credential'),[resource,setResource]=useState('/profile');
 const status=credential==='No credential'?401:resource==='/admin'?403:200;
 return <div className="lab file-lab"><h4>Authentication versus authorization</h4><Choice label="Credential" value={credential} onChange={setCredential} options={['Valid demo credential','No credential']}/><Choice label="Resource" value={resource} onChange={setResource} options={['/profile','/admin']}/><Result>{'GET '+resource+'\n'+(credential==='No credential'?'Authorization absent':'Authorization: Bearer [redacted demo credential]')+'\nHTTP '+status+' — '+(status===200?'permitted':status===401?'unauthenticated':'forbidden')}</Result><small>Never expose credentials to logs. Real identity and tenant authorization are separate checks.</small></div>;
}
function Adapter(){
 const [source,setSource]=useState('CRM'),[state,setState]=useState('ACTIVE'),[id,setId]=useState('Matching ID');
 const result=source==='Fake'?'101: Fake ticket (open)':state==='UNKNOWN'?'Rejected: unknown vendor status':id==='Wrong ID'?'Rejected: mismatched ticket ID':JSON.stringify({id:101,title:'Server down',status:state==='ACTIVE'?'open':'resolved'},null,2);
 return <div className="lab file-lab"><h4>Canonical provider mapping</h4><Choice label="Ticket source" value={source} onChange={setSource} options={['CRM','Fake']}/><Choice label="CRM state" value={state} onChange={setState} options={['ACTIVE','CLOSED','UNKNOWN']}/><Choice label="Returned identity" value={id} onChange={setId} options={['Matching ID','Wrong ID']}/><Result>{result}</Result><small>Canonical business logic does not depend on the provider field names.</small></div>;
}
function Ollama(){
 const [scenario,setScenario]=useState('Completed reply');
 const missing=scenario==='Missing model',invalid=scenario==='Incomplete reply';
 return <div className="lab file-lab"><h4>Native Ollama chat contract</h4><Choice label="Model scenario" value={scenario} onChange={setScenario} options={['Completed reply','Missing model','Incomplete reply']}/><div className="lesson-output"><small>Request to fixed local endpoint (not sent)</small><pre>{'POST http://127.0.0.1:11434/api/chat\n'+JSON.stringify({model:missing?'missing':'demo-local',messages:[{role:'user',content:invalid?'bad schema':'Hello'}],stream:false},null,2)}</pre></div><Result>{missing?'HTTP 404 — model not found':invalid?'Rejected: invalid or incomplete model response':'HTTP 200 — Local mock answer'}</Result><small>demo-local is a fixture name. No model or network is used.</small></div>;
}
function Webhook(){
 const [scenario,setScenario]=useState('Valid event'),[stored,setStored]=useState<'original'|'changed'|null>(null),[result,setResult]=useState('Ready');
 function deliver(){
  if(scenario==='Tampered signature'){setResult('HTTP 401 — invalid signature');return}
  if(scenario==='Invalid payload'){setResult('HTTP 422 — invalid payload');return}
  const body=scenario==='Conflicting signed event'?'changed':'original';
  if(stored)setResult(stored===body?'HTTP 200 — duplicate ignored':'HTTP 409 — event ID conflict');else{setStored(body);setResult('HTTP 200 — accepted')}
 }
 return <div className="lab file-lab"><h4>Signed webhook inbox lifecycle</h4><p>Conceptual state simulation; the Python example computes real HMAC and uses SQLite.</p><Choice label="Delivery scenario" value={scenario} onChange={setScenario} options={['Valid event','Tampered signature','Conflicting signed event','Invalid payload']}/><div className="section-actions"><button className="button primary" onClick={deliver}>Deliver mock event</button><button className="button secondary" onClick={()=>{setStored(null);setResult('Ready')}}>Reset inbox</button></div><Result>{result+'\nAudit rows: '+(stored?1:0)}</Result></div>;
}
function Pagination(){
 const [scenario,setScenario]=useState('Transient 503 and duplicate'),[step,setStep]=useState(0);
 const logs=scenario==='Repeated cursor'?['Page 1: IDs 101,102 → next-page','Page 2: repeated continuation token','Rejected: repeated cursor']:scenario==='Page budget exhausted'?['Page 1: IDs 101,102 → next-page','Rejected: page budget exhausted']:['Attempt 1: HTTP 503 — safe read retry','Page 1: IDs 101,102 → next-page','Page 2: duplicate 102 ignored; ID 103; cursor null','Complete: unique IDs [101,102,103]; requests: 3'];
 return <div className="lab file-lab"><h4>Cursor pagination and bounded retry</h4><Choice label="Traversal scenario" value={scenario} onChange={v=>{setScenario(v);setStep(0)}} options={['Transient 503 and duplicate','Repeated cursor','Page budget exhausted']}/><div className="section-actions"><button className="button primary" disabled={step>=logs.length} onClick={()=>setStep(n=>n+1)}>Advance traversal</button><button className="button secondary" onClick={()=>setStep(0)}>Reset traversal</button></div><Result>{logs.slice(0,step).join('\n')||'Ready'}</Result></div>;
}
function Capstone(){
 const [id,setId]=useState('101');
 const cases:Record<string,[number,string,string|null]>={'101':[200,'suggested','low'],'102':[200,'review_required',null],'103':[200,'review_required',null],'999':[404,'Ticket not found',null],'500':[502,'CRM unavailable',null],'0':[422,'Invalid request',null]};
 const [status,decision,priority]=cases[id];
 return <div className="lab file-lab"><h4>Enterprise triage decision flow</h4><Choice label="Ticket ID" value={id} onChange={setId} options={Object.keys(cases)}/><ol className="lab-step-list"><li>Validate input</li><li>{status===422?'CRM not called':status===404||status===502?'CRM failed or missing':'CRM mapped to canonical Ticket'}</li><li>{status!==200?'Model not called':id==='103'?'Invalid model proposal':id==='102'?'High priority requires review':'Low priority suggestion'}</li></ol><Result>{'HTTP '+status+'\n'+(status===200?JSON.stringify({ticket_id:Number(id),status:decision,priority},null,2):decision)}</Result><small>Model suggestions never execute business actions. Simulated integration only.</small></div>;
}
export default function ApiIntegrationLab({kind}:{kind:string}){
 switch(kind){case 'api-anatomy':return <Anatomy/>;case 'api-methods':return <Methods/>;case 'api-client':return <Client/>;case 'api-auth':return <Auth/>;case 'api-adapter':return <Adapter/>;case 'api-ollama':return <Ollama/>;case 'api-webhook':return <Webhook/>;case 'api-pagination':return <Pagination/>;case 'api-capstone':return <Capstone/>;default:return <p>Unknown API integration simulation.</p>}
}
