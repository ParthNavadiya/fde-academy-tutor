const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.join(__dirname,'..');
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
const ctx=vm.createContext({});
for(const f of ['daily','foundations','chat-additions','deep-dives','tutor-details','model','assessments'])vm.runInContext(read('scripts/'+f+'.js'),ctx);
const data=vm.runInContext('({days:buildCourse(courseSource,foundationSource,deepDiveSource,chatAdditions,tutorDetails),quizzes:quizSource,practicals})',ctx);
const titles=read('backend/curriculum.txt').split('\n').filter(l=>l.startsWith('# ')).map(l=>l.split('|'));
let day=0,index=0;
for(const line of read('backend/modules.txt').trim().split('\n')){
 if(line.startsWith('# ')){day=Number(line.slice(2));index=0;if(day>1){data.days[day-1].title=titles[day-1][1];data.days[day-1].topic=titles[day-1][2];data.days[day-1].modules=[];}continue;}
 if(day===1)continue;
 const [title,concept,example,task,q,a]=line.split('|');if(!a)throw Error(line);
 index++; const id=day+'/'+index+'.1';
 data.days[day-1].modules.push({number:String(index),title,sections:[{number:index+'.1',id,title,concepts:[concept],example,tasks:[task],check:[q,a],interview:[q,a],status:'upcoming'}]});
}
for(const d of data.days.slice(1)){d.deliverable='See the daily lesson for the runnable example and daily deliverable.';d.verification='Complete the module exercises, daily quiz and coding task.';}
fs.writeFileSync(path.join(root,'backend/sections.json'),JSON.stringify(data,null,2)+'\n');
console.log(data.days.length+' days, '+data.days.flatMap(d=>d.modules.flatMap(m=>m.sections)).length+' sections');
