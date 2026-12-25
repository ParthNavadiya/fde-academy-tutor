import {useState} from 'react';

function Result({children}:{children:React.ReactNode}){
 return <div className="lesson-output" aria-live="polite"><small>Simulated result — run the Python example for actual pytest</small><pre>{children}</pre></div>;
}
function Choice({label,value,onChange,options}:{label:string;value:string;onChange:(s:string)=>void;options:string[]}){
 return <label className="field">{label}<select value={value} onChange={e=>onChange(e.target.value)}>{options.map(v=><option key={v}>{v}</option>)}</select></label>;
}
function Basics(){
 const [expected,setExpected]=useState('7500');
 const pass=expected==='7500';
 return <div className="lab file-lab"><h4>Arrange · Act · Assert</h4><ol className="lab-step-list"><li>Arrange: quantity 3, price 2500 cents.</li><li>Act: invoice_total(3, 2500) returns 7500.</li><li>Assert the result equals the contract.</li></ol><Choice label="Expected invoice cents" value={expected} onChange={setExpected} options={['7500','7400','2500']}/><Result>{pass?'PASS: 7500 == 7500':'FAIL: assert 7500 == '+expected}</Result></div>;
}
function Boundaries(){
 const [rule,setRule]=useState('>= 5000');
 const cases=[[0,400],[4999,400],[5000,0],[5001,0]];
 const outcomes=cases.map(([input,expected])=>({input,expected,actual:(rule==='>= 5000'?input>=5000:input>5000)?0:400}));
 const passed=outcomes.filter(x=>x.actual===x.expected).length;
 return <div className="lab file-lab"><h4>Boundary test matrix</h4><Choice label="Free shipping rule" value={rule} onChange={setRule} options={['>= 5000','> 5000']}/><div className="lesson-table-wrap"><table className="lesson-table"><thead><tr><th>Cents</th><th>Expected fee</th><th>Actual fee</th><th>Outcome</th></tr></thead><tbody>{outcomes.map(x=><tr key={x.input}><td>{x.input}</td><td>{x.expected}</td><td>{x.actual}</td><td>{x.actual===x.expected?'PASS':'FAIL'}</td></tr>)}</tbody></table></div><Result>{passed+'/4 boundary cases passed'+(passed!==4?' — exact boundary 5000 failed':'')}</Result></div>;
}
function Fixtures(){
 const [scope,setScope]=useState('Fresh per test'),[rows,setRows]=useState(0),[result,setResult]=useState('Run first test, then second.');
 function runFirst(){setRows(1);setResult('Test A: inserted 1 row; PASS')}
 function runSecond(){const seen=scope==='Fresh per test'?0:rows;setResult('Test B: expected 0 rows; saw '+seen+'; '+(seen===0?'PASS':'FAIL'));if(scope==='Fresh per test')setRows(0)}
 return <div className="lab file-lab"><h4>Fixture isolation simulator</h4><Choice label="Database fixture scope" value={scope} onChange={v=>{setScope(v);setRows(0);setResult('Run first test, then second.')}} options={['Fresh per test','Shared mutable state']}/><div className="section-actions"><button className="button primary" onClick={runFirst}>Run test A (insert)</button><button className="button secondary" onClick={runSecond}>Run test B (empty DB)</button></div><Result>{result}</Result><small>Real tmp_path fixture creates a new database path for every test; browser state is only an illustration.</small></div>;
}
function Doubles(){
 const [scenario,setScenario]=useState('Success');
 const out:Record<string,string>={'Success':'status: ok; total: 7500\nfetch(101): called once','Timeout':'status: review_required; total: None\nfetch(101): called once','Wrong ID':'ValueError: order ID mismatch\nfetch(101): called once'};
 return <div className="lab file-lab"><h4>Fake and mock dependency outcomes</h4><Choice label="Provider behavior" value={scenario} onChange={setScenario} options={Object.keys(out)}/><Result>{out[scenario]}</Result><small>The real tests exercise the injected gateway; this simulator does not call a provider.</small></div>;
}
function Endpoint(){
 const [role,setRole]=useState('Viewer'),[request,setRequest]=useState('GET 101');
 const missing=role==='No identity',validRole=role==='Viewer'||role==='Editor',post=request.startsWith('POST');
 const status=missing?401:request==='GET invalid ID'||request==='POST invalid body'?422:!validRole||post&&role!=='Editor'?403:request==='GET 999'?404:post?201:200;
 return <div className="lab file-lab"><h4>Endpoint contract matrix</h4><Choice label="Test identity" value={role} onChange={setRole} options={['Viewer','Editor','No identity','Unknown role']}/><Choice label="Request scenario" value={request} onChange={setRequest} options={['GET 101','GET 999','GET invalid ID','POST valid body','POST invalid body']}/><Result>{'HTTP '+status+' — '+({200:'ticket retrieved',201:'ticket created (fixture only)',401:'authentication required',403:'forbidden',404:'not found',422:'validation error'} as Record<number,string>)[status]}</Result></div>;
}
function Async(){
 const [scenario,setScenario]=useState('Awaited correctly'),[cleanup,setCleanup]=useState('finally executes');
 const out=scenario==='Awaited correctly'?'fetch(101): called 1, awaited 1\nassert_awaited_once_with: PASS':scenario==='Called but not awaited'?'fetch(101): called 1, awaited 0\nassert_awaited_once_with: FAIL':'TimeoutError expected\nCleanup: '+(cleanup==='finally executes'?'observed; PASS':'missing; FAIL');
 return <div className="lab file-lab"><h4>Async interaction and cancellation</h4><Choice label="Coroutine scenario" value={scenario} onChange={setScenario} options={['Awaited correctly','Called but not awaited','Timeout']}/>{scenario==='Timeout'&&<Choice label="Cleanup behavior" value={cleanup} onChange={setCleanup} options={['finally executes','no cleanup']}/>}<Result>{out}</Result></div>;
}
function Evaluation(){
 const labels=['high','high','low','low'];
 const [pred,setPred]=useState(['high','review','high','low']);
 const tp=pred.filter((p,i)=>p==='high'&&labels[i]==='high').length,positive=pred.filter(p=>p==='high').length,correct=pred.filter((p,i)=>p===labels[i]).length,coverage=pred.filter(p=>p!=='review').length;
 const pct=(n:number,d:number)=>d?Math.round(100*n/d)+'%':'undefined';
 return <div className="lab file-lab"><h4>Golden dataset metric calculator</h4><div className="lesson-table-wrap"><table className="lesson-table"><thead><tr><th>Case</th><th>Reference</th><th>Prediction</th></tr></thead><tbody>{labels.map((label,i)=><tr key={i}><td>{i+1}</td><td>{label}</td><td><Choice label={'Prediction '+(i+1)} value={pred[i]} onChange={v=>setPred(a=>a.map((x,j)=>i===j?v:x))} options={['high','low','review']}/></td></tr>)}</tbody></table></div><Result>{'Accuracy: '+pct(correct,4)+'\nHigh precision: '+pct(tp,positive)+'\nHigh recall: '+pct(tp,2)+'\nCoverage: '+pct(coverage,4)}</Result><small>Review means abstain, counted as not correct for whole-set accuracy. Synthetic labels demonstrate metrics, not actual model quality.</small></div>;
}
function Regression(){
 const [rule,setRule]=useState('Fixed rule');
 const failed=rule==='Buggy rule';
 return <div className="lab file-lab"><h4>Red → green → refactor</h4><Choice label="Sensitivity guard" value={rule} onChange={setRule} options={['Fixed rule','Buggy rule']}/><ol className="lab-step-list"><li>Given: low priority, trusted, sensitive.</li><li>Expected: no automatic suggestion.</li><li>Actual: {failed?'suggested (missing sensitivity check)':'not suggested'}</li></ol><Result>{failed?'RED: 4/6 pass; two sensitive-ticket tests fail':'GREEN: 6/6 pass; both sensitive-ticket checks protected'}</Result><small>Executed code coverage is not proof that the behavior is correct.</small></div>;
}
function Capstone(){
 const [scenario,setScenario]=useState('Valid low');
 const cases:Record<string,[number,string,number]>={'Valid low':[200,'suggested / low',1],'High proposal':[200,'review_required / null',1],'Invalid proposal':[200,'review_required / null',1],'Model timeout':[200,'review_required / null',1],'Missing ticket':[404,'not found',0],'Cross-tenant ticket':[404,'not found',0],'CRM unavailable':[502,'CRM unavailable',0],'Mismatched ID':[502,'invalid CRM response',0],'Invalid input':[422,'validation error',0],'Missing identity':[401,'authentication required',0]};
 const [status,decision,calls]=cases[scenario];
 return <div className="lab file-lab"><h4>Integration release-gate matrix</h4><Choice label="Capstone scenario" value={scenario} onChange={setScenario} options={Object.keys(cases)}/><Result>{'HTTP '+status+' — '+decision+'\nAI model calls: '+calls+'\n'+(calls?'Assert proposal call and decision':'Assert model.propose.assert_not_called()')}</Result><small>Synthetic identity/CRM/model, not real authentication or live model quality.</small></div>;
}
export default function PytestLab({kind}:{kind:string}){
 switch(kind){case 'pt-1':return <Basics/>;case 'pt-2':return <Boundaries/>;case 'pt-3':return <Fixtures/>;case 'pt-4':return <Doubles/>;case 'pt-5':return <Endpoint/>;case 'pt-6':return <Async/>;case 'pt-7':return <Evaluation/>;case 'pt-8':return <Regression/>;case 'pt-9':return <Capstone/>;default:return <p>Unknown pytest simulation.</p>}
}
