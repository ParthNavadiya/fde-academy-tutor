import {useState} from 'react';
function Result({children}:{children:React.ReactNode}){
 return <div className="lesson-output" aria-live="polite"><small>Concept simulation — run the Python example for actual execution</small><pre>{children}</pre></div>;
}
function Choice({label,value,onChange,options}:{label:string;value:string;onChange:(s:string)=>void;options:string[]}){
 return <label className="field">{label}<select value={value} onChange={e=>onChange(e.target.value)}>{options.map(o=><option key={o}>{o}</option>)}</select></label>;
}
function Ticket(){
 const [scenario,set]=useState('Valid title');
 const accepted=scenario==='Valid title'||scenario==='120 characters';
 return <div className="lab file-lab"><h4>Custom ticket error and safe logs</h4><Choice label="Ticket scenario" value={scenario} onChange={set} options={['Valid title','Missing title','Blank title','Numeric title','120 characters','121 characters']}/><Result>{accepted?'INFO ticket.accepted request_id=req-1 status=accepted error_code=none\nTicket validated.':'WARNING ticket.rejected request_id=req-1 status=rejected error_code=invalid_ticket\nPlease provide a valid ticket title.'}</Result><small>Title and private customer notes are not logged.</small></div>;
}
function Invoice(){
 const [scenario,set]=useState('Valid draft');
 const cases:Record<string,string>={'Valid draft':'200 approved\nProposed transition only','Numeric string':'422 correct invoice fields\nCause: ValidationError','Boolean quantity':'422 correct invoice fields\nCause: ValidationError','Mismatched total':'422 correct invoice fields\nCause: ValidationError','Extra field':'422 correct invoice fields\nCause: ValidationError','Already approved':'409 invoice cannot be approved in its current state','Already sent':'409 invoice cannot be approved in its current state'};
 return <div className="lab file-lab"><h4>Invoice validation and domain transition</h4><Choice label="Invoice scenario" value={scenario} onChange={set} options={Object.keys(cases)}/><Result>{cases[scenario]}</Result><small>No payment, authorization check or database mutation occurs in this simulation.</small></div>;
}
function Retrieval(){
 const [scenario,set]=useState('Success');
 const cases:Record<string,[string,string,string,number,number]>={'Success':['INFO','success','none',2,1],'No results':['INFO','no_results','none',0,1],'Timeout':['WARNING','failed','dependency_unavailable',0,1],'Connection failure':['WARNING','failed','dependency_unavailable',0,1],'Invalid response':['ERROR','failed','invalid_response',0,1],'Invalid query':['WARNING','rejected','invalid_query',0,0],'Unexpected bug':['ERROR','failed','unexpected_error',0,1]};
 const [level,status,error_code,result_count,calls]=cases[scenario];
 const event={level,event:'retrieval.completed',request_id:'00000000000000000000000000000001',status,error_code,result_count,duration_ms:125};
 return <div className="lab file-lab"><h4>Structured retrieval logs</h4><Choice label="Retrieval scenario" value={scenario} onChange={set} options={Object.keys(cases)}/><Result>{JSON.stringify(event,null,2)+'\nProvider calls: '+calls+'\n'+(scenario==='Unexpected bug'?'Unexpected error propagated':'Outcome: '+status+' '+result_count)}</Result><small>125 ms is synthetic demo timing, not measured model latency. No raw query, document or exception message in the event.</small></div>;
}
export default function ValidationLoggingLab({kind}:{kind:string}){
 switch(kind){case 'vl-1':return <Ticket/>;case 'vl-2':return <Invoice/>;case 'vl-3':return <Retrieval/>;default:return <p>Unknown validation/logging simulation.</p>}
}
