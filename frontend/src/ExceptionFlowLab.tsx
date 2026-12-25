import {useState} from 'react';

function Result({children}:{children:React.ReactNode}){
 return <div className="lesson-output" aria-live="polite"><small>Concept simulation — run the Python example for actual execution</small><pre>{children}</pre></div>;
}
function Choice({label,value,onChange,options}:{label:string;value:string;onChange:(s:string)=>void;options:string[]}){
 return <label className="field">{label}<select value={value} onChange={e=>onChange(e.target.value)}>{options.map(o=><option key={o}>{o}</option>)}</select></label>;
}
function Quantities(){
 const [raw,setRaw]=useState('4');
 const results:Record<string,string>={'4':'accepted: 4','abc':'review: invalid quantity (integer syntax)','0':'review: invalid quantity (range)','1000':'accepted: 1000','1001':'review: invalid quantity (range)','3.5':'review: invalid quantity (integer syntax)'};
 return <div className="lab file-lab"><h4>Invoice quantity validation</h4><Choice label="Quantity text" value={raw} onChange={setRaw} options={Object.keys(results)}/><Result>{results[raw]+'\nNext record can still be processed.'}</Result><small>Valid integer text: range 1–1000, illustrative customer rule.</small></div>;
}
function Clauses(){
 const [scenario,setScenario]=useState('Successful parse');
 const cases:Record<string,string>={'Successful parse':'else: parsed 4\nfinally: finished attempt\nreturned: 4','Invalid integer':'except: invalid integer\nfinally: finished attempt\nreturned: None','Downstream failure':'else: parsed 7\nfinally: finished attempt\nRuntimeError propagated','Wrong input type':'finally: finished attempt\nTypeError propagated'};
 return <div className="lab file-lab"><h4>Trace try, except, else and finally</h4><Choice label="Attempt scenario" value={scenario} onChange={setScenario} options={Object.keys(cases)}/><Result>{cases[scenario]}</Result><small>Finally means the attempt finished, not necessarily succeeded.</small></div>;
}
function Resources(){
 const [scenario,setScenario]=useState('Valid JSON');
 const cases:Record<string,string>={'Valid JSON':'words: 2\nOpened: True\nClosed: True','Malformed JSON':'review: malformed JSON\nOpened: True\nClosed: True','Invalid document shape':'review: invalid document shape\nOpened: True\nClosed: True','Missing file':'failed: document could not be read\nOpened: False\nClosed: not acquired','Unexpected read bug':'RuntimeError propagated\nOpened: True\nClosed: True'};
 return <div className="lab file-lab"><h4>Exception propagation and resource ownership</h4><Choice label="Document scenario" value={scenario} onChange={setScenario} options={Object.keys(cases)}/><Result>{cases[scenario]}</Result><small>The with block owns cleanup only after acquisition succeeds.</small></div>;
}
function Taxonomy(){
 const [scenario,setScenario]=useState('Valid document');
 const cases:Record<string,string>={'Valid document':'200 words: 2\nProvider calls: 1','Malformed JSON':'400 document needs correction\nProvider calls: 0\nCause: JSONDecodeError','Provider timeout':'503 provider temporarily unavailable\nProvider calls: 1\nCause: TimeoutError','Connection failure':'503 provider temporarily unavailable\nProvider calls: 1\nCause: ConnectionError','Invalid provider output':'502 invalid provider response\nProvider calls: 1','Unexpected provider bug':'TypeError propagated; outer boundary handles unexpected failure\nProvider calls: 1'};
 return <div className="lab file-lab"><h4>Translate known failures at a service boundary</h4><Choice label="Review scenario" value={scenario} onChange={setScenario} options={Object.keys(cases)}/><Result>{cases[scenario]}</Result><small>Illustrative statuses; no network calls, retries or actual HTTP endpoint.</small></div>;
}
export default function ExceptionFlowLab({kind}:{kind:string}){
 switch(kind){case 'ef-1':return <Quantities/>;case 'ef-2':return <Clauses/>;case 'ef-3':return <Resources/>;case 'ef-4':return <Taxonomy/>;default:return <p>Unknown exception-flow simulation.</p>}
}
