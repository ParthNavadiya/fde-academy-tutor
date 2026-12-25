import {useState} from 'react';

function Result({children}:{children:React.ReactNode}){
 return <div className="lesson-output" aria-live="polite"><small>Conceptual simulation — see runnable project for actual behavior</small><pre>{children}</pre></div>;
}
function Choice({label,value,onChange,options}:{label:string;value:string;onChange:(v:string)=>void;options:string[]}){
 return <label className="field">{label}<select value={value} onChange={e=>onChange(e.target.value)}>{options.map(x=><option key={x}>{x}</option>)}</select></label>;
}
function Architecture(){
 const [task,setTask]=useState('Calculate total');
 const result:Record<string,string>={'Calculate total':'Deterministic Python: 3 × 2500 = 7500 paise','Classify note':'Provider adapter: normal or suspicious proposal','Authorize payment':'Human / approved business workflow; not implemented','Validate identity':'Verified deterministic access policy; demo identity only'};
 return <div className="lab file-lab"><h4>Choose the decision owner</h4><Choice label="Customer requirement" value={task} onChange={setTask} options={Object.keys(result)}/><Result>{result[task]}</Result></div>;
}
function Ingestion(){
 const [scenario,setScenario]=useState('Valid input');
 const examples:Record<string,[unknown,string]>={'Valid input':[3,'Accepted: validated Invoice'],'Numeric string':['3','Rejected: ValidationError (strict integer)'],'Boolean':[true,'Rejected: ValidationError (strict integer)'],'Zero quantity':[0,'Rejected: ValidationError (positive quantity)'],'Oversized file':[3,'Rejected: file exceeds byte limit']};
 const [qty,outcome]=examples[scenario];
 return <div className="lab file-lab"><h4>Validate incoming invoice</h4><Choice label="Input scenario" value={scenario} onChange={setScenario} options={Object.keys(examples)}/><div className="lesson-output"><small>Sample line</small><pre>{JSON.stringify({quantity:qty,unit_paise:2500},null,2)}</pre></div><Result>{outcome}</Result></div>;
}
function Rules(){
 const [scenario,setScenario]=useState('Matching total');
 const examples:Record<string,[number,number,string[]]>={'Matching total':[7500,7500,[]],'Total mismatch':[7500,7400,['total_mismatch']],'Below threshold':[99999,99999,[]],'Exact threshold':[100000,100000,['large_total']],'Both flags':[100000,1,['total_mismatch','large_total']]};
 const [calculated,declared,flags]=examples[scenario];
 return <div className="lab file-lab"><h4>Deterministic invoice checks</h4><Choice label="Invoice facts" value={scenario} onChange={setScenario} options={Object.keys(examples)}/><Result>{JSON.stringify({calculated_paise:calculated,declared_paise:declared,flags},null,2)+'\n'+(flags.length?'Require review; skip AI':'Eligible for model recommendation')}</Result><small>Threshold is illustrative only.</small></div>;
}
function Provider(){
 const [scenario,setScenario]=useState('Routine note');
 const examples:Record<string,string>={'Routine note':'Valid proposal: normal','Urgent note':'Valid proposal: suspicious','Unsupported risk':'Rejected: invalid schema','Timeout':'Provider unavailable: review_required'};
 return <div className="lab file-lab"><h4>Provider contract outcomes</h4><Choice label="Adviser response" value={scenario} onChange={setScenario} options={Object.keys(examples)}/><Result>{examples[scenario]}</Result><small>No actual AI request; fake and mock transport are tested in Python.</small></div>;
}
function Persistence(){
 const [tenant,setTenant]=useState('a'),[payload,setPayload]=useState('Original amount'),[rows,setRows]=useState<Record<string,string>>({}),[output,setOutput]=useState('Ready');
 function submit(){
  const key=tenant+'/INV-101', prior=rows[key];
  if(prior&&prior!==payload)setOutput('409 conflict — existing key has changed content');
  else if(prior)setOutput('Replay: return saved review');
  else{setRows(r=>({...r,[key]:payload}));setOutput('Inserted one scoped review');}
 }
 return <div className="lab file-lab"><h4>Tenant-scoped idempotency</h4><Choice label="Tenant" value={tenant} onChange={setTenant} options={['a','b']}/><Choice label="Invoice content" value={payload} onChange={setPayload} options={['Original amount','Changed amount']}/><div className="section-actions"><button className="button primary" onClick={submit}>Submit invoice</button><button className="button secondary" onClick={()=>{setRows({});setOutput('Ready')}}>Reset store</button></div><Result>{output+'\nRows: '+Object.keys(rows).length}</Result><small>In-memory conceptual simulator; the Python store uses real SQLite transactions.</small></div>;
}
function Workflow(){
 const [scenario,setScenario]=useState('Routine invoice');
 const cases:Record<string,[string,string,number]>={'Routine invoice':['suggested','ok',1],'Mismatch':['review_required','skipped',0],'Urgent note':['review_required','ok',1],'Invalid proposal':['review_required','failed',1],'Timeout':['review_required','failed',1],'Denied tenant':['403 forbidden','not called',0],'Identical replay':['saved result','not called',0]};
 const [status,provider,calls]=cases[scenario];
 return <div className="lab file-lab"><h4>Safe service workflow</h4><Choice label="Workflow scenario" value={scenario} onChange={setScenario} options={Object.keys(cases)}/><Result>{'Decision: '+status+'\nProvider: '+provider+'\nAI calls in this request: '+calls}</Result><small>Replay no-call assumes the default single-slot service and a persisted result.</small></div>;
}
function Api(){
 const [scenario,setScenario]=useState('POST valid');
 const cases:Record<string,string>={'POST valid':'HTTP 200 — suggested','POST mismatched tenant':'HTTP 403 — forbidden','POST invalid data':'HTTP 422 — validation','POST changed key':'HTTP 409 — conflict','GET other tenant':'HTTP 404 — not found','GET authorized SSE':'HTTP 200 — text/event-stream\nevent: review\ndata: {"status":"suggested"}\n\nevent: done\ndata: {"complete":true}'};
 return <div className="lab file-lab"><h4>HTTP and saved-result event contract</h4><Choice label="API scenario" value={scenario} onChange={setScenario} options={Object.keys(cases)}/><Result>{cases[scenario]}</Result><small>Streaming returns an already saved result; no live model generation.</small></div>;
}
function Tests(){
 const [rule,setRule]=useState('Correct >= threshold'),[boundary,setBoundary]=useState('100000');
 const amount=Number(boundary),expected=amount>=100000,actual=rule==='Correct >= threshold'?amount>=100000:amount>100000;
 return <div className="lab file-lab"><h4>Requirement-to-test traceability</h4><Choice label="Threshold implementation" value={rule} onChange={setRule} options={['Correct >= threshold','Buggy > threshold']}/><Choice label="Test amount in paise" value={boundary} onChange={setBoundary} options={['99999','100000','100001']}/><Result>{'Expected needs review: '+expected+'\nActual needs review: '+actual+'\n'+(expected===actual?'PASS':'FAIL: boundary regression')}</Result></div>;
}
function KPIs(){
 const [volume,setVolume]=useState(1200),[before,setBefore]=useState(12),[after,setAfter]=useState(3);
 const saved=volume*(before-after)/60;
 return <div className="lab file-lab"><h4>Illustrative customer KPI calculator</h4><label className="field">Invoices per day <input type="number" min="0" max="100000" value={volume} onChange={e=>setVolume(Math.max(0,Math.min(100000,e.target.valueAsNumber||0)))}/></label><label className="field">Old minutes per invoice <input type="number" min="1" max="120" value={before} onChange={e=>setBefore(Math.max(1,Math.min(120,e.target.valueAsNumber||1)))}/></label><label className="field">New minutes per invoice <input type="number" min="0" max="120" value={after} onChange={e=>setAfter(Math.max(0,Math.min(120,e.target.valueAsNumber||0)))}/></label><Result>{'Time reduction: '+((before-after)/before*100).toFixed(1)+'%\nEmployee-hours saved/day: '+saved.toFixed(1)+'\nExpected fewer errors/day (10% → 2%): '+(volume*0.08).toFixed(1)}</Result><small>Illustrative assumptions only; not measured project results.</small></div>;
}
export default function FinalPythonLab({kind}:{kind:string}){
 switch(kind){case 'fp-1':return <Architecture/>;case 'fp-2':return <Ingestion/>;case 'fp-3':return <Rules/>;case 'fp-4':return <Provider/>;case 'fp-5':return <Persistence/>;case 'fp-6':return <Workflow/>;case 'fp-7':return <Api/>;case 'fp-8':return <Tests/>;case 'fp-9':return <KPIs/>;default:return <p>Unknown final project simulation.</p>}
}
