import {useState} from 'react';

function Result({children}:{children:React.ReactNode}){
 return <div className="lesson-output" aria-live="polite"><small>Concept simulation — use the Python example for actual execution</small><pre>{children}</pre></div>;
}
function Choice({label,value,onChange,options}:{label:string;value:string;onChange:(v:string)=>void;options:string[]}){
 return <label className="field">{label}<select aria-label={label} value={value} onChange={e=>onChange(e.target.value)}>{options.map(x=><option key={x}>{x}</option>)}</select></label>;
}
function Pillars(){
 const [provider,setProvider]=useState('Email'),[a,setA]=useState(false),[b,setB]=useState(false),[receipt,setReceipt]=useState('No close request yet');
 function close(ticket:number){if(ticket===1)setA(true);else setB(true);setReceipt(provider.toLowerCase()+': T'+ticket+' closed')}
 return <div className="lab file-lab"><h4>Four pillars in one workflow</h4><Choice label="Notifier implementation" value={provider} onChange={setProvider} options={['Email','SMS']}/><div className="section-actions"><button className="button primary" onClick={()=>close(1)}>Close ticket A</button><button className="button secondary" onClick={()=>close(2)}>Close ticket B</button><button className="button secondary" onClick={()=>{setA(false);setB(false);setReceipt('No close request yet')}}>Reset tickets</button></div><Result>{receipt+'\nA: '+(a?'closed':'open')+'\nB: '+(b?'closed':'open')+'\nTicketService holds a notifier; send dispatches to the chosen implementation.'}</Result><small>Receipts are local examples, not actual notifications.</small></div>;
}
function Invariants(){
 const [history,setHistory]=useState(['open']),[message,setMessage]=useState('Ready'),[snapshot,setSnapshot]=useState<string[]>([]);
 const status=history[history.length-1];
 function transition(expected:string,target:string){if(status!==expected){setMessage('ValueError: cannot move '+status+' to '+target);return}setHistory(v=>[...v,target]);setMessage('Transition accepted')}
 return <div className="lab file-lab"><h4>Ticket lifecycle guard</h4><div className="section-actions"><button className="button primary" onClick={()=>transition('open','resolved')}>Resolve</button><button className="button secondary" onClick={()=>transition('resolved','closed')}>Close</button><button className="button secondary" onClick={()=>setSnapshot([...history])}>Take snapshot</button><button className="button secondary" onClick={()=>{setHistory(['open']);setSnapshot([]);setMessage('Ready')}}>Reset</button></div><Result>{message+'\nStatus: '+status+'\nHistory: '+JSON.stringify(history)+'\nSnapshot: '+JSON.stringify(snapshot)}</Result><small>Rejected operations leave state and history unchanged. This is not a durable audit record.</small></div>;
}
function Composition(){
 const [provider,setProvider]=useState('Email'),[id,setId]=useState('2'),[messages,setMessages]=useState<string[]>([]),[receipt,setReceipt]=useState('Ready');
 function send(){if(!/^[1-9]\d*$/.test(id)){setReceipt('ValueError: positive integer ID required');return}const text='T'+id+' needs review';if(provider==='Recording'){setMessages(v=>[...v,text]);setReceipt('recorded')}else setReceipt(provider.toLowerCase()+': '+text)}
 return <div className="lab file-lab"><h4>Inject interchangeable providers</h4><Choice label="Escalation provider" value={provider} onChange={setProvider} options={['Email','Console','Recording']}/><label className="field">Ticket ID<input aria-label="Ticket ID" value={id} onChange={e=>setId(e.target.value)}/></label><button className="button primary" onClick={send}>Escalate ticket</button><Result>{receipt+'\nRecording fake calls: '+JSON.stringify(messages)}</Result><button className="button secondary" onClick={()=>{setMessages([]);setReceipt('Ready')}}>Reset recorded calls</button></div>;
}
function Inheritance(){
 const [scenario,setScenario]=useState('Base ticket');
 const cases:Record<string,string>={'Base ticket':'Ticket(1, "Filter")\nT1: Filter','Priority ticket':'PriorityTicket(2, "Outage", "high")\nT2: Outage [high]\nis Ticket: True\nMRO: PriorityTicket -> Ticket -> object','Invalid base ID':'PriorityTicket(0, "Outage", "high")\nValueError: positive integer ID required','Invalid priority':'PriorityTicket(2, "Outage", "urgent")\nValueError: invalid priority','Skipped base initializer':'Broken teaching example: summary() reads missing ticket_id\nAttributeError'};
 return <div className="lab file-lab"><h4>Inheritance, super and overriding</h4><Choice label="Construction scenario" value={scenario} onChange={setScenario} options={Object.keys(cases)}/><Result>{cases[scenario]}</Result><small>super delegates through method resolution order; subclasses should preserve the base contract.</small></div>;
}
function Contracts(){
 const [scenario,setScenario]=useState('ABC implementation');
 const cases:Record<string,string>={'ABC implementation':'ABC instance: True\nProtocol presence: True\nnotify: console: review','Plain implementation':'ABC instance: False\nProtocol presence: True\nnotify: plain: review','Abstract base':'TypeError: cannot instantiate abstract class','Wrong signature':'Protocol presence: True\nnotify: TypeError (message argument not accepted)'};
 return <div className="lab file-lab"><h4>Duck typing, ABC and Protocol</h4><Choice label="Contract implementation" value={scenario} onChange={setScenario} options={Object.keys(cases)}/><Result>{cases[scenario]}</Result><small>A runtime-checkable Protocol does not verify the method signature or result.</small></div>;
}
function Repository(){
 const [backend,setBackend]=useState('Memory'),[id,setId]=useState('1'),[title,setTitle]=useState('Outage'),[memory,setMemory]=useState<Record<string,string>>({}),[sql,setSql]=useState<Record<string,string>>({}),[message,setMessage]=useState('Ready');
 const rows=backend==='Memory'?memory:sql;
 const validId=()=>/^[1-9]\d*$/.test(id)&&BigInt(id)<=9223372036854775807n;
 function save(){if(!validId()||!title.trim()){setMessage('ValueError: invalid ID or blank title');return}const update=(v:Record<string,string>)=>({...v,[id]:title.trim()});if(backend==='Memory')setMemory(update);else setSql(update);setMessage('Saved: T'+id)}
 function lookup(){setMessage(validId()?'Lookup: '+(rows[id]??'None'):'ValueError: invalid ID')}
 return <div className="lab file-lab"><h4>Interchangeable repositories</h4><Choice label="Repository backend" value={backend} onChange={v=>{setBackend(v);setMessage('Switched repository')}} options={['Memory','SQLite']}/><label className="field">Record ID<input aria-label="Record ID" value={id} onChange={e=>setId(e.target.value)}/></label><label className="field">Ticket title<input aria-label="Ticket title" value={title} onChange={e=>setTitle(e.target.value)}/></label><div className="section-actions"><button className="button primary" onClick={save}>Save ticket</button><button className="button secondary" onClick={lookup}>Lookup ticket</button><button className="button secondary" onClick={()=>{setMemory({});setSql({});setMessage('Both demo stores reset')}}>Reset stores</button></div><Result>{backend+'\n'+message+'\nRows: '+Object.keys(rows).length+'\n'+JSON.stringify(rows)}</Result><small>Both simulated stores are temporary; the Python SQLite example executes actual parameterized SQL.</small></div>;
}
export default function OopPillarsLab({kind}:{kind:string}){
 switch(kind){case 'op-1':return <Pillars/>;case 'op-2':return <Invariants/>;case 'op-3':return <Composition/>;case 'op-4':return <Inheritance/>;case 'op-5':return <Contracts/>;case 'op-6':return <Repository/>;default:return <p>Unknown OOP pillars simulation.</p>}
}
