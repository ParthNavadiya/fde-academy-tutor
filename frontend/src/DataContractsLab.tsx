import {useState} from 'react';

function Result({children}:{children:React.ReactNode}){
 return <div className="lesson-output" aria-live="polite"><small>Concept simulation — use the Python example for actual execution</small><pre>{children}</pre></div>;
}
function Choice({label,value,onChange,options}:{label:string;value:string;onChange:(v:string)=>void;options:string[]}){
 return <label className="field">{label}<select aria-label={label} value={value} onChange={e=>onChange(e.target.value)}>{options.map(x=><option key={x}>{x}</option>)}</select></label>;
}
function Dataclass(){
 const [scenario,setScenario]=useState('Valid integer');
 const cases:Record<string,string>={'Valid integer':"InvoiceLine(sku='A', quantity=2, unit_price_paise=1500)\nEqual values: True\nSame identity: False\nTotal: 3000 paise\nasdict: {'sku': 'A', 'quantity': 2, 'unit_price_paise': 1500}",'Unchecked string':"InvoiceLine(sku='A', quantity='2', unit_price_paise=3)\nConstructor accepts string\nTotal: '222' (str, not money)"};
 return <div className="lab file-lab"><h4>Generated dataclass operations</h4><Choice label="Dataclass input" value={scenario} onChange={setScenario} options={Object.keys(cases)}/><Result>{cases[scenario]}</Result><small>The plain dataclass has no automatic runtime type enforcement.</small></div>;
}
function Defaults(){
 const [notes,setNotes]=useState<string[]>([]),[nested,setNested]=useState<string[]>([]),[quantity,setQuantity]=useState('3'),[replacement,setReplacement]=useState('No replacement');
 function replace(){if(quantity==='0'){setReplacement('ValueError: positive quantity and nonnegative price required; original unchanged');return}setReplacement('Replacement total: '+(Number(quantity)*1500)+' paise')}
 return <div className="lab file-lab"><h4>Fresh lists, frozen values and replace</h4><div className="section-actions"><button className="button primary" onClick={()=>setNotes(v=>[...v,'Review'])}>Add note to A</button><button className="button secondary" onClick={()=>setNested(v=>[...v,'Mutable inside'])}>Mutate frozen nested list</button><button className="button secondary" onClick={()=>{setNotes([]);setNested([]);setReplacement('No replacement');setQuantity('3')}}>Reset drafts</button></div><Result>{'A notes: '+JSON.stringify(notes)+'\nB notes: []\nFrozen nested: '+JSON.stringify(nested)}</Result><Choice label="Replacement quantity" value={quantity} onChange={setQuantity} options={['3','0']}/><button className="button primary" onClick={replace}>Replace frozen line</button><Result>{'Original total: 3000 paise\n'+replacement}</Result><small>Frozen field assignment is blocked; nested mutable objects can still change.</small></div>;
}
function Checked(){
 const [scenario,setScenario]=useState('Valid integers'),[mode,setMode]=useState('Annotated only');
 const cases:Record<string,[string,string]>={'Valid integers':['3000 (int)','3000 (int)'],'Numeric string':["'222' (str)",'TypeError: quantity and price must be integers'],'Boolean quantity':['3 (int)','TypeError: quantity and price must be integers'],'Zero quantity':['0 (int)','ValueError: positive quantity and nonnegative price required'],'Negative price':['-1 (int)','ValueError: positive quantity and nonnegative price required'],'Zero price':['0 (int)','0 (int)']};
 return <div className="lab file-lab"><h4>Type hints versus runtime checks</h4><Choice label="Input scenario" value={scenario} onChange={setScenario} options={Object.keys(cases)}/><Choice label="Function implementation" value={mode} onChange={setMode} options={['Annotated only','Runtime checked']}/><Result>{mode+'\n'+cases[scenario][mode==='Annotated only'?0:1]}</Result><small>Zero price is allowed; zero quantity is not. Exact int checks reject bool.</small></div>;
}
function Types(){
 const [scenario,setScenario]=useState('String 001'),[lookup,setLookup]=useState('Existing ID'),[generic,setGeneric]=useState('Integers');
 const cases:Record<string,string>={'String 001':'Normalized ID: 1 (int)','Integer 1':'Normalized ID: 1 (int)','Boolean':'TypeError: ID must be an integer or digit string','Fractional text':'ValueError: ID must contain 1 to 19 ASCII digits','Non-ASCII digits':'ValueError: ID must contain 1 to 19 ASCII digits','Zero':'ValueError: ID outside positive signed 64-bit range','Overflow':'ValueError: ID outside positive signed 64-bit range'};
 return <div className="lab file-lab"><h4>Union normalization, Optional and generics</h4><Choice label="ID input" value={scenario} onChange={setScenario} options={Object.keys(cases)}/><Choice label="Lookup result" value={lookup} onChange={setLookup} options={['Existing ID','Missing ID']}/><Choice label="Sequence items" value={generic} onChange={setGeneric} options={['Integers','Strings','Empty']}/><Result>{cases[scenario]+'\nLookup: '+(lookup==='Existing ID'?'Invoice A':'None')+'\nDisplay: '+(lookup==='Existing ID'?'Invoice A':'Not found')+'\nFirst item: '+(generic==='Integers'?'1 (int)':generic==='Strings'?'A (str)':'None')}</Result></div>;
}
function Boundary(){
 const [scenario,setScenario]=useState('Valid invoice');
 const cases:Record<string,string>={'Valid invoice':'Accepted: invoice 1\n2 × 1500 + 1 × 2000 = 5000 paise\nNormalized SKU: A','Numeric string':'Rejected: lines.0.quantity: int_type','Boolean quantity':'Rejected: lines.0.quantity: int_type','Extra status':'Rejected: status: extra_forbidden','Total mismatch':'Rejected: <model>: value_error\nDeclared 4999; calculated 5000','Empty lines':'Rejected: lines: too_short','Blank SKU':'Rejected: lines.0.sku: value_error','Nested extra field':'Rejected: lines.0.discount: extra_forbidden','Invalid currency':'Rejected: currency: literal_error'};
 return <div className="lab file-lab"><h4>Strict Pydantic invoice boundary</h4><Choice label="Invoice payload" value={scenario} onChange={setScenario} options={Object.keys(cases)}/><Result>{cases[scenario]}</Result><small>Schema acceptance is not factual verification, authorization or payment approval.</small></div>;
}
export default function DataContractsLab({kind}:{kind:string}){
 switch(kind){case 'dc-1':return <Dataclass/>;case 'dc-2':return <Defaults/>;case 'dc-3':return <Checked/>;case 'dc-4':return <Types/>;case 'dc-5':return <Boundary/>;default:return <p>Unknown data contract simulation.</p>}
}
