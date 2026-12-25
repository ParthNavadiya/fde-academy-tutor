import {useState} from 'react';

function Result({children}:{children:React.ReactNode}){
 return <div className="lesson-output" aria-live="polite"><small>Concept simulation — use the Python example for actual execution</small><pre>{children}</pre></div>;
}
function Choice({label,value,onChange,options}:{label:string;value:string;onChange:(v:string)=>void;options:string[]}){
 return <label className="field">{label}<select aria-label={label} value={value} onChange={e=>onChange(e.target.value)}>{options.map(x=><option key={x}>{x}</option>)}</select></label>;
}
function Overview(){
 const [count,setCount]=useState(0);
 const outputs=['words: 2','words: 1','words: 2'];
 return <div className="lab file-lab"><h4>Pull one document review at a time</h4><p>Input: ["Alpha beta", " ", "Gamma", "Not consumed"]</p><div className="section-actions"><button className="button primary" onClick={()=>setCount(c=>Math.min(3,c+1))} disabled={count===3}>Request next review</button><button className="button secondary" onClick={()=>setCount(0)}>Reset stream</button></div><Result>{'Provider calls: '+count+'\nResults: '+JSON.stringify(outputs.slice(0,count))+'\nCompleted events: '+count+'\nBlank input skipped'}</Result></div>;
}
function Lazy(){
 const [step,setStep]=useState(0),[size,setSize]=useState('2');
 const seen=[[],[' A '],[' A ',' ','B'],[' A ',' ','B','C']];
 const batches=size==='0'?'ValueError on advancement':size==='2'?'[(0, 1), (2, 3), (4,)]':'[(0, 1, 2), (3, 4)]';
 return <div className="lab file-lab"><h4>Lazy filtering and bounded batches</h4><div className="section-actions"><button className="button primary" onClick={()=>setStep(s=>Math.min(3,s+1))} disabled={step===3}>Advance next()</button><button className="button secondary" onClick={()=>setStep(0)}>Reset generator</button></div><Result>{'Seen: '+JSON.stringify(seen[step])+'\nYielded: '+JSON.stringify(['A','B','C'].slice(0,step))}</Result><Choice label="Batch size" value={size} onChange={setSize} options={['2','3','0']}/><Result>{'range(5) batches: '+batches}</Result><small>The growing seen trace is a teaching aid, not a bounded-memory production log.</small></div>;
}
function Outcomes(){
 const [scenario,setScenario]=useState('Successful provider');
 const cases:Record<string,string>={'Successful provider':'Result: words: 2\nEvents: start:review, success:review','Failing provider':'RuntimeError: provider unavailable (propagated)\nEvents: start:review, error:review','Blank text':'ValueError: nonblank text required\nEvents: start:review, error:review\nProvider calls: 0'};
 return <div className="lab file-lab"><h4>Decorator outcome and failure propagation</h4><Choice label="Review outcome" value={scenario} onChange={setScenario} options={Object.keys(cases)}/><Result>{cases[scenario]}</Result></div>;
}
function Iteration(){
 const [position,setPosition]=useState(0),[message,setMessage]=useState('Iterator created'),[opened,setOpened]=useState(false),[closed,setClosed]=useState(false);
 function advance(useDefault:boolean){if(position<2){setMessage('Yield: '+['A','B'][position]);setPosition(position+1)}else setMessage(useDefault?'Default: <end>':'StopIteration')}
 return <div className="lab file-lab"><h4>Iterator exhaustion and cleanup</h4><div className="section-actions"><button className="button primary" onClick={()=>advance(false)}>next()</button><button className="button secondary" onClick={()=>advance(true)}>next(default)</button><button className="button secondary" onClick={()=>{setPosition(0);setMessage('Fresh iterator')}}>Fresh generator</button></div><Result>{message+'\nConsumed: '+position+' / 2\nRemaining: '+JSON.stringify(['A','B'].slice(position))}</Result><div className="section-actions"><button className="button secondary" onClick={()=>{setOpened(true);setClosed(false)}}>Start tracked generator</button><button className="button secondary" onClick={()=>setClosed(true)} disabled={!opened||closed}>Close tracked generator</button></div><Result>{'Events: '+JSON.stringify(opened?(closed?['opened','closed']:['opened']):[])}</Result></div>;
}
function Wrappers(){
 const [scenario,setScenario]=useState('Positional text');
 const cases:Record<string,string>={'Positional text':'summarize("one two")\nReview: 2 words','Keyword text':'summarize(text="one two", prefix="Result")\nResult: 2 words','Blank text':'ValueError: text requires 3 characters after stripping','Missing text':"TypeError: missing a required argument: 'text'",'Duplicate text':"TypeError: multiple values for argument 'text'"};
 return <div className="lab file-lab"><h4>Bind and forward decorator arguments</h4><Choice label="Decorated call" value={scenario} onChange={setScenario} options={Object.keys(cases)}/><Result>{cases[scenario]+'\nWrapped name: summarize'}</Result></div>;
}
function Extension(){
 const [kind,setKind]=useState('text'),[extended,setExtended]=useState(false);
 return <div className="lab file-lab"><h4>Extend the parser registry</h4><Choice label="Document format" value={kind} onChange={setKind} options={['text','csv','pipe']}/><button className="button primary" onClick={()=>setExtended(v=>!v)}>{extended?'Remove pipe parser':'Register pipe parser'}</button><Result>{'Registered: '+(extended?'text, csv, pipe':'text, csv')+'\n'+(kind==='pipe'&&!extended?'ValueError: unsupported format':kind==='pipe'?'records: 3':'records: 2')+'\nCore process() unchanged'}</Result></div>;
}
function Principles(){
 const [provider,setProvider]=useState('CountSummarizer');
 const cases:Record<string,string>={'CountSummarizer':'words: 2\nContract: accepted','PrefixSummarizer':'summary: alpha beta\nContract: accepted','BrokenSummarizer':'None\nValueError: provider must return nonblank text'};
 return <div className="lab file-lab"><h4>Substitute compatible providers</h4><Choice label="Provider implementation" value={provider} onChange={setProvider} options={Object.keys(cases)}/><Result>{cases[provider]+'\nHealth check required by review: False'}</Result><small>Same method name is not proof of behavioral compatibility.</small></div>;
}
function Capstone(){
 const [scenario,setScenario]=useState('First tenant'),[rows,setRows]=useState<Record<string,{text:string,summary:string}>>({}),[calls,setCalls]=useState(0),[message,setMessage]=useState('Ready');
 function submit(){
  const key=scenario==='Other tenant'?'b/D1':'a/D1';
  const text=scenario==='Changed content'?'changed':scenario==='Other tenant'?'gamma':'alpha beta';
  const old=rows[key];
  if(old){setMessage(old.text===text?'Replay: '+old.summary:'ValueError: content conflict');return}
  setCalls(c=>c+1);
  if(scenario==='Invalid provider output'){setMessage('ValueError: invalid provider response');return}
  const summary='words: '+text.split(' ').length;
  setRows(v=>({...v,[key]:{text,summary}}));setMessage('Saved: '+summary);
 }
 return <div className="lab file-lab"><h4>Clean architecture review workflow</h4><Choice label="Review request" value={scenario} onChange={setScenario} options={['First tenant','Exact replay','Changed content','Other tenant','Invalid provider output']}/><div className="section-actions"><button className="button primary" onClick={submit}>Submit review</button><button className="button secondary" onClick={()=>{setRows({});setCalls(0);setMessage('Ready');setScenario('First tenant')}}>Reset workflow</button></div><Result>{message+'\nProvider calls: '+calls+'\nRows: '+Object.keys(rows).length+'\nScoped keys: '+JSON.stringify(Object.keys(rows))}</Result><small>Sequential memory simulation; not concurrent exactly-once processing or authorization.</small></div>;
}
export default function CleanPipelineLab({kind}:{kind:string}){
 switch(kind){case 'cp-1':return <Overview/>;case 'cp-2':return <Lazy/>;case 'cp-3':return <Outcomes/>;case 'cp-4':return <Iteration/>;case 'cp-5':return <Wrappers/>;case 'cp-6':return <Extension/>;case 'cp-7':return <Principles/>;case 'cp-8':return <Capstone/>;default:return <p>Unknown pipeline simulation.</p>}
}
