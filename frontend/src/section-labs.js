function make(tag, text, parent, className) {
 const el=document.createElement(tag); if(text)el.textContent=text;if(className)el.className=className;if(parent)parent.append(el);return el;
}
function button(label,parent,handler,className){const b=make("button",label,parent,"button secondary "+(className||""));b.type="button";b.addEventListener("click",handler);return b;}
"use strict";
// Offline educational simulations. No network and no execution of arbitrary code.
export function renderLab(kind,parent) {
  const box=make("div","",parent,"lab");
  const controls=make("div","",box,"lab-controls");
  const output=make("div","",box,"lab-output");
  output.setAttribute("aria-live","polite");
  const inputs={};
  const range=(id,label,min,max,value,step=1)=>{
    const row=make("label","",controls,"range-row");
    const text=make("span",label,row);
    const amount=make("strong",String(value),text);
    const input=make("input","",row);input.type="range";
    Object.assign(input,{min,max,value,step});input.setAttribute("aria-label",label);
    inputs[id]=input;
    input.addEventListener("input",()=>{amount.textContent=input.value;refresh();});
    return input;
  };
  const number=(id,label,min,max,value)=>{
    const row=make("label",label,controls);
    const input=make("input","",row);input.type="number";
    Object.assign(input,{min,max,value,step:1});inputs[id]=input;input.addEventListener("input",refresh);
  };
  const v=id=>Number(inputs[id].value);
  const metrics=(pairs)=>{
    output.replaceChildren();
    const container=make("div","",output,"metric-grid");
    for(const [label,value] of pairs){const card=make("div","",container,"metric");make("small",label,card);make("strong",String(value),card);}
  };
  const fmt=n=>Number.isFinite(n)?n.toLocaleString("en-IN",{maximumFractionDigits:2}):"Undefined";
  let custom=()=>{};
  let epochs=0, tickets=[];
  function refresh(){
    if(kind==="kpi"){
      if(Object.values(inputs).some(i=>i.value===""||!i.validity.valid)||v("old")===0){
        output.textContent="Enter a nonnegative volume, valid percentages and positive baseline time.";return;
      }
      const volume=v("volume"), diff=v("old")-v("new");
      metrics([["Time reduction",fmt(100*diff/v("old"))+"%"],["Gross hours saved",fmt(volume*diff/60)],["Before errors",fmt(volume*v("oldErrors")/100)],["After errors",fmt(volume*v("newErrors")/100)],["Expected errors avoided",fmt(volume*(v("oldErrors")-v("newErrors"))/100)],["Percentage-point error change",fmt(v("oldErrors")-v("newErrors"))+" pp"]]);
      make("p","Formula: volume × (old min − new min) ÷ 60. Fractional counts are expected values, and gross savings exclude review and operating costs.",output);
    }else if(kind==="confusion"){
      if(Object.values(inputs).some(i=>i.value===""||!i.validity.valid)){output.textContent="Use valid nonnegative counts.";return;}
      const tp=v("tp"),fp=v("fp"),fn=v("fn"),tn=v("tn");
      const pct=(a,b)=>b?fmt(a/b*100)+"%":"Undefined (denominator 0)";
      metrics([["Accuracy",pct(tp+tn,tp+fp+fn+tn)],["Precision",pct(tp,tp+fp)],["Recall",pct(tp,tp+fn)],["F1",pct(2*tp,2*tp+fp+fn)]]);
    }else if(kind==="regression"){
      const w=v("weight"),b=v("bias"),x=v("distance"),pred=w*x+b,actual=10*x+20;
      metrics([["Prediction","₹"+fmt(pred)],["Actual","₹"+actual],["Absolute error",fmt(Math.abs(pred-actual))],["Squared loss",fmt((pred-actual)**2)]]);
      const canvas=make("canvas","",output);canvas.width=520;canvas.height=220;canvas.style.width="100%";canvas.setAttribute("aria-label","Chart of delivery prediction and actual values");
      const ctx=canvas.getContext("2d");if(ctx){
        const sx=n=>38+n*72, sy=n=>190-n*.95;
        ctx.font="12px system-ui";ctx.fillStyle=getComputedStyle(document.documentElement).getPropertyValue("--ink");
        ctx.strokeStyle="#849790";ctx.beginPath();ctx.moveTo(38,12);ctx.lineTo(38,190);ctx.lineTo(482,190);ctx.stroke();
        for(let t=0;t<=6;t++){ctx.fillText(String(t),sx(t)-3,205);}
        for(const [val,color] of [[(n)=>10*n+20,"#23a27b"],[(n)=>w*n+b,"#497be8"]]){
          ctx.strokeStyle=color;ctx.lineWidth=2.5;ctx.beginPath();ctx.moveTo(sx(0),sy(val(0)));ctx.lineTo(sx(6),sy(val(6)));ctx.stroke();
          ctx.fillStyle=color;ctx.beginPath();ctx.arc(sx(x),sy(val(x)),5,0,Math.PI*2);ctx.fill();
        }
        ctx.fillStyle="#23a27b";ctx.fillText("Actual pricing",70,15);ctx.fillStyle="#497be8";ctx.fillText("Model prediction",215,15);
      }
      make("p",w+" × "+x+" + "+b+" = "+pred+". Adjust weight and bias to reduce loss.",output);
    }else if(kind==="training"){
      let w=0,b=0,lr=v("lr");const xs=[1,2,3,4,5],ys=[30,40,50,60,70];
      for(let i=0;i<epochs;i++){
        const es=xs.map((x,j)=>w*x+b-ys[j]);
        w-=lr*es.reduce((sum,e,j)=>sum+2*e*xs[j],0)/5;
        b-=lr*es.reduce((sum,e)=>sum+2*e,0)/5;
      }
      const loss=xs.reduce((sum,x,j)=>sum+(w*x+b-ys[j])**2,0)/5;
      metrics([["Epochs",epochs],["Weight",w.toFixed(4)],["Bias",b.toFixed(4)],["MSE",loss.toFixed(4)],["6 km prediction","₹"+(w*6+b).toFixed(2)]]);
      make("p","The sliders control real batch-gradient calculations on five fixed training examples.",output);
    }else if(kind==="chunk"){
      const size=v("size"),overlap=v("overlap");
      if(size<=overlap){output.textContent="Overlap must be smaller than chunk size.";return;}
      metrics([["Chunk size",size],["Overlap",overlap],["Stride",size-overlap]]);
      const tokens="Each employee receives twelve paid leave days according to the active company policy today".split(" ");
      for(let start=0;start<tokens.length;start+=size-overlap){
        const row=make("div","","", "token-row");output.append(row);
        make("small","Start "+start,row);
        tokens.slice(start,start+size).forEach((word,i)=>make("span",word,row,start>0&&i<overlap?"token repeated":"token"));
        if(start+size>=tokens.length)break;
      }
      make("p","Colored tokens repeat boundary context. These are whitespace words used as a token proxy for the simulation.",output);
    }else if(kind==="vector"){
      const a=v("a")/10,b=v("b")/10,norm=Math.hypot(a,b);
      metrics([["Query","(1, 0)"],["Candidate","("+a+", "+b+")"],["Cosine",norm?(a/norm).toFixed(3):"Zero vector: undefined"]]);
      make("p","Cosine is dot product divided by vector norms. Toy coordinates illustrate math, not an actual trained embedding.",output);
    }else if(kind==="exceptions"){
      const input=inputs.divisor.value.trim();
      const valid=/^[+-]?\d+$/.test(input) && Number.isSafeInteger(Number(input));
      const zero=valid&&Number(input)===0;
      const branch=valid?(zero?"except ZeroDivisionError":"else"):"except ValueError";
      metrics([["Active branch",branch],["Cleanup","finally"]]);
      make("pre",(valid?(zero?"Cannot divide by zero":"Result: "+100/Number(input)):"Invalid number")+"\nOperation finished",output);
      make("p","Simulation supports typical safe-range decimal integer inputs.",output);
    }else if(kind==="retry"){
      const failure=v("fail"),limit=v("limit"),fallback=inputs.fallback.checked;
      output.replaceChildren();
      const list=make("ol","",output);
      for(let n=1;n<=Math.min(failure+1,limit);n++)make("li","Attempt "+n+": "+(n>failure?"SUCCESS":"Temporary failure")+(n>1?" (simulated backoff "+2**(n-2)+"s)":""),list);
      if(failure>=limit)make("p",fallback?"Retry budget exhausted → labeled local fallback":"Retry budget exhausted → both providers unavailable → safe failure",output,"flow");
      else make("p","Primary succeeded; return answer without fallback.",output,"flow");
      make("small","Mock result only; no network calls, real waits or real model.",output);
    }else if(kind==="oop"){
      output.replaceChildren();
      if(!tickets.length)make("p","Create a ticket to instantiate its independent state.",output);
      for(const t of tickets){
        const card=make("div","",output,"box");
        make("strong","#"+t.id+" · "+t.title,card);make("p",t.status+" · Technician: "+(t.tech??"none"),card);
        const actions=make("div","",card,"actions");
        const assign=button("Assign Tech A",actions,()=>{t.tech="Tech A";refresh();});
        const close=button("Close ticket",actions,()=>{t.status="CLOSED";refresh();});
        assign.disabled=close.disabled=t.status==="CLOSED";
      }
      make("p","JavaScript simulates Python instance data. Run labs/ticket_oop.py for actual Python.",output);
    }
    custom();
  }
  if(kind==="kpi"){number("volume","Daily invoices",0,1000000,1200);number("old","Old minutes per invoice",1,10000,12);number("new","New minutes per invoice",0,10000,3);number("oldErrors","Old error rate (%)",0,100,10);number("newErrors","New error rate (%)",0,100,2);}
  else if(kind==="confusion"){number("tp","True positives",0,1000000,3);number("fp","False positives",0,1000000,2);number("fn","False negatives",0,1000000,7);number("tn","True negatives",0,1000000,988);}
  else if(kind==="regression"){range("weight","Weight (₹/km) ",0,20,8);range("bias","Bias (₹) ",0,40,15,5);range("distance","Distance (km) ",0,6,4);}
  else if(kind==="training"){range("lr","Learning rate ",0.001,.05,.01,.001);const action=make("div","",controls,"actions");for(const n of [1,10,100,1000])button("Train +"+n,action,()=>{epochs=Math.min(5000,epochs+n);refresh();});button("Reset",action,()=>{epochs=0;refresh();});}
  else if(kind==="chunk"){range("size","Chunk size ",2,12,6);range("overlap","Overlap ",0,8,2);}
  else if(kind==="vector"){range("a","Vector x × 10 ",-10,10,8);range("b","Vector y × 10 ",-10,10,2);}
  else if(kind==="exceptions"){const label=make("label","Enter divisor (try 5, 0, hello)",controls);inputs.divisor=make("input","",label);inputs.divisor.value="5";inputs.divisor.addEventListener("input",refresh);}
  else if(kind==="retry"){range("fail","Mock primary failures ",0,6,2);range("limit","Max attempts ",1,6,3);const l=make("label","",controls);inputs.fallback=make("input","",l);inputs.fallback.type="checkbox";inputs.fallback.checked=true;inputs.fallback.addEventListener("change",refresh);l.append(document.createTextNode(" Local fallback available"));}
  else if(kind==="oop"){const l=make("label","Ticket title",controls),title=make("input","",l);title.value="AC repair";button("Create ticket",controls,()=>{if(title.value.trim()&&tickets.length<10){tickets.push({id:101+tickets.length,title:title.value.trim(),status:"OPEN",tech:null});title.value="Water leak";refresh();}},"primary");button("Reset objects",controls,()=>{tickets=[];refresh();});}
  refresh();
}
