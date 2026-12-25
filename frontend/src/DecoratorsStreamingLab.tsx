import {useState} from 'react';

function Result({children}:{children:React.ReactNode}){
 return <div className="lesson-output" aria-live="polite"><small>Simulated result</small><pre>{children}</pre></div>;
}
function Choice({label,value,onChange,options}:{label:string;value:string;onChange:(s:string)=>void;options:string[]}){
 return <label className="field">{label}<select value={value} onChange={e=>onChange(e.target.value)}>{options.map(v=><option key={v}>{v}</option>)}</select></label>;
}
function Slider({label,value,onChange,min=1,max=10}:{label:string;value:number;onChange:(n:number)=>void;min?:number;max?:number}){
 return <label className="field">{label}: {value}<input type="range" min={min} max={max} value={value} onChange={e=>onChange(+e.target.value)}/></label>;
}
function Closure(){
 const [discount,setDiscount]=useState(10),[a,setA]=useState(0),[b,setB]=useState(0);
 return <div className="lab file-lab"><h4>Closure factory and independent counters</h4><p>Configure a new example discount closure for a fixed verified 50000 paise amount. Counters demonstrate independent captured state.</p><Slider label="Discount percent" min={0} max={50} value={discount} onChange={setDiscount}/><Result>{'Captured percent: '+discount+'\nResult: '+Math.floor(50000*(100-discount)/100)+' paise'}</Result><div className="file-lab-metrics"><div><small>Counter A</small><strong>{a}</strong></div><div><small>Counter B</small><strong>{b}</strong></div></div><div className="section-actions"><button className="button primary" onClick={()=>setA(n=>n+1)}>Call counter A</button><button className="button secondary" onClick={()=>setB(n=>n+1)}>Call counter B</button><button className="button secondary" onClick={()=>{setA(0);setB(0)}}>New counters</button></div></div>;
}
function Wrapper(){
 const [wraps,setWraps]=useState(true),[error,setError]=useState(false),[log,setLog]=useState('');
 return <div className="lab file-lab"><h4>Inspect wrapper call and metadata</h4><label className="check-row"><input type="checkbox" checked={wraps} onChange={e=>{setWraps(e.target.checked);setLog('')}}/> Use functools.wraps</label><label className="check-row"><input type="checkbox" checked={error} onChange={e=>{setError(e.target.checked);setLog('')}}/> Simulate original function raising ValueError</label><button className="button primary" onClick={()=>setLog('start: total\n'+(error?'finish: total\nValueError propagated':'finish: total\ntotal: 150000'))}>Call decorated total</button><Result>{'Exposed name: '+(wraps?'total':'wrapper')+'\n'+(log||'Ready: invoke the function')}</Result></div>;
}
function Stack(){
 const [reverse,setReverse]=useState(false);
 const outer=reverse?'inner':'outer',inner=reverse?'outer':'inner';
 return <div className="lab file-lab"><h4>Stacked decorator execution order</h4><label className="check-row"><input type="checkbox" checked={reverse} onChange={e=>setReverse(e.target.checked)}/> Swap decorator order</label><ol className="lab-step-list"><li>Apply {inner} decorator</li><li>Apply {outer} decorator</li><li>Call decorated function</li></ol><Result>{'enter '+outer+'\nenter '+inner+'\ncreate ticket\nexit '+inner+'\nexit '+outer+'\nticket: 101'}</Result></div>;
}
function Retry(){
 const [role,setRole]=useState('viewer'),[attempts,setAttempts]=useState(2),[failures,setFailures]=useState(1),[kind,setKind]=useState('TimeoutError');
 const logs:string[]=[role==='reviewer'?'Toy approval: approved: INV-101':'Toy approval: denied'];
 for(let i=1;i<=attempts;i++){logs.push('read attempt '+i);if(i>failures){logs.push('CRM OK');break}if(kind!=='TimeoutError'||i===attempts){logs.push(kind+' propagated');break}logs.push('retrying')}
 return <div className="lab file-lab"><h4>Trusted role gate and bounded read retry</h4><p>Role is simulated trusted context, not a user-controlled credential in a real app. The read is separate from the toy role check.</p><Choice label="Simulated trusted role" value={role} onChange={setRole} options={['viewer','reviewer']}/><Slider label="Maximum attempts" value={attempts} onChange={setAttempts} max={4}/><Slider label="Initial failed reads" value={failures} onChange={setFailures} min={0} max={5}/><Choice label="Failure type" value={kind} onChange={setKind} options={['TimeoutError','PermissionError','CancelledError']}/><Result>{logs.join('\n')}</Result></div>;
}
function Iterator(){
 const [current,setCurrent]=useState(0),[history,setHistory]=useState<string[]>([]);
 function consume(){if(current<3){setHistory(h=>[...h,'INV-'+(101+current)]);setCurrent(n=>n+1)}else setHistory(h=>[...h,'StopIteration'])}
 return <div className="lab file-lab"><h4>One-pass invoice iterator</h4><div className="file-lab-metrics"><div><small>Consumed values</small><strong>{current}/3</strong></div><div><small>Next value</small><strong>{current<3?'INV-'+(101+current):'Exhausted'}</strong></div></div><div className="section-actions"><button className="button primary" onClick={consume}>next(ids)</button><button className="button secondary" onClick={()=>{setCurrent(3);setHistory(h=>[...h,'Remaining: '+JSON.stringify(Array.from({length:3-current},(_,i)=>'INV-'+(101+current+i)))])}}>Consume remaining</button><button className="button secondary" onClick={()=>{setCurrent(0);setHistory([])}}>Fresh iterator</button></div><Result>{history.join('\n')||'Ready'}</Result></div>;
}
function Batch(){
 const [count,setCount]=useState(3),[size,setSize]=useState(2),[consumed,setConsumed]=useState(0),[last,setLast]=useState('No batch requested');
 const amounts=[30000,50000,20000,40000,10000,60000,70000,80000,90000,100000,110000,120000];
 function next(){const end=Math.min(count,consumed+size);if(end===consumed){setLast('Exhausted');return}const ids=Array.from({length:end-consumed},(_,i)=>'INV-'+(101+consumed+i));setLast(JSON.stringify(ids)+'\nTotal: '+amounts.slice(consumed,end).reduce((a,b)=>a+b,0)+' paise');setConsumed(end)}
 function reset(){setConsumed(0);setLast('No batch requested')}
 return <div className="lab file-lab"><h4>Lazy bounded batches</h4><Slider label="Invoice count" value={count} onChange={n=>{setCount(n);reset()}} max={12}/><Slider label="Batch size" value={size} onChange={n=>{setSize(n);reset()}} max={6}/><div className="file-lab-metrics"><div><small>Consumed</small><strong>{consumed}/{count}</strong></div><div><small>Peak retained batch rows (ideal)</small><strong>{Math.min(count,size)}</strong></div></div><div className="section-actions"><button className="button primary" onClick={next}>Pull next batch</button><button className="button secondary" onClick={reset}>Reset pipeline</button></div><Result>{last}</Result></div>;
}
const chunks=['Hello',' Parth','!'];
function AsyncGen(){
 const [step,setStep]=useState(0),[closed,setClosed]=useState(false);
 return <div className="lab file-lab"><h4>Async generator and early close</h4><p>Pull exact synthetic text deltas. Closing early releases the provider and leaves a partial answer.</p><div className="section-actions"><button className="button primary" disabled={closed} onClick={()=>{if(step===chunks.length)setClosed(true);else setStep(n=>n+1)}}>Await next chunk</button><button className="button secondary" disabled={closed} onClick={()=>setClosed(true)}>Close generator</button><button className="button secondary" onClick={()=>{setStep(0);setClosed(false)}}>Reset stream</button></div><Result>{'Answer: '+chunks.slice(0,step).join('')+'\n'+(closed?'provider closed — '+(step===chunks.length?'all chunks received':'partial answer'):'Generator open')}</Result></div>;
}
const scenarios=['Normal completion','Provider fails','Invalid request'];
function SSE(){
 const [scenario,setScenario]=useState(scenarios[0]),[step,setStep]=useState(0),[stopped,setStopped]=useState(false);
 const broken=scenario===scenarios[1],invalid=scenario===scenarios[2];
 const frames=broken?[{kind:'token',seq:1,text:'Hello'},{kind:'stream_error',seq:2,text:'Provider unavailable'}]:[{kind:'token',seq:1,text:'Hello'},{kind:'token',seq:2,text:' Parth!'},{kind:'done',seq:3,text:''}];
 const delivered=invalid?[]:frames.slice(0,step),terminal=step===frames.length;
 const answer=delivered.filter(e=>e.kind==='token').map(e=>e.text).join('');
 const status=invalid?'HTTP 422 — no stream':stopped?'HTTP 200 — incomplete: cancelled':terminal?(broken?'HTTP 200 — incomplete: provider error':'HTTP 200 — complete'):'HTTP 200 — '+(step?'streaming':'ready');
 function reset(){setStep(0);setStopped(false)}
 return <div className="lab file-lab"><h4>Typed SSE event lifecycle</h4><p>Simulated event delivery; actual FastAPI framing is exercised by the runnable Python example.</p><Choice label="Stream scenario" value={scenario} onChange={v=>{setScenario(v);reset()}} options={scenarios}/><div className="section-actions"><button className="button primary" disabled={invalid||terminal||stopped} onClick={()=>setStep(n=>n+1)}>Deliver next event</button><button className="button secondary" disabled={invalid||terminal||stopped} onClick={()=>setStopped(true)}>Disconnect</button><button className="button secondary" onClick={reset}>Reset events</button></div><Result>{status+'\nAnswer: '+answer+'\n'+delivered.map(e=>'event: '+e.kind+'\ndata: '+JSON.stringify(e)+'\n').join('\n')}</Result></div>;
}
export default function DecoratorsStreamingLab({kind}:{kind:string}){
 switch(kind){case 'dg-closure':return <Closure/>;case 'dg-wrapper':return <Wrapper/>;case 'dg-stack':return <Stack/>;case 'dg-retry':return <Retry/>;case 'dg-iterator':return <Iterator/>;case 'dg-batch':return <Batch/>;case 'dg-asyncgen':return <AsyncGen/>;case 'dg-sse':return <SSE/>;default:return <p>Unknown decorator or streaming simulation.</p>}
}
