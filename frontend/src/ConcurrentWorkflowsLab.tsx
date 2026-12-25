import {useState} from 'react';

function Result({children}:{children:React.ReactNode}){
 return <div className="lesson-output" aria-live="polite"><small>Concept simulation — run the Python example for actual execution</small><pre>{children}</pre></div>;
}
function Choice({label,value,onChange,options}:{label:string;value:string;onChange:(s:string)=>void;options:string[]}){
 return <label className="field">{label}<select value={value} onChange={e=>onChange(e.target.value)}>{options.map(o=><option key={o}>{o}</option>)}</select></label>;
}
function Models(){
 const [mode,set]=useState('Sequential');
 return <div className="lab file-lab"><h4>Sequential versus concurrent retrieval</h4><Choice label="Execution mode" value={mode} onChange={set} options={['Sequential','Concurrent']}/><Result>{'Results: [reviewed:A, reviewed:B, reviewed:C]\nPeak in-flight: '+(mode==='Sequential'?1:3)+'\nActive after: 0\nIllustrative equal independent 2 s waits: '+(mode==='Sequential'?6:2)+' s'}</Result><small>Ideal timing assumptions, not measured latency or CPU parallelism.</small></div>;
}
function EventLoop(){
 const [step,set]=useState(0);
 const stages=['Coroutine created; events: []','Task scheduled; fetch started; waiting on Event','Other work while fetch waits','Release Event; fetch resumed; result: document'];
 return <div className="lab file-lab"><h4>Advance a coroutine through the event loop</h4><div className="section-actions"><button className="button primary" disabled={step===3} onClick={()=>set(v=>Math.min(3,v+1))}>Advance event loop</button><button className="button secondary" onClick={()=>set(0)}>Reset coroutine</button></div><Result>{stages.slice(0,step+1).join('\n')}</Result><small>The Event synchronizes the example; an await need not suspend if already ready.</small></div>;
}
function Limits(){
 const [limit,set]=useState('2');
 return <div className="lab file-lab"><h4>Bound in-flight retrievals</h4><Choice label="Concurrency limit" value={limit} onChange={set} options={['1','2','3','5','0']}/><Result>{limit==='0'?'ValueError: positive integer concurrency limit required':'Items: 5\nPeak in-flight: '+limit+'\nActive after: 0\nQueued tasks may still consume memory.'}</Result><small>Semaphore caps concurrent admissions, not request rate or total task creation.</small></div>;
}
function Coordination(){
 const [scenario,set]=useState('Completion order');
 const cases:Record<string,string>={'Completion order':"Completion: ['B', 'A']\ngather: ['A', 'B']",'gather failure':"ValueError propagated\nSibling pending: True\nRelease and await sibling\nworker cleaned up",'TaskGroup failure':"Sibling cancelled: True\nGrouped ValueErrors: 1\nworker cleaned up"};
 return <div className="lab file-lab"><h4>Compare task coordination and failure ownership</h4><Choice label="Coordination scenario" value={scenario} onChange={set} options={Object.keys(cases)}/><Result>{cases[scenario]}</Result><small>TaskGroup cancellation is not rollback of external side effects.</small></div>;
}
function Deadlines(){
 const [scenario,set]=useState('Explicit cancellation');
 return <div className="lab file-lab"><h4>Cancellation and deadline cleanup</h4><Choice label="Cancellation scenario" value={scenario} onChange={set} options={['Explicit cancellation','Expired deadline']}/><Result>{"Events: ['opened', 'cancelled', 'closed']\n"+(scenario==='Explicit cancellation'?'CancelledError propagated; task cancelled: True':'TimeoutError outside deadline scope')}</Result><small>Cooperative cancellation, not forcible termination of threads or external operations.</small></div>;
}
function Workers(){
 const [scenario,set]=useState('Blocking I/O');
 const cases:Record<string,string>={'Blocking I/O':'Choose bounded thread pool / to_thread\nThread worker distinct: True\nIllustrative sum: 499500','Pure Python CPU':'Consider a process pool\nProcess worker distinct: True\nIllustrative sums: [499500, 1999000]','Async network I/O':'Choose native async client with bounded concurrency\nNo executor required','Native inference':'Benchmark native library, model memory and worker overhead\nNo automatic speedup guarantee'};
 return <div className="lab file-lab"><h4>Choose the execution model</h4><Choice label="Workload" value={scenario} onChange={set} options={Object.keys(cases)}/><Result>{cases[scenario]}</Result><small>Actual examples verify thread/process identity; no performance benchmark.</small></div>;
}
export default function ConcurrentWorkflowsLab({kind}:{kind:string}){
 switch(kind){case 'cw-1':return <Models/>;case 'cw-2':return <EventLoop/>;case 'cw-3':return <Limits/>;case 'cw-4':return <Coordination/>;case 'cw-5':return <Deadlines/>;case 'cw-6':return <Workers/>;default:return <p>Unknown concurrent-workflows simulation.</p>}
}
