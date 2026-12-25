import {useState} from 'react';

function Choice({label,value,onChange,options}:{label:string;value:string;onChange:(s:string)=>void;options:string[]}){
 return <label className="field">{label}<select value={value} onChange={e=>onChange(e.target.value)}>{options.map(o=><option key={o}>{o}</option>)}</select></label>;
}
function Result({children}:{children:React.ReactNode}){
 return <div className="lesson-output" aria-live="polite"><small>Concept simulation — run the Python example for actual execution</small><pre>{children}</pre></div>;
}
function Scenario({title,label,cases,note}:{title:string;label:string;cases:Record<string,string>;note:string}){
 const [choice,set]=useState(Object.keys(cases)[0]);
 return <div className="lab file-lab"><h4>{title}</h4><Choice label={label} value={choice} onChange={set} options={Object.keys(cases)}/><Result>{cases[choice]}</Result><small>{note}</small></div>;
}
function Budget(){
 const [elapsed,setElapsed]=useState('800');
 const [attempt,setAttempt]=useState('2');
 const n=Number(attempt),window=Math.min(400,100*2**(n-1)),delay=Math.floor(.5*window),remaining=2000-Number(elapsed)-delay;
 const plan=n>=5?'Stop: attempts exhausted':remaining<200?'Stop: insufficient budget':'Retry timeout: '+Math.min(1000,remaining)+' ms';
 return <div className="lab file-lab"><h4>Calculate full jitter and retry budget</h4><Choice label="Elapsed milliseconds" value={elapsed} onChange={setElapsed} options={['800','1500','1800']}/><Choice label="Failed attempts" value={attempt} onChange={setAttempt} options={['1','2','3','4','5']}/><Result>{'Base: 100 ms | cap: 400 ms | fixed sample: 0.5\nWindow: '+window+' ms\nDelay: '+delay+' ms\nRemaining: '+remaining+' ms\n'+plan}</Result><small>Budget: 2000 ms; minimum next attempt: 200 ms; 5 maximum total attempts. Recheck elapsed time after waiting.</small></div>;
}
export default function ReliableOperationsLab({kind}:{kind:string}){
 switch(kind){
 case 'ro-1':return <Scenario title="Classify outcomes before retrying" label="Operation outcome" cases={{'Transient read':'Timeout → timeout → document\nCalls: 3','Invalid input':'InvalidRequest\nCalls: 1','Lost write acknowledgement':'Check operation status: committed\nEffects: 1'}} note="A timeout does not prove that the remote operation failed." />;
 case 'ro-2':return <Scenario title="Bound attempts and deadlines" label="Timeout scenario" cases={{'Temporary failures':'Calls: 3\nBackoff: 0.1, 0.2 s\nResult: document','Invalid input':'Calls: 1\nValueError propagated','Attempts exhausted':'Calls: 3\nFinal ConnectionError propagated','Total deadline':'Outer timeout interrupts attempt or delay\nTimeoutError propagated','Attempt timeout':'First attempt timed out\nCalls: 2\nResult: document'}} note="Illustrative cooperative deadline, not a remote cancellation guarantee." />;
 case 'ro-3':return <Scenario title="Replay one logical operation" label="Idempotency scenario" cases={{'Same key, same payload':'Receipt: receipt:a:op-1\nEffects: 1','Lost acknowledgement':'Replay original receipt\nEffects: 1','Changed amount':'KeyConflict\nEffects: 1','Other tenant':'Independent operation\nEffects: 2'}} note="Sequential in-memory behavior; database atomicity is lesson 5." />;
 case 'ro-4':return <Budget/>;
 case 'ro-5':return <Scenario title="Atomic reservation state machine" label="Reservation scenario" cases={{'First request':'reserved → owner granted','Concurrent duplicate':'pending → no new owner','Completed replay':'replay → review:a:op-1\nEffects: 1','Changed request':'conflict → no new effect','Wrong owner':'Completion rejected\nEffects unchanged','Local transaction failure':'Rollback → pending\nEffects: 0'}} note="Local SQLite effect and completion share a transaction; remote effects need reconciliation." />;
 default:return <p>Unknown reliable-operations simulation.</p>;
 }
}
