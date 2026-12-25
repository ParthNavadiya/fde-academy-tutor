import {useState} from 'react';

function Choice({label,value,onChange,options}:{label:string;value:string;onChange:(v:string)=>void;options:string[]}){
 return <label className="field">{label}<select value={value} onChange={e=>onChange(e.target.value)}>{options.map(o=><option key={o}>{o}</option>)}</select></label>;
}
function Result({children}:{children:React.ReactNode}){
 return <div className="lesson-output" aria-live="polite"><small>Concept simulation — run the Python example for actual execution</small><pre>{children}</pre></div>;
}
function Scenario({title,label,cases,note}:{title:string;label:string;cases:Record<string,string>;note:string}){
 const [choice,set]=useState(Object.keys(cases)[0]);
 return <div className="lab file-lab"><h4>{title}</h4><Choice label={label} value={choice} onChange={set} options={Object.keys(cases)}/><Result>{cases[choice]}</Result><small>{note}</small></div>;
}
function Boundary(){
 const [total,setTotal]=useState('5000');
 const [rule,setRule]=useState('Correct >= 5000');
 const cents=Number(total),expected=cents>=5000?'finance_review':'standard_review';
 const actual=(rule==='Correct >= 5000'?cents>=5000:cents>5000)?'finance_review':'standard_review';
 return <div className="lab file-lab"><h4>Catch a boundary regression</h4><Choice label="Invoice total (cents)" value={total} onChange={setTotal} options={['4999','5000','5001','0']}/><Choice label="Implementation rule" value={rule} onChange={setRule} options={['Correct >= 5000','Buggy > 5000']}/><Result>{'Arrange: total = '+cents+' cents\nAct: route invoice\nExpected: '+expected+'\nActual: '+actual+'\nAssert: '+(expected===actual?'PASS':'FAIL — regression detected')}</Result><small>Expectations come from the agreed business rule, not the implementation under test.</small></div>;
}
function Fixture(){
 const [shared,setShared]=useState('Fresh fixture per test');
 const [added,setAdded]=useState('4');
 const boundary=Number(added),secondRows=shared==='Fresh fixture per test'?0:1;
 return <div className="lab file-lab"><h4>Compare isolated and shared data</h4><Choice label="Database setup" value={shared} onChange={setShared} options={['Fresh fixture per test','Shared mutable database']}/><Choice label="Boundary parameter rows" value={added} onChange={setAdded} options={['4','5','6']}/><Result>{'Boundary cases: '+boundary+' | Invalid cases: 3 | Database cases: 2\nCollected: '+(boundary+5)+'\nTest write: rows = 1\nTest isolated: rows = '+secondRows+'\nIsolation assertion: '+(secondRows===0?'PASS':'FAIL — leaked shared state')}</Result><small>Illustrative run in write-then-read order; a real independent suite must pass in either order.</small></div>;
}
export default function TestingReliabilityLab({kind}:{kind:string}){
 switch(kind){
 case 'tr-1':return <Boundary/>;
 case 'tr-2':return <Scenario title="Control the dependency under test" label="Mock behavior" cases={{'Success':'status: ok | total: 5000\nfetch calls: 1 with INV-1','Timeout':'status: review_required | total: None\nfetch calls: 1','Invalid input':'ValueError: invoice ID required\nfetch calls: 0','Unexpected error':'RuntimeError propagated\nfetch calls: 1'}} note="Mock call records are not proof of a real provider contract."/>;
 case 'tr-3':return <Scenario title="Assert API contract and actual storage" label="Integration scenario" cases={{'Valid create':'HTTP 201\nRows: 1 | INV-1 amount: 5000','Duplicate changed amount':'HTTP 409\nRows: 1 | INV-1 amount: 5000\nOriginal unchanged','Invalid type':'HTTP 422\nRows: 1 | INV-1 amount: 5000\nNo extra write','Missing invoice':'HTTP 404\nRows: 1 | INV-1 amount: 5000'}} note="Each scenario starts with the original valid create when applicable. Real integration example uses ASGITransport and SQLite, not an external server."/>;
 case 'tr-4':return <Fixture/>;
 case 'tr-5':return <Scenario title="Assert forbidden side effects never get called" label="Failure scenario" cases={{'Valid proposal':'status: human_review\nSave calls: 1 | Notify calls: 1','Provider timeout':'status: review_required\nSave calls: 0 | Notify calls: 0','Malformed AI proposal':'reason: invalid_proposal\nSave calls: 0 | Notify calls: 0','Invalid invoice input':'ValueError\nAdviser calls: 0 | Save calls: 0 | Notify calls: 0','Storage failure':'OSError propagated\nSave calls: 1 | Notify calls: 0','Notification failure':'Error propagated\nSave calls: 1 | Notify calls: 1\nPrior save may be committed; reconcile'}} note="Mock calls are local interaction evidence; real remote effects require integration tests and reconciliation. No payment authorization."/>;
 default:return <p>Unknown testing-reliability simulation.</p>;
 }
}
