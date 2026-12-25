import {useState} from 'react';

function Choice({label,value,onChange,options}:{label:string;value:string;onChange:(v:string)=>void;options:string[]}){
 return <label className="field">{label}<select value={value} onChange={e=>onChange(e.target.value)}>{options.map(o=><option key={o}>{o}</option>)}</select></label>;
}
function Result({children}:{children:React.ReactNode}){
 return <div className="lesson-output" aria-live="polite"><small>Concept simulation — run the Python example for actual execution</small><pre>{children}</pre></div>;
}
function Exchange(){
 const [scenario,set]=useState('Invoice 42');
 const cases:Record<string,string>={'Invoice 42':'GET /v1/invoices/42?include=summary\nAccept: application/json\nRequest body bytes: 0\nHTTP 200\nContent-Type: application/json\nX-Request-ID: req-101\n{"id":42,"amount_cents":5000,"status":"review"}','Missing query':'GET /v1/invoices/42\nHTTP 400\nerror.code: invalid_query','Missing invoice':'GET /v1/invoices/999\nHTTP 404\nerror.code: not_found','Transport timeout':'ReadTimeout\nNo HTTP response; remote outcome may be unknown'};
 return <div className="lab file-lab"><h4>Inspect request and response parts</h4><Choice label="HTTP exchange" value={scenario} onChange={set} options={Object.keys(cases)}/><Result>{cases[scenario]}</Result><small>Fake offline ERP in the Python example; not a real network or TLS test.</small></div>;
}
function Methods(){
 const [operation,set]=useState('POST create');
 const cases:Record<string,string>={'POST create':'HTTP 201\nLocation: /invoices/1\n{"id":1,"amount_cents":5000,"memo":"Initial"}','GET read':'HTTP 200\n{"id":1,"amount_cents":5000,"memo":"Initial"}','PUT replace':'HTTP 200\n{"id":1,"amount_cents":7000,"memo":"Corrected"}','PATCH memo':'HTTP 200\n{"id":1,"amount_cents":5000,"memo":"Reviewed"}','Invalid PUT':'HTTP 422\nMissing amount_cents; unchanged','DELETE':'HTTP 204\nBody bytes: 0\nRows: 0','Repeated DELETE':'HTTP 404\nRows: 0\nSame intended final state'};
 return <div className="lab file-lab"><h4>Choose a resource operation</h4><Choice label="HTTP method scenario" value={operation} onChange={set} options={Object.keys(cases)}/><Result>{cases[operation]}</Result><small>Each scenario starts with a suitable baseline, not sequential shared state. For full CRUD execution, use the Python example.</small></div>;
}
function Contracts(){
 const [version,setVersion]=useState('v1');
 const [offset,setOffset]=useState('0');
 const [limit,setLimit]=useState('2');
 const [scenario,setScenario]=useState('List page');
 const o=Number(offset), l=Number(limit), ids=[1,2,3].slice(o,o+l), end=o+ids.length, next=end<3?end:null;
 const page=version==='v1'?{items:ids.map(id=>({id,amount_cents:id*1000,memo:'Invoice '+id})),total:3,next_offset:next}:{data:ids.map(id=>({id,amount:{value_minor:id*1000,currency:'USD'},memo:'Invoice '+id})),page:{total:3,next_offset:next}};
 const errors:Record<string,[number,string]>={'Wrong media type':[415,'unsupported_media_type'],'Malformed JSON':[400,'invalid_json'],'Numeric string':[422,'invalid_request']};
 const error=errors[scenario];
 return <div className="lab file-lab"><h4>Explore versions, pagination and errors</h4><Choice label="Contract scenario" value={scenario} onChange={setScenario} options={['List page',...Object.keys(errors)]}/><Choice label="API version" value={version} onChange={setVersion} options={['v1','v2']}/><Choice label="Offset" value={offset} onChange={setOffset} options={['0','1','2','3']}/><Choice label="Limit" value={limit} onChange={setLimit} options={['1','2','3','0']}/><Result>{error?'POST /v1/invoices\nHTTP '+error[0]+'\nerror.code: '+error[1]+'\nrequest_id: req-123\nNo new row':l===0?'HTTP 422\nerror.code: invalid_request':'GET /'+version+'/invoices?offset='+o+'&limit='+l+'\nHTTP 200\nX-Request-ID: req-123\n'+JSON.stringify(page,null,2)}</Result><small>Errors are for the v1 create contract. Version and pagination affect list pages only; these controls show a fixed three-row dataset.</small></div>;
}
function Conditional(){
 const [action,setAction]=useState('A updates with v1');
 const cases:Record<string,string>={'A updates with v1':'GET both: ETag "v1"\nA PUT If-Match: "v1" -> HTTP 200\nGET ETag: "v2" | memo: A','B stale write':'A has updated to "v2"\nB PUT If-Match: "v1" -> HTTP 412\nFinal memo: A | version: 2','Cache match':'GET If-None-Match: W/"v1" -> HTTP 304\nBody bytes: 0','Missing condition':'PUT without If-Match -> HTTP 428\nState unchanged','Weak If-Match':'PUT If-Match: W/"v1" -> HTTP 412\nState unchanged','Wildcard':'PUT If-Match: * -> HTTP 200 (resource exists)\nNot exact-version protection','Repeat same memo':'Current "v2"; PUT If-Match: "v2" with memo A\nHTTP 200 | version: 2'};
 return <div className="lab file-lab"><h4>Prevent stale writes with ETags</h4><Choice label="Conditional request" value={action} onChange={setAction} options={Object.keys(cases)}/><Result>{cases[action]}</Result><small>Simulated scenarios. Strong If-Match, weak If-None-Match; real Python ASGI requests exercise the same behavior.</small></div>;
}
export default function HttpContractsLab({kind}:{kind:string}){
 switch(kind){case 'hc-1':return <Exchange/>;case 'hc-2':return <Methods/>;case 'hc-3':return <Contracts/>;case 'hc-4':return <Conditional/>;default:return <p>Unknown HTTP contracts simulation.</p>;}
}
