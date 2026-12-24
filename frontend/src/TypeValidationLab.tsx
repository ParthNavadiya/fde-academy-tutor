import {useState} from 'react';
const exampleTypes=['3','"3"','true','-1','0'];
function Result({children}:{children:React.ReactNode}){return <div className="lesson-output" aria-live="polite"><small>Simulated result</small><pre>{children}</pre></div>}
function Choice({label,value,onChange,options}:{label:string;value:string;onChange:(s:string)=>void;options:string[]}){return <label className="field">{label}<select value={value} onChange={e=>onChange(e.target.value)}>{options.map(v=><option key={v} value={v}>{v}</option>)}</select></label>}
function Contract(){
 const [raw,setRaw]=useState('3'),[checked,setChecked]=useState(true);
 const value=JSON.parse(raw);const accepted=typeof value==='number'&&Number.isInteger(value)&&value>0;
 const result=checked?(accepted?String(value*50000):'Rejected: expected positive integer'):typeof value==='string'?'String repetition: '+value.repeat(2):String(Number(value)*2);
 return <div className="lab file-lab"><h4>Type annotation versus runtime contract</h4><p>Choose a Python-like argument. Checked calculation uses 50000 paise; unchecked demonstration multiplies by 2 to keep string repetition small.</p><Choice label="Quantity input" value={raw} onChange={setRaw} options={exampleTypes}/><label className="check-row"><input type="checkbox" checked={checked} onChange={e=>setChecked(e.target.checked)}/> Enable runtime checks</label><Result>{result}</Result></div>;
}
function Nullable(){
 const [cause,setCause]=useState('null'),[notes,setNotes]=useState(false);
 const obj={id:101,status:'open',...(cause==='missing'?{}:{cause:cause==='null'?null:'network'}),...(notes?{notes:'Reviewed'}:{})};
 return <div className="lab file-lab"><h4>Missing versus nullable fields</h4><p>TypedDict describes the shape; this simulator applies an explicit runtime contract.</p><Choice label="Cause field" value={cause} onChange={setCause} options={['null','network','missing']}/><label className="check-row"><input type="checkbox" checked={notes} onChange={e=>setNotes(e.target.checked)}/> Include optional notes</label><Result>{JSON.stringify(obj,null,2)+'\n'+(cause==='missing'?'Invalid: required cause missing':cause==='null'?'Valid: cause is Unknown':'Valid: cause is NETWORK')}</Result></div>;
}
function Domain(){
 const [tags,setTags]=useState<string[]>([]),[text,setText]=useState('Server down');
 return <div className="lab file-lab"><h4>Independent records and fake provider</h4><p>default_factory creates a distinct list per ticket. Fake classifier is deterministic and does not call an LLM.</p><div className="file-lab-metrics"><div><small>Ticket A tags</small><strong>{JSON.stringify(tags)}</strong></div><div><small>Ticket B tags</small><strong>[]</strong></div></div><div className="section-actions"><button className="button primary" onClick={()=>setTags(t=>[...t,'urgent'])}>Append urgent to A</button><button className="button secondary" onClick={()=>setTags([])}>Reset tags</button></div><label className="field">Ticket title<input value={text} onChange={e=>setText(e.target.value)}/></label><Result>{'Fake provider: '+(text.toLowerCase().includes('server down')?'high':'low')}</Result></div>
}
function Model(){
 const [raw,setRaw]=useState('{"title":"Server down","quantity":"3"}');
 let msg:string;
 try{const d=JSON.parse(raw);if(!d||typeof d!=='object'||Array.isArray(d))msg='Expected object';else if(typeof d.title!=='string')msg='ValidationError: title';else if(!Object.hasOwn(d,'quantity'))msg='ValidationError: quantity missing';else if(typeof d.quantity==='number'&&Number.isSafeInteger(d.quantity)||typeof d.quantity==='string'&&/^[+-]?\d+$/.test(d.quantity.trim())&&Number.isSafeInteger(Number(d.quantity)))msg='Accepted: quantity = '+Number(d.quantity)+' (int)';else msg='ValidationError: quantity int parsing'}catch{msg='Malformed JSON'}
 return <div className="lab file-lab"><h4>Pydantic lax validation simulator</h4><p>Simplified numeric string example, not Pydantic’s full conversion table. Actual validation runs in the Python playground.</p><label className="field">Ticket payload<textarea rows={4} value={raw} onChange={e=>setRaw(e.target.value)}/></label><div className="section-actions">{[['Numeric string','{"title":"Server down","quantity":"3"}'],['Invalid integer','{"title":"Server down","quantity":"abc"}'],['Missing field','{"title":"Server down"}']].map(([n,v])=><button className="button secondary" key={n} onClick={()=>setRaw(v)}>{n}</button>)}</div><Result>{msg}</Result></div>;
}
function Strict(){
 const [q,setQ]=useState('3'),[total,setTotal]=useState('150000'),[extra,setExtra]=useState(false);
 const qty=JSON.parse(q);const expected=typeof qty==='number'&&Number.isInteger(qty)?qty*50000:null;
 const result=extra?'Rejected: unexpected field':typeof qty!=='number'||!Number.isInteger(qty)?'Rejected: strict integer required':qty<1||qty>10?'Rejected: quantity must be 1–10':!/^\d+$/.test(total)||Number(total)<=0?'Rejected: positive integer total required':Number(total)!==expected?'Rejected: Total mismatch':'Accepted: total_minor '+expected;
 return <div className="lab file-lab"><h4>Strict and cross-field validation</h4><Choice label="Quantity (JSON value)" value={q} onChange={setQ} options={exampleTypes}/><label className="field">Claimed total (paise)<input value={total} onChange={e=>setTotal(e.target.value)}/></label><label className="check-row"><input type="checkbox" checked={extra} onChange={e=>setExtra(e.target.checked)}/> Include undeclared field</label><Result>{result}</Result><small>Backend must fetch the actual price; validating a claimed total does not verify the price itself.</small></div>;
}
function Nested(){
 const [qty,setQty]=useState(3),[cause,setCause]=useState('null');
 const total=60000+qty*50000;
 return <div className="lab file-lab"><h4>Nested invoice and public response</h4><label className="field">Second item's quantity: {qty}<input type="range" min={0} max={8} value={qty} onChange={e=>setQty(+e.target.value)}/></label><div className="lesson-table-wrap"><table className="lesson-table"><thead><tr><th>Item</th><th>Quantity</th><th>Price (paise)</th></tr></thead><tbody><tr><td>0</td><td>2</td><td>30000</td></tr><tr><td>1</td><td>{qty}</td><td>50000</td></tr></tbody></table></div><Result>{qty===0?'ValidationError: items[1].quantity must be positive':JSON.stringify({invoice_id:'INV-101',total_minor:total},null,2)}</Result><Choice label="Ticket cause contract" value={cause} onChange={setCause} options={['null','network','missing']}/><Result>{cause==='missing'?'Rejected: required cause missing':'Accepted: '+JSON.stringify({cause:cause==='null'?null:'network',notes:null})}</Result></div>;
}
function Api(){
 const [title,setTitle]=useState('Server down'),[proposal,setProposal]=useState('{"priority":"high"}');
 let valid=false;let priority='';
 try{const d=JSON.parse(proposal);valid=!!d&&typeof d==='object'&&!Array.isArray(d)&&Object.keys(d).length===1&&['low','medium','high'].includes(d.priority);if(valid)priority=d.priority}catch{}
 const status=title.length<3?422:valid?201:502;
 return <div className="lab file-lab"><h4>API and AI output validation gate</h4><p>Simulated request, provider and response boundaries. No network, real model or record writes.</p><label className="field">Ticket title<input value={title} onChange={e=>setTitle(e.target.value)}/></label><label className="field">Fake model JSON<textarea rows={3} value={proposal} onChange={e=>setProposal(e.target.value)}/></label><div className="section-actions"><button className="button secondary" onClick={()=>setProposal('{"priority":"high"}')}>Valid proposal</button><button className="button secondary" onClick={()=>setProposal('{"priority":"unknown"}')}>Unknown priority</button><button className="button secondary" onClick={()=>setProposal('{"priority":"high","action":"delete"}')}>Unexpected field</button></div><ol className="lab-step-list"><li className={title.length>=3?'done':'active'}>Request: {title.length>=3?'accepted':'invalid'}</li><li className={title.length>=3&&valid?'done':'active'}>Provider: {title.length<3?'not called':valid?'schema valid':'invalid output'}</li><li>Policy and authorization still required; omitted in this demo.</li></ol><Result>{'HTTP '+status+'\n'+(status===201?JSON.stringify({title,priority,status:'open'},null,2):status===422?'Invalid request':'Invalid model output')}</Result></div>;
}
export default function TypeValidationLab({kind}:{kind:string}){
 switch(kind){case 'type-contract':return <Contract/>;case 'type-nullable':return <Nullable/>;case 'type-dataclass':return <Domain/>;case 'type-pydantic':return <Model/>;case 'type-strict':return <Strict/>;case 'type-nested':return <Nested/>;case 'type-api':return <Api/>;default:return <p>Unknown validation simulation.</p>}
}
