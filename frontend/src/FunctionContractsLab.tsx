import {useState} from 'react';

function Result({children}:{children:React.ReactNode}){
 return <div className="lesson-output" aria-live="polite"><small>Concept simulation — run the Python example for real execution</small><pre>{children}</pre></div>;
}
function Choice({label,value,onChange,options}:{label:string;value:string;onChange:(v:string)=>void;options:string[]}){
 return <label className="field">{label}<select aria-label={label} value={value} onChange={e=>onChange(e.target.value)}>{options.map(option=><option key={option}>{option}</option>)}</select></label>;
}
function Contract(){
 const [scenario,setScenario]=useState('Valid');
 const examples:Record<string,[unknown,number,string]>={'Valid':[3,2500,'Return: 7500 paise'],'Zero quantity':[0,2500,'Return: 0 paise'],'Negative quantity':[-1,2500,'ValueError: quantity cannot be negative'],'Numeric string':['3',2500,'TypeError: quantity must be an integer'],'Boolean':[true,2500,'TypeError: quantity must be an integer'],'Negative price':[3,-1,'ValueError: price cannot be negative']};
 const [quantity,unit_paise,result]=examples[scenario];
 return <div className="lab file-lab"><h4>Function input contract</h4><Choice label="Input scenario" value={scenario} onChange={setScenario} options={Object.keys(examples)}/><Result>{JSON.stringify({quantity,unit_paise})+'\n'+result}</Result><small>Quote quantity zero is allowed; a different customer policy may reject it.</small></div>;
}
function Defaults(){
 const [scenario,setScenario]=useState('Omit defaults'),[mode,setMode]=useState('Shared list default'),[calls,setCalls]=useState<string[]>([]);
 const cases:Record<string,string>={'Omit defaults':'qty=3, unit_paise=2500, discount_paise=0\nReturn: 7500','Named discount':'qty=4, unit_paise=1200, discount_paise=800\nReturn: 4000','Quantity by keyword':'TypeError: positional-only qty','Discount by position':'TypeError: keyword-only discount_paise','Excess discount':'ValueError: discount exceeds total'};
 return <div className="lab file-lab"><h4>Parameter binding and mutable defaults</h4><Choice label="Quote call" value={scenario} onChange={setScenario} options={Object.keys(cases)}/><Result>{cases[scenario]}</Result><Choice label="Default list policy" value={mode} onChange={v=>{setMode(v);setCalls([])}} options={['Shared list default','Fresh list with None']}/><div className="section-actions"><button className="button primary" onClick={()=>setCalls(c=>[...c,'urgent'])}>Add urgent</button><button className="button secondary" onClick={()=>setCalls(c=>[...c,'billing'])}>Add billing</button><button className="button secondary" onClick={()=>setCalls([])}>Reset</button></div><Result>{'Calls: '+calls.length+'\nLast result: '+JSON.stringify(mode==='Shared list default'?calls:calls.slice(-1))}</Result><small>The None pattern creates a fresh list when the caller omits it. Explicitly supplied lists can still be mutated.</small></div>;
}
function Pure(){
 const [mode,setMode]=useState('Return total'),[flagMode,setFlagMode]=useState('Return new list');
 return <div className="lab file-lab"><h4>Return values and mutation</h4><Choice label="Calculation output" value={mode} onChange={setMode} options={['Return total','Print total']}/><Result>{mode==='Return total'?'Caller receives: 9500\nstdout: (empty)':'Caller receives: None\nstdout: display: 9500'}</Result><Choice label="Flag implementation" value={flagMode} onChange={setFlagMode} options={['Return new list','Mutate original list']}/><Result>{'Original after call: '+JSON.stringify(flagMode==='Return new list'?['mismatch']:['mismatch','large_total'])+'\nReturned list: ["mismatch","large_total"]'}</Result></div>;
}
function Arguments(){
 const [scenario,setScenario]=useState('Unpack positional and named');
 const cases:Record<string,string>={'Unpack positional and named':"a = 5\nargs = (6, 7)\nkwargs = {'x': 8}",'Sum three amounts':'sum_amounts(100,200,300) → 600','Allowed review options':"invoice_id = 'INV-101'\npriority = 'high'\nnote = ''",'Unknown approved option':'ValueError: unexpected review option','Duplicate invoice ID':'TypeError: multiple values for invoice_id'};
 return <div className="lab file-lab"><h4>Argument unpacking and safe forwarding</h4><Choice label="Argument scenario" value={scenario} onChange={setScenario} options={Object.keys(cases)}/><Result>{cases[scenario]}</Result><small>Known keys still require value validation and authorization.</small></div>;
}
function Closure(){
 const [a,setA]=useState(0),[b,setB]=useState(0),[mode,setMode]=useState('Late binding'),[amount,setAmount]=useState('300');
 const limits=mode==='Late binding'?[500,500]:[100,500];
 return <div className="lab file-lab"><h4>Independent closures and captured limits</h4><div className="section-actions"><button className="button primary" onClick={()=>setA(v=>v+1)}>Increment A</button><button className="button secondary" onClick={()=>setB(v=>v+1)}>Increment B</button><button className="button secondary" onClick={()=>{setA(0);setB(0)}}>Reset counters</button></div><Result>{'A: '+a+'\nB: '+b}</Result><Choice label="Loop capture" value={mode} onChange={setMode} options={['Late binding','Default-bound limits']}/><Choice label="Amount" value={amount} onChange={setAmount} options={['50','300','500']}/><Result>{'Limits: '+limits.join(', ')+'\nChecks: ['+limits.map(l=>Number(amount)>=l?'True':'False').join(', ')+']'}</Result><small>Conceptual counters are independent, not durable or thread-safe business state.</small></div>;
}
export default function FunctionContractsLab({kind}:{kind:string}){
 switch(kind){case 'fc-1':return <Contract/>;case 'fc-2':return <Defaults/>;case 'fc-3':return <Pure/>;case 'fc-4':return <Arguments/>;case 'fc-5':return <Closure/>;default:return <p>Unknown function contract simulation.</p>}
}
