import {useState} from 'react';

function Result({children}:{children:React.ReactNode}) {
 return <div className="lesson-output" aria-live="polite"><small>Simulated result</small><pre>{children}</pre></div>;
}
function Choice({label,value,onChange,options}:{label:string;value:string;onChange:(s:string)=>void;options:string[]}) {
 return <label className="field">{label}<select value={value} onChange={e=>onChange(e.target.value)}>{options.map(v=><option key={v}>{v}</option>)}</select></label>;
}
function Slider({label,value,onChange,min=1,max=10}:{label:string;value:number;onChange:(s:number)=>void;min?:number;max?:number}) {
 return <label className="field">{label}: {value}<input type="range" min={min} max={max} value={value} onChange={e=>onChange(+e.target.value)}/></label>;
}
function Bar({name,start,duration,total}:{name:string;start:number;duration:number;total:number}){
 return <div><small>{name} — {start}s to {start+duration}s</small><div style={{height:16,background:'var(--line, #64748b33)',borderRadius:5,marginTop:4}}><div style={{marginLeft:(start/total*100)+'%',width:(duration/total*100)+'%',height:'100%',background:'#818cf8',borderRadius:5}}/></div></div>;
}
function Timeline(){
 const [a,setA]=useState(2),[b,setB]=useState(3),[mode,setMode]=useState('Concurrent'),[dependent,setDependent]=useState(false);
 const parallel=mode==='Concurrent'&&!dependent, total=parallel?Math.max(a,b):a+b;
 return <div className="lab file-lab"><h4>Sequential and concurrent timeline</h4><p>Ideal I/O waits only, excluding scheduling overhead and service limits.</p>
 <Choice label="Execution mode" value={mode} onChange={setMode} options={['Sequential','Concurrent']}/>
 <Slider label="CRM delay (s)" value={a} onChange={setA}/><Slider label="Inventory delay (s)" value={b} onChange={setB}/>
 <label className="check-row"><input type="checkbox" checked={dependent} onChange={e=>setDependent(e.target.checked)}/> Inventory depends on CRM result</label>
 <Bar name="CRM" start={0} duration={a} total={total}/><Bar name="Inventory" start={parallel?0:a} duration={b} total={total}/>
 <Result>{'Ideal elapsed: '+total+' s\nReduction vs sequential: '+Math.round((a+b-total)/(a+b)*100)+'%'}</Result>
 </div>;
}
const stages=['Coroutine created — body not run','Task scheduled and fetch starts','Fetch awaits Event; main can work','Main signals Event; fetch resumes','Task done: CRM data'];
function Loop(){
 const [step,setStep]=useState(0);
 return <div className="lab file-lab"><h4>Event-loop step simulator</h4><p>Follow the event-controlled Python example one step at a time.</p><ol className="lab-step-list">{stages.map((s,i)=><li key={s} className={i===step?'active':i<step?'done':''}>{s}</li>)}</ol><div className="section-actions"><button className="button secondary" disabled={step===0} onClick={()=>setStep(s=>s-1)}>Previous stage</button><button className="button primary" disabled={step===stages.length-1} onClick={()=>setStep(s=>s+1)}>Advance event loop</button><button className="button secondary" onClick={()=>setStep(0)}>Reset</button></div><Result>{stages[step]}</Result></div>;
}
function Gather(){
 const [a,setA]=useState(3),[b,setB]=useState(1);
 const order=a===b?'Tie — order not guaranteed':a<b?'CRM, Inventory':'Inventory, CRM';
 return <div className="lab file-lab"><h4>Completion order versus returned order</h4><Slider label="CRM delay (s)" value={a} onChange={setA}/><Slider label="Inventory delay (s)" value={b} onChange={setB}/><Bar name="CRM" start={0} duration={a} total={Math.max(a,b)}/><Bar name="Inventory" start={0} duration={b} total={Math.max(a,b)}/><Result>{'Completion: '+order+'\ngather result: CRM, Inventory'}</Result><small>gather preserves the supplied order, regardless of completion.</small></div>;
}
function Http(){
 const [mode,setMode]=useState('Valid 200');
 const result=mode==='Valid 200'?'200: Customer 101 Parth':mode==='Unavailable 503'?'HTTPStatusError: 503':mode==='Malformed schema'?'ValidationError: id must be integer':mode==='Transport timeout'?'TimeoutException: no response':'JSON decoding failed';
 return <div className="lab file-lab"><h4>HTTPX response boundary</h4><p>Choose a synthetic HTTP/transport outcome. These browser checks illustrate the boundary, not real HTTPX behavior or network timing.</p><Choice label="Mock response" value={mode} onChange={setMode} options={['Valid 200','Unavailable 503','Malformed schema','Transport timeout','Malformed JSON']}/><ol className="lab-step-list"><li>Await AsyncClient request</li><li>{mode==='Transport timeout'?'No response received':'Check HTTP status'}</li><li>{mode==='Unavailable 503'||mode==='Transport timeout'?'Stop before parsing':'Parse JSON and validate model'}</li></ol><Result>{result}</Result></div>;
}
function Failure(){
 const [policy,setPolicy]=useState('TaskGroup'),[failed,setFailed]=useState(true);
 return <div className="lab file-lab"><h4>Required versus optional services</h4><Choice label="Failure policy" value={policy} onChange={setPolicy} options={['TaskGroup','gather partial results']}/><label className="check-row"><input type="checkbox" checked={failed} onChange={e=>setFailed(e.target.checked)}/> Inventory provider fails while CRM waits</label><Result>{!failed?'Both services complete':policy==='TaskGroup'?'CRM sibling cancelled and cleaned\nExceptionGroup: 1 error':'CRM OK\nInventory: ValueError\nQualified partial result'}</Result><small>Cancellation does not undo an already committed external action.</small></div>;
}
function Timeout(){
 const [delay,setDelay]=useState(5),[budget,setBudget]=useState(3),[manual,setManual]=useState(false);
 const timeout=delay>budget;
 return <div className="lab file-lab"><h4>Deadline and cancellation simulator</h4><Slider label="Provider delay (s)" value={delay} onChange={setDelay}/><Slider label="Deadline (s)" value={budget} onChange={setBudget}/><label className="check-row"><input type="checkbox" checked={manual} onChange={e=>setManual(e.target.checked)}/> Cancel request before completion</label><Result>{manual?'CancelledError → finally cleanup':timeout?'TimeoutError → finally cleanup':delay===budget?'Deadline tie: actual scheduling decides':'Completed within budget'}</Result><small>Idealized wait; cancellation is cooperative, and cleanup may exceed budget.</small></div>;
}
function Limit(){
 const [count,setCount]=useState(6),[cap,setCap]=useState(2);
 const waves=Math.ceil(count/cap);
 return <div className="lab file-lab"><h4>Bounded job concurrency</h4><Slider label="Job count" value={count} onChange={setCount} max={12}/><Slider label="Semaphore cap" value={cap} onChange={setCap} max={6}/>
 <div className="lesson-table-wrap"><table className="lesson-table"><thead><tr><th>Wave (2 s each)</th><th>Jobs in flight</th></tr></thead><tbody>{Array.from({length:waves},(_,i)=><tr key={i}><td>{i+1}</td><td>{Array.from({length:Math.min(cap,count-i*cap)},(_,j)=>'Job '+(i*cap+j+1)).join(', ')}</td></tr>)}</tbody></table></div>
 <Result>{'Peak in flight: '+Math.min(count,cap)+'\nIdeal waves: '+waves+'\nIdeal elapsed: '+waves*2+' s'}</Result><small>A concurrency cap is not a requests-per-minute rate limit.</small></div>;
}
function Orchestrator(){
 const [mode,setMode]=useState('Server down');
 const cases:Record<string,[string,string,number,string,number]>={'Server down':['high','high',200,'suggested',2],'Broken provider':['high','invalid schema',200,'review_required',1],'Slow provider':['high','timeout',200,'review_required',1],'Disagreement':['high','low',200,'review_required',2],'All unavailable':['invalid schema','invalid schema',503,'unavailable',0],'Empty title':['not called','not called',422,'invalid request',0]};
 const [a,b,status,decision,valid]=cases[mode];
 return <div className="lab file-lab"><h4>Multi-provider FastAPI decision simulator</h4><p>Provider agreement allows a suggestion only; no real AI or automated action is used.</p><Choice label="Ticket scenario" value={mode} onChange={setMode} options={Object.keys(cases)}/><div className="file-lab-metrics"><div><small>Provider A</small><strong>{a}</strong></div><div><small>Provider B</small><strong>{b}</strong></div></div><Result>{'HTTP '+status+'\n'+(status===200?JSON.stringify({status:decision,priority:decision==='suggested'?'high':null,valid_sources:valid},null,2):decision)}</Result></div>;
}
export default function AsyncProgrammingLab({kind}:{kind:string}){
 switch(kind){case 'async-timeline':return <Timeline/>;case 'async-loop':return <Loop/>;case 'async-gather':return <Gather/>;case 'async-http':return <Http/>;case 'async-failure':return <Failure/>;case 'async-timeout':return <Timeout/>;case 'async-limit':return <Limit/>;case 'async-orchestrator':return <Orchestrator/>;default:return <p>Unknown async simulation.</p>}
}
