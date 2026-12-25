import {useEffect,useRef,useState} from 'react';
import {ArrowDown,BookOpen,CheckCircle2,ChevronLeft,ChevronRight,Code2,FileCode2,GitBranch,GraduationCap,Lightbulb,Play,Target} from 'lucide-react';
import FinalPythonLab from './FinalPythonLab';
import FunctionContractsLab from './FunctionContractsLab';
import OopClassesLab from './OopClassesLab';
import OopPillarsLab from './OopPillarsLab';
import DataContractsLab from './DataContractsLab';
import CleanPipelineLab from './CleanPipelineLab';
import ExceptionFlowLab from './ExceptionFlowLab';
import ValidationLoggingLab from './ValidationLoggingLab';
import ConcurrentWorkflowsLab from './ConcurrentWorkflowsLab';
import ReliableOperationsLab from './ReliableOperationsLab';
import TestingReliabilityLab from './TestingReliabilityLab';
import HttpContractsLab from './HttpContractsLab';
import PytestLab from './PytestLab';
import ApiIntegrationLab from './ApiIntegrationLab';
import DecoratorsStreamingLab from './DecoratorsStreamingLab';
import AsyncProgrammingLab from './AsyncProgrammingLab';
import TypeValidationLab from './TypeValidationLab';
import FileHandlingLab from './FileHandlingLab';
import {renderLab} from './section-labs.js';

export type Detail={diagram:string[];walkthrough:string[];mistake:string;practice_check:string};
export type Section={detail:Detail;id:string;number:string;title:string;concepts:string[];example:string;check:[string,string];interview:[string,string];tasks:string[];unit?:string;code?:string;flow?:string;solution?:string;bridge?:string;lab?:string;status?:string};
type Question=[string,string[],number,string];
type Attempt={score:number;total:number;date:string};
type Teaching={
 module_title:string;module_context:{concept:string;example:string;task:string;question:string;answer:string};
 intro?:string[];why?:string;diagram?:string[];comparison?:{title:string;headers:string[];rows:string[][]};
 architecture?:{title:string;root:string;nodes:[string,string][]};
 blocks?:{title:string;text:string;files?:{name:string;code:string}[];output?:string}[];
 interviews:[string,string][];assignment:string[];assignment_answer:string;quiz:Question[];quiz_source:string;lab?:string;expected_code_output?:string;
};
function Lab({kind}:{kind:string}){
 const ref=useRef<HTMLDivElement>(null);
 useEffect(()=>{const el=ref.current!;el.replaceChildren();renderLab(kind,el);return()=>el.replaceChildren()},[kind]);
 return <div ref={ref}/>;
}
function PricingLab(){
 const [qty,setQty]=useState(3),[price,setPrice]=useState(500),[tax,setTax]=useState(5);
 const base=qty*price, amount=base*tax/100;
 const rupee=(n:number)=>n.toLocaleString('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:2});
 return <div className="lab pricing-lab"><h4>Ticket pricing module simulator</h4><p>Change the function inputs and observe the return values. Tax is illustrative, not a real fare quote.</p>
 <div className="pricing-inputs">{([{label:'Number of tickets',value:qty,min:1,max:10,step:1,set:setQty},{label:'Price per ticket (₹)',value:price,min:100,max:2000,step:100,set:setPrice},{label:'Illustrative tax rate (%)',value:tax,min:0,max:28,step:1,set:setTax}]).map(x=><label key={x.label}><span>{x.label}<strong>{x.value}</strong></span><input type="range" min={x.min} max={x.max} step={x.step} value={x.value} onChange={e=>x.set(+e.target.value)}/></label>)}</div>
 <div className="pricing-results" aria-live="polite"><div><small>Base amount</small><strong>{rupee(base)}</strong></div><div><small>Tax amount</small><strong>{rupee(amount)}</strong></div><div className="pricing-total"><small>Final return value</small><strong>{rupee(base+amount)}</strong></div></div></div>;
}
function Flow({nodes,title}:{nodes:string[];title:string}){
 const [active,setActive]=useState(0);
 return <figure className="lesson-diagram flow-interactive" aria-label={'Visual explanation of '+title}><figcaption><strong><GitBranch size={18}/> How it works</strong><small>Step {active+1} of {nodes.length}</small></figcaption>
 <ol className="diagram-nodes">{nodes.map((node,i)=><li key={i}><button className={'diagram-node '+(i===active?'node-active':i<active?'node-past':'')} aria-pressed={i===active} onClick={()=>setActive(i)}><span className="diagram-number">{i<active?<CheckCircle2 size={15}/>:i+1}</span><strong>{node}</strong></button>{i<nodes.length-1&&<span aria-hidden="true" className="diagram-arrow"><ArrowDown size={18}/></span>}</li>)}</ol>
 <div className="flow-current" aria-live="polite"><small>Current stage</small><strong>{nodes[active]}</strong><div className="flow-buttons"><button className="button secondary" disabled={active===0} onClick={()=>setActive(n=>n-1)}><ChevronLeft size={15}/> Back</button><button className="button secondary" disabled={active===nodes.length-1} onClick={()=>setActive(n=>n+1)}>Next stage <ChevronRight size={15}/></button></div></div></figure>;
}
function SourceFile({name,code}:{name:string;code:string}){
 const [copied,setCopied]=useState(false),[copyError,setCopyError]=useState(false);
 return <div className="source-file"><div className="source-header"><span><FileCode2 size={15}/>{name}</span><button className="button secondary" onClick={async()=>{try{await navigator.clipboard.writeText(code);setCopied(true);setCopyError(false)}catch{setCopied(false);setCopyError(true)}}}>{copied?'Copied':'Copy'}</button></div><pre className="section-code"><code>{code}</code></pre>{copyError&&<small role="status">Clipboard unavailable. Select and copy the code manually.</small>}</div>;
}
function KnowledgeCheck({content,attempts,approved,onGrade,namePrefix}:{namePrefix:string;content:Teaching;attempts:Attempt[];approved:boolean;onGrade:(answers:number[])=>Promise<{score:number;total:number}>}){
 const [answers,setAnswers]=useState<Record<number,number>>({}),[result,setResult]=useState<{score:number;total:number}>(),[busy,setBusy]=useState(false),[error,setError]=useState('');
 const questions=content.quiz;
 return <section className="lesson-block assessment-block" id={namePrefix+"-assessment"}><div className="lesson-block-heading"><GraduationCap size={21}/><div><h3>Knowledge check</h3><span>5 questions · 100 marks · {content.quiz_source==='authored'?'Lesson assessment':'Curriculum recall assessment'}</span></div></div>
 {questions.map(([prompt,choices,correct,explanation],i)=><fieldset key={i} className="lesson-question"><legend>{i+1}. {prompt}</legend>{choices.map((choice,j)=><label key={j} className={'lesson-choice '+(result?(j===correct?'choice-correct':answers[i]===j?'choice-wrong':''):answers[i]===j?'choice-selected':'')}><input type="radio" name={namePrefix+i} disabled={!!result||busy} checked={answers[i]===j} onChange={()=>setAnswers(a=>({...a,[i]:j}))}/><span>{choice}</span></label>)}{result&&<div className={answers[i]===correct?'answer-correct':'answer-wrong'}>{answers[i]===correct?'Correct (+20 marks)':'Expected answer'} — {explanation}</div>}</fieldset>)}
 {error&&<p className="alert error">{error}</p>}
 {result?<div className="lesson-score"><small>Your score</small><strong>{Math.round(100*result.score/result.total)}/100</strong><p>{result.score>=4?'Well done. Apply the concept in the practical assignment.':'Review the missed answers, then retry.'}</p><button className="button secondary" onClick={()=>{setAnswers({});setResult(undefined);setError('')}}>Retry assessment</button></div>:<button className="button primary" disabled={!approved||busy||Object.keys(answers).length!==questions.length} onClick={async()=>{setBusy(true);setError('');try{setResult(await onGrade(questions.map((_,i)=>answers[i])))}catch(e){setError((e as Error).message)}finally{setBusy(false)}}}>Submit assessment</button>}
 {!approved&&<p className="muted">Approve today's availability to submit and save your score.</p>}{attempts.length>0&&<p className="muted">Saved attempts: {attempts.map(a=>Math.round(100*a.score/a.total)+'/100 ('+a.date+')').join(' · ')}</p>}</section>;
}
export default function LessonReader({section,moduleTitle,unitSections,onChoose,completed,approved,attempts,initialWork,onSaveWork,onGrade,openPlayground,multiLesson=false}:{multiLesson?:boolean;section:Section;moduleTitle:string;unitSections:Section[];onChoose:(s:Section)=>void;completed:Record<string,string>;approved:boolean;attempts:Attempt[];initialWork:string;onSaveWork:(text:string)=>Promise<void>;onGrade:(answers:number[])=>Promise<{score:number;total:number}>;openPlayground:(day:number,code?:string)=>void}){
 const [content,setContent]=useState<Teaching>(),[error,setError]=useState(''),[work,setWork]=useState(initialWork),[saving,setSaving]=useState(false),[saved,setSaved]=useState(false);
 const load=()=>{setError('');fetch('/api/section-lesson/'+section.id).then(async r=>{if(!r.ok)throw Error('Lesson unavailable');return r.json()}).then(setContent).catch(e=>setError(e.message))};
 useEffect(()=>{let cancelled=false;fetch('/api/section-lesson/'+section.id).then(async r=>{if(!r.ok)throw Error('Lesson unavailable');return r.json()}).then(c=>{if(!cancelled)setContent(c)}).catch(e=>{if(!cancelled)setError(e.message)});return()=>{cancelled=true}},[section.id]);
 const day=Number(section.id.split('/')[0]),intro=content?.intro||section.concepts;
 return <>
 <header className="lesson-hero"><div className="eyebrow">Day {day} · Section {section.number}</div><h2>{section.title}</h2><p>{section.unit||moduleTitle}</p><div className="lesson-badges"><span><BookOpen size={14}/> Concept & practice</span><span>{completed[section.id]?'Completed':'Not marked complete'}</span></div></header>
 <details className="lesson-roadmap"><summary><BookOpen size={17}/> Learning roadmap <small>{unitSections.length} sections</small></summary><div>{unitSections.map(s=><button className={'roadmap-lesson '+(s.id===section.id?'current-roadmap':'')} key={s.id} onClick={()=>onChoose(s)}><span>{completed[s.id]?'✓':s.id===section.id?'▶':'○'}</span>{s.number} — {s.title}</button>)}</div></details>
 <section className="lesson-block"><h3>What is it?</h3>{intro.map((c,i)=><p key={i}>{c}</p>)}</section>
 {content&&<section className="lesson-block"><h3>Why do FDEs need this?</h3>{content.why?<p>{content.why}</p>:<><p><strong>Module customer example:</strong> {content.module_context.example}</p><details className="module-context"><summary>Understand the wider module: {moduleTitle}</summary><p>{content.module_context.concept}</p><p><strong>Module application:</strong> {content.module_context.task}</p></details></>}</section>}
 {content?.comparison&&<section className="lesson-block"><h3>{content.comparison.title}</h3><div className="lesson-table-wrap"><table className="lesson-table"><thead><tr>{content.comparison.headers.map((h,i)=><th key={i}>{h}</th>)}</tr></thead><tbody>{content.comparison.rows.map((row,i)=><tr key={i}>{row.map((c,j)=><td key={j}>{c}</td>)}</tr>)}</tbody></table></div></section>}
 {content?.architecture&&<section className="lesson-block"><h3>{content.architecture.title}</h3><div className="arch-tree"><div className="arch-root"><Code2 size={22}/><strong>{content.architecture.root}</strong></div><ArrowDown size={20}/><div className="arch-children">{content.architecture.nodes.map(([name,desc])=><div key={name}><FileCode2 size={19}/><strong>{name}</strong><small>{desc}</small></div>)}</div></div></section>}
 <Flow nodes={content?.diagram||section.detail.diagram} title={section.title}/>
 <section className="lesson-block"><h3>Step-by-step explanation</h3><ol className="lesson-walkthrough">{section.detail.walkthrough.map((step,i)=><li key={i}><span>{i+1}</span><p>{step}</p></li>)}</ol>{section.bridge&&<p className="section-accent">{section.bridge}</p>}</section>
 <section className="worked-example lesson-block"><h3><Lightbulb size={19}/> Worked example</h3><p>{section.example}</p></section>
 {content?.blocks?.map((b,i)=><section className="lesson-block" key={i}><h3>{b.title}</h3><p>{b.text}</p>{b.files?.map((f,j)=><SourceFile key={j} {...f}/>)}{b.output&&<div className="lesson-output"><small>Expected output</small><pre>{b.output}</pre></div>}</section>)}
 {section.flow&&<div className="section-flow">{section.flow.split('→').map((s,i)=><span key={i}>{s.trim()}</span>)}</div>}
 {section.code&&<section className="lesson-block"><h3><Code2 size={18}/> Runnable example</h3><SourceFile name="example.py" code={section.code}/>{content?.expected_code_output&&<div className="lesson-output"><small>Expected output</small><pre>{content.expected_code_output}</pre></div>}<button className="button secondary" onClick={()=>openPlayground(day,section.code)}><Play size={15}/> Open code in playground</button></section>}
 {(section.lab||content?.lab)&&<section className="lesson-block"><h3>Interactive playground</h3>{content?.lab==='ticket-pricing'?<PricingLab/>:content?.lab?.startsWith('file-')?<FileHandlingLab kind={content.lab}/>:content?.lab?.startsWith('type-')?<TypeValidationLab kind={content.lab}/>:content?.lab?.startsWith('async-')?<AsyncProgrammingLab kind={content.lab}/>:content?.lab?.startsWith('dg-')?<DecoratorsStreamingLab kind={content.lab}/>:content?.lab?.startsWith('api-')?<ApiIntegrationLab kind={content.lab}/>:content?.lab?.startsWith('pt-')?<PytestLab kind={content.lab}/>:content?.lab?.startsWith('fp-')?<FinalPythonLab kind={content.lab}/>:content?.lab?.startsWith('fc-')?<FunctionContractsLab kind={content.lab}/>:content?.lab?.startsWith('oc-')?<OopClassesLab kind={content.lab}/>:content?.lab?.startsWith('op-')?<OopPillarsLab kind={content.lab}/>:content?.lab?.startsWith('dc-')?<DataContractsLab kind={content.lab}/>:content?.lab?.startsWith('cp-')?<CleanPipelineLab kind={content.lab}/>:content?.lab?.startsWith('ef-')?<ExceptionFlowLab kind={content.lab}/>:content?.lab?.startsWith('vl-')?<ValidationLoggingLab kind={content.lab}/>:content?.lab?.startsWith('cw-')?<ConcurrentWorkflowsLab kind={content.lab}/>:content?.lab?.startsWith('ro-')?<ReliableOperationsLab kind={content.lab}/>:content?.lab?.startsWith('tr-')?<TestingReliabilityLab kind={content.lab}/>:content?.lab?.startsWith('hc-')?<HttpContractsLab kind={content.lab}/>:<Lab kind={section.lab||content!.lab!}/>}</section>}
 <section className="mistake-callout lesson-block"><h3>Common mistake</h3><p>{section.detail.mistake}</p></section>
 <section className="lesson-block"><h3>Practice and teach-back</h3><ul>{section.tasks.map((t,i)=><li key={i}>{t}</li>)}</ul><details className="practice-answer"><summary>Check your understanding — expected result</summary><p>{section.detail.practice_check}</p>{section.solution&&<p>{section.solution}</p>}</details>{!section.tasks.includes(section.check[0])&&<><p>{section.check[0]}</p><details><summary>Reveal answer</summary><p>{section.check[1]}</p></details></>}</section>
 {error&&<div className="alert error">{error} <button className="button secondary" onClick={load}>Retry lesson</button></div>}
 {!content&&!error&&<p>Loading lesson assessment…</p>}
 {content&&<>
 <section className="lesson-block"><h3>FDE interview and recall questions</h3>{content.interviews.map(([q,a],i)=><details className="interview-card" key={i}><summary>{i+1}. {q}</summary><p>{a}</p></details>)}</section>
 <KnowledgeCheck namePrefix={multiLesson?"lessonq-"+section.id.replace("/","-")+"-":"lessonq"} content={content} attempts={attempts} approved={approved} onGrade={onGrade}/>
 <section className="lesson-block assignment-block"><div className="lesson-block-heading"><Target size={21}/><h3>Your practical assignment</h3></div><ol>{content.assignment.map((task,i)=><li key={i}>{task}</li>)}</ol><label className="field">Your code, explanation or evidence<textarea rows={7} value={work} onChange={e=>{setWork(e.target.value);setSaved(false)}} placeholder="Write your solution here…"/></label><button className="button primary" disabled={!approved||saving} onClick={async()=>{setSaving(true);setError('');try{await onSaveWork(work);setSaved(true)}catch(e){setError((e as Error).message)}finally{setSaving(false)}}}>Save assignment</button>{saved&&<small role="status">Assignment saved locally.</small>}<details className="practice-answer"><summary>Compare with expected results</summary><p>{content.assignment_answer}</p></details><small>Self-assess against the expected result. Saving does not automatically grade open-ended work.</small></section>
 </>}
 </>;
}
