import {useState} from 'react';

const initialText='Ticket 1: Server down\nTicket 2: Login error\n';
const extraText='Ticket 3: Payment failed\n';
const splitLines=(s:string)=>s.match(/[^\n]*\n|[^\n]+$/g)||[];
function Result({children}:{children:React.ReactNode}) {
 return <div className="lesson-output" aria-live="polite"><small>Simulated result</small><pre>{children}</pre></div>;
}
function FileModes(){
 const [exists,setExists]=useState(true),[content,setContent]=useState(initialText),[mode,setMode]=useState('a'),[text,setText]=useState(extraText),[result,setResult]=useState('Choose an operation.'),[cursor,setCursor]=useState(0),[method,setMethod]=useState('readline'),[sample,setSample]=useState('નમસ્તે');
 function run(){
  if(mode==='r'){setResult(exists?content||'(Empty file)':'FileNotFoundError: tickets.txt');return}
  if(mode==='x'&&exists){setResult('FileExistsError: tickets.txt');return}
  setContent(mode==='a'&&exists?content+text:text);setExists(true);setCursor(0);setResult('Write successful: '+Array.from(text).length+' characters');
 }
 const lines=splitLines(content);
 return <div className="lab file-lab"><h4>File operation simulator</h4><p>Practice on a virtual file, not your MacBook filesystem.</p>
 <label className="check-row"><input type="checkbox" checked={exists} onChange={e=>{setExists(e.target.checked);if(!e.target.checked)setContent('');setCursor(0);setResult('File state changed.')}}/> tickets.txt exists</label>
 <div className="lesson-output"><small>Current content</small><pre>{exists?content||'(Empty file)':'(File missing)'}</pre></div>
 <label className="field">File mode<select value={mode} onChange={e=>setMode(e.target.value)}><option value="r">r — read</option><option value="w">w — overwrite</option><option value="a">a — append</option><option value="x">x — exclusive creation</option></select></label>
 {mode!=='r'&&<label className="field">Text to write<textarea rows={3} value={text} onChange={e=>setText(e.target.value)}/></label>}
 <div className="section-actions"><button className="button primary" onClick={run}>Execute file operation</button><button className="button secondary" onClick={()=>{setExists(true);setContent(initialText);setMode('a');setText(extraText);setCursor(0);setResult('Reset.')}}>Reset file</button></div><Result>{result}</Result>
 <div className="lab-subsection"><h4>Reading methods and cursor</h4><p>The cursor advances through lines. The example models sequential line reads.</p>
 <div className="lab-lines">{lines.map((line,i)=><div key={i} className={cursor===i?'active':''}><small>{i+1}</small><span>{line.trimEnd()}</span>{cursor===i&&<b>Cursor</b>}</div>)}{cursor>=lines.length&&<small>EOF</small>}</div>
 <label className="field">Read method<select value={method} onChange={e=>setMethod(e.target.value)}><option>readline</option><option>read</option><option>readlines</option></select></label>
 <div className="section-actions"><button className="button secondary" disabled={!exists} onClick={()=>{setResult(JSON.stringify(method==='readline'?lines[cursor]||'':method==='readlines'?lines.slice(cursor):lines.slice(cursor).join('')));setCursor(method==='readline'?Math.min(cursor+1,lines.length):lines.length)}}>Read file</button><button className="button secondary" onClick={()=>{setCursor(0);setResult('seek(0): reset cursor')}}>seek(0)</button></div></div>
 <div className="lab-subsection"><h4>UTF-8 encoding</h4><label className="field">Text to encode<input value={sample} onChange={e=>setSample(e.target.value)}/></label><div className="file-lab-metrics"><div><small>Unicode code points</small><strong>{Array.from(sample).length}</strong></div><div><small>UTF-8 bytes</small><strong>{new TextEncoder().encode(sample).length}</strong></div></div></div>
 </div>;
}
function ContextLab(){
 const [fail,setFail]=useState(true),[step,setStep]=useState(-1),[suppress,setSuppress]=useState(false);
 const stages=['__enter__: acquire file','with block: '+(fail?'raise ValueError':'process successfully'),'__exit__: close resource',fail?(suppress?'Exception suppressed (truthy __exit__)':'ValueError propagates to caller'):'Completed normally'];
 return <div className="lab file-lab"><h4>Context manager lifecycle</h4><p>See when cleanup executes, even on ordinary exception unwinding.</p><label className="check-row"><input type="checkbox" checked={fail} onChange={e=>{setFail(e.target.checked);setStep(-1)}}/> Raise ValueError in the block</label><label className="check-row"><input type="checkbox" checked={suppress} onChange={e=>{setSuppress(e.target.checked);setStep(-1)}}/> Custom __exit__ returns True (suppresses an error)</label>
 <ol className="lab-step-list">{stages.map((s,i)=><li key={i} className={step===i?'active':i<step?'done':''}>{s}</li>)}</ol><div className="file-lab-metrics"><div><small>Resource</small><strong>{step<0?'Not opened':step<2?'Open':'Closed'}</strong></div><div><small>Exception outcome</small><strong>{step<3?'Pending':fail?suppress?'Suppressed':'Visible':'None'}</strong></div></div><button className="button primary" onClick={()=>setStep(step===3?-1:step+1)}>{step===3?'Reset':'Next lifecycle stage'}</button></div>;
}
function PathLab(){
 const [name,setName]=useState('policy.txt');
 const root='/demo/intake';
 const base=name.startsWith('/')?name:root+'/'+name;
 const parts:string[]=[];for(const part of base.split('/')){if(part==='..')parts.pop();else if(part&&part!=='.')parts.push(part)}
 const resolved='/'+parts.join('/');
 const inside=resolved===root||resolved.startsWith(root+'/');
 const exists=[root+'/policy.txt',root+'/tickets.csv',root+'/invoice.pdf'].includes(resolved);
 const supported=/\.(txt|csv|pdf|json)$/i.test(resolved);
 return <div className="lab file-lab"><h4>Path containment simulator</h4><p>Virtual approved root: <code>{root}</code>. This normalizes path segments, not symlinks or real filesystem permissions.</p><label className="field">Candidate file path<input value={name} onChange={e=>setName(e.target.value)}/></label><div className="section-actions">{['policy.txt','../private.txt','/demo/intake-other/policy.txt','missing.txt'].map(n=><button key={n} className="button secondary" onClick={()=>setName(n)}>{n}</button>)}</div><Result>{'Resolved: '+resolved+'\n'+(!inside?'REJECT: outside intake':!supported?'REJECT: unsupported file type':!exists?'MISSING: file not found':'ACCEPT: existing approved file')}</Result></div>;
}
const validJSON='{"id":"INV-101","quantity":3,"unit_price_minor":25000}';
function JSONLab(){
 const [raw,setRaw]=useState(validJSON);
 let result:string;
 try{
  const d=JSON.parse(raw);
  if(!d||typeof d!=='object'||Array.isArray(d))result='Schema error: expected object';
  else if(typeof d.id!=='string'||!d.id)result='Schema error: invalid id';
  else if(!Number.isSafeInteger(d.quantity)||d.quantity<=0)result='Schema error: invalid quantity';
  else if(!Number.isSafeInteger(d.unit_price_minor)||d.unit_price_minor<=0)result='Schema error: invalid unit_price_minor';
  else if(!Number.isSafeInteger(d.quantity*d.unit_price_minor))result='Business error: amount exceeds demo integer range';
  else result='VALID\n'+JSON.stringify({...d,total_minor:d.quantity*d.unit_price_minor},null,2);
 }catch{result='Syntax error: malformed JSON'}
 return <div className="lab file-lab"><h4>JSON syntax and business validation</h4><p>Edit synthetic JSON or try the invalid samples. The browser models the Python validator; it never executes JSON as code.</p><label className="field">Invoice JSON<textarea rows={5} value={raw} onChange={e=>setRaw(e.target.value)}/></label><div className="section-actions"><button className="button secondary" onClick={()=>setRaw(validJSON)}>Valid invoice</button><button className="button secondary" onClick={()=>setRaw('{"id":"INV-102","quantity":-1,"unit_price_minor":100}')}>Negative quantity</button><button className="button secondary" onClick={()=>setRaw('{"id":')}>Malformed JSON</button><button className="button secondary" onClick={()=>setRaw('{"id":"INV-103","quantity":true,"unit_price_minor":100}')}>Wrong type</button></div><Result>{result}</Result></div>;
}
function CSVLab(){
 const [duplicate,setDuplicate]=useState(true),[invalid,setInvalid]=useState(true),[qty,setQty]=useState(3);
 const rows=[{id:'B1',qty:2,price:30000},{id:'B2',qty,price:50000},...(duplicate?[{id:'B1',qty:2,price:30000}]:[]),...(invalid?[{id:'B3',qty:-1,price:10000}]:[])];
 const seen=new Set<string>();let revenue=0;let accepted=0;
 const reviewed=rows.map(r=>{const reason=r.qty<=0?'Rejected: nonpositive quantity':seen.has(r.id)?'Rejected: duplicate':'Accepted';if(reason==='Accepted'){seen.add(r.id);accepted++;revenue+=r.qty*r.price}return {...r,reason}});
 return <div className="lab file-lab"><h4>CSV booking import dry run</h4><p>Simulated rows after parsing. Use the runnable Python example for actual CSV parsing and quoting.</p><label className="field">B2 ticket quantity: {qty}<input type="range" min={1} max={10} value={qty} onChange={e=>setQty(+e.target.value)}/></label><label className="check-row"><input type="checkbox" checked={duplicate} onChange={e=>setDuplicate(e.target.checked)}/> Include duplicate B1</label><label className="check-row"><input type="checkbox" checked={invalid} onChange={e=>setInvalid(e.target.checked)}/> Include invalid B3</label><div className="lesson-table-wrap"><table className="lesson-table"><thead><tr><th>ID</th><th>Qty</th><th>Price (paise)</th><th>Status</th></tr></thead><tbody>{reviewed.map((r,i)=><tr key={i}><td>{r.id}</td><td>{r.qty}</td><td>{r.price}</td><td className={r.reason==='Accepted'?'lab-ok':'lab-bad'}>{r.reason}</td></tr>)}</tbody></table></div><div className="file-lab-metrics"><div><small>Accepted / rejected</small><strong>{accepted} / {rows.length-accepted}</strong></div><div><small>Accepted revenue</small><strong>₹{(revenue/100).toLocaleString('en-IN')}</strong></div></div></div>;
}
function StreamLab(){
 const [gib,setGib]=useState(5),[mib,setMib]=useState(1);
 const count=Math.ceil(gib*1024/mib);
 return <div className="lab file-lab"><h4>Streaming and memory calculator</h4><p>Illustrative input-buffer sizes, not measured process RAM; OS, decoding, local LLMs, and downstream state need additional memory.</p><label className="field">File size: {gib} GiB<input type="range" min={1} max={10} value={gib} onChange={e=>setGib(+e.target.value)}/></label><label className="field">Chunk size (MiB)<select value={mib} onChange={e=>setMib(+e.target.value)}>{[1,2,4,8,16,32,64].map(n=><option key={n}>{n}</option>)}</select></label><div className="file-lab-metrics"><div><small>Data read total</small><strong>{gib*1024} MiB</strong></div><div><small>Nonempty chunk reads</small><strong>{count.toLocaleString('en-IN')}</strong></div></div><div className="lab-subsection"><small>Read everything — {gib} GiB input</small><div className="progress"><span style={{width:'100%',background:'#c96d75'}}/></div><small>Read one chunk — {mib} MiB input</small><div className="progress"><span style={{width:100*mib/(gib*1024)+'%',minWidth:2,background:'var(--success)'}}/></div><p>Working input buffer is about {(gib*1024/mib).toLocaleString('en-IN',{maximumFractionDigits:1})}× smaller. This simulator does not allocate large files.</p></div></div>;
}
function PDFLab(){
 const [scan,setScan]=useState(true),[third,setThird]=useState(true);
 const pages=['Annual leave: 20 days',scan?'':'Holiday entitlement applies to eligible staff',third?'Manager approval required':''];
 const usable=pages.filter(Boolean).length;
 return <div className="lab file-lab"><h4>PDF extraction coverage simulator</h4><p>Illustrative post-parser text, not actual PDF extraction or OCR.</p><label className="check-row"><input type="checkbox" checked={scan} onChange={e=>setScan(e.target.checked)}/> Page 2 is scanned / no embedded text</label><label className="check-row"><input type="checkbox" checked={third} onChange={e=>setThird(e.target.checked)}/> Page 3 text extraction succeeds</label><div className="lab-lines">{pages.map((text,i)=><div key={i}><small>Page {i+1}</small><span>{text||'No extracted text — REVIEW / OCR'}</span><b className={text?'lab-ok':'lab-bad'}>{text?'Usable':'Review'}</b></div>)}</div><div className="file-lab-metrics"><div><small>Nonempty coverage</small><strong>{(100*usable/3).toFixed(1)}%</strong></div><div><small>Pages flagged</small><strong>{3-usable}</strong></div></div><small>Coverage is not text accuracy. Review missing pages before indexing.</small></div>;
}
const stopWords=new Set(['the','a','is','of','what','how','does','can','i','for','to','and','are']);
const words=(s:string)=>new Set((s.toLowerCase().match(/[a-z]+/g)||[]).filter(x=>!stopWords.has(x)));
function RAGLab(){
 const [query,setQuery]=useState('annual leave'),[tenant,setTenant]=useState('A'),[size,setSize]=useState(4),[overlap,setOverlap]=useState(1),[updated,setUpdated]=useState(false);
 const docs=[{tenant:'A',source:'leave.pdf',page:1,text:updated?'Annual leave is twenty five days':'Annual leave is twenty days'},{tenant:'A',source:'leave.pdf',page:2,text:'Manager approval required'},{tenant:'B',source:'leave.pdf',page:1,text:'Annual leave is thirty days'}];
 const doc=docs[0].text.split(' ');const chunks:string[]=[];
 for(let start=0;start<doc.length;start+=size-overlap){chunks.push(doc.slice(start,start+size).join(' '));if(start+size>=doc.length)break}
 const q=words(query);const matches=docs.filter(d=>d.tenant===tenant).map(d=>({...d,score:[...words(d.text)].filter(w=>q.has(w)).length})).filter(d=>d.score>0).sort((a,b)=>b.score-a.score);
 return <div className="lab file-lab"><h4>Chunking and authorized retrieval simulator</h4><p>Word chunking and lexical overlap baseline. No actual embeddings or LLM calls. Retrieval scores whole synthetic page records in this demonstration; production indexes the chunks.</p>
 <label className="field">Chunk size (words): {size}<input type="range" min={2} max={6} value={size} onChange={e=>{setSize(+e.target.value);setOverlap(n=>Math.min(n,+e.target.value-1))}}/></label><label className="field">Overlap (words): {overlap}<input type="range" min={0} max={size-1} value={overlap} onChange={e=>setOverlap(+e.target.value)}/></label><small>Stride = {size-overlap} words</small><div className="lab-lines">{chunks.map((c,i)=><div key={i}><small>Chunk {i+1}</small><span>{c}</span></div>)}</div>
 <label className="field">Simulated authorized tenant<select value={tenant} onChange={e=>setTenant(e.target.value)}><option>A</option><option>B</option></select></label><label className="check-row"><input type="checkbox" checked={updated} onChange={e=>setUpdated(e.target.checked)}/> Activate updated Tenant A leave policy</label><label className="field">Question<input value={query} onChange={e=>setQuery(e.target.value)}/></label><div className="section-actions">{['annual leave','manager approval','travel reimbursement'].map(t=><button className="button secondary" key={t} onClick={()=>setQuery(t)}>{t}</button>)}</div>
 <Result>{matches.length?matches.map(d=>d.text+' ['+d.source+' page '+d.page+'; score '+d.score+']').join('\n'):'Insufficient evidence — abstain.'}</Result><small>Tenant filter applied before scoring. Lexical overlap is not proof of relevance; verify source evidence.</small></div>;
}

export default function FileHandlingLab({kind}:{kind:string}){
 switch(kind){
  case 'file-modes':return <FileModes/>;
  case 'file-context':return <ContextLab/>;
  case 'file-paths':return <PathLab/>;
  case 'file-json':return <JSONLab/>;
  case 'file-csv':return <CSVLab/>;
  case 'file-stream':return <StreamLab/>;
  case 'file-pdf':return <PDFLab/>;
  case 'file-rag':return <RAGLab/>;
  default:return <p>Unknown file-handling simulation.</p>;
 }
}
