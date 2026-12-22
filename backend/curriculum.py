"""Parse explicitly authored, offline curriculum. No model or external service required."""
from pathlib import Path
import re

def load():
    days=[]
    for line in Path(__file__).with_name("curriculum.txt").read_text().splitlines():
        if not line.strip(): continue
        prefix, value=line[0],line[2:]
        if prefix=="#":
            number,title,phase,language=value.split("|")
            d={"id":int(number),"title":title,"phase":phase,"language":language,"concepts":[],"quiz":[],"code":"","interview":[]}
            days.append(d)
        elif prefix==">": d["goal"]=value
        elif prefix=="@":
            d["concepts"].append(value)
        elif prefix=="~": d["analogy"]=value
        elif prefix=="!": d["exercise"]=value
        elif prefix=="=": d["deliverable"]=value
        elif prefix=="?":
            prompt,correct,b,c,e,why=value.split("|")
            # Rotate correct option position across questions/days deterministically.
            choices=[correct,b,c,e]; shift=(d["id"]+len(d["quiz"]))%4
            choices=choices[shift:]+choices[:shift]
            d["quiz"].append({"question":prompt,"choices":choices,"answer":choices.index(correct),"explanation":why})
        elif prefix=="$": d["code"]+=value+"\n"
    for d in days:
        d["code"]=d["code"].rstrip()
        d["flashcards"]=[{"id":f'{d["id"]}-{i}',"front":q["question"],"back":q["choices"][q["answer"]]+". "+q["explanation"]} for i,q in enumerate(d["quiz"])]
        d["interview"]=[{"question":q["question"],"answer":q["choices"][q["answer"]]+". "+q["explanation"]} for q in d["quiz"]]
        d["interview"] += [
            {"question":f"Explain this principle in your own words and give a customer example: {c.split('.')[0]}.","answer":c+" Include a practical example, a downside and how you would verify it."}
            for c in d["concepts"]]
        d["interview"] += [
            {"question":f'How would you implement and validate the following task? {d["exercise"]}',"answer":d["deliverable"]+" Explain inputs, outputs, edge cases, permissions and a regression test."},
            {"question":f'Explain the trade-off behind {d["title"]} to a nontechnical stakeholder.',"answer":d["analogy"]+" State the intended benefit, limitation, measurable evidence and next step."}]
        d["tasks"]=[{"id":"recall","title":"Active recall & revision","minutes":30,"body":"Recall earlier material without notes, then review due flashcards and correct mistakes."},{"id":"theory","title":"Deep concept study","minutes":90,"body":"Read the five concepts, explain each aloud, and sketch how the parts relate."},{"id":"code","title":"Guided coding","minutes":75,"body":"Run the example, trace the output, modify it and test edge cases."},{"id":"lab","title":"Project implementation","minutes":120,"body":d["exercise"]},{"id":"advanced","title":"Advanced customer case","minutes":60,"body":"Write down the assumptions, failure modes, constraints and trade-offs. Apply the lesson to a fictional customer problem."},{"id":"interview","title":"Interview & coding practice","minutes":60,"body":"Answer today's interview prompts without notes; compare with the expected points and repeat weak answers."},{"id":"assessment","title":"Assessment & learning log","minutes":45,"body":"Complete today's quiz, save notes and prepare a brief summary of what you built."}]
    return days

DAYS=load()
for d,line in zip(DAYS,Path(__file__).with_name("drills.txt").read_text().splitlines(),strict=True):
    q1,a1,q2,a2,sql,solution=line.split("|")
    d["drills"]=[{"kind":"DSA","question":q1,"hint":a1},{"kind":"DSA","question":q2,"hint":a2},{"kind":"SQL","question":sql,"hint":solution}]
PROJECTS=[
{"id":1,"name":"KnowledgeMind","subtitle":"Enterprise knowledge assistant","window":"Days 8–14","tech":"React · FastAPI · pgvector · local LLM","description":"Build a cited, access-controlled document Q&A assistant from sample company policies.","milestones":[["Discovery & baseline","Identify two user personas, permission rules and a five-query gold set."],["Ingestion","Parse local sample text/PDF, chunk and retain version/page metadata."],["Retrieval","Implement lexical/dense search with tenant filtering and compare recall."],["Answer generation","Assemble evidence, request citations and abstain when no result."],["Evaluation & demo","Test 10 cases including injection, cross-tenant and missing information; document measured metrics."]]},
{"id":2,"name":"ServicePilot","subtitle":"Service ticket AI workflow","window":"Days 15–21","tech":"React · FastAPI · LangGraph · MCP","description":"Create an approval-first support workflow using fictional field service records.","milestones":[["Ticket schema","Create 10 tickets and technician availability fixtures."],["Agent logic","Classify priority, retrieve policy, recommend technicians."],["Orchestration","Persist run state and add conditional branches and retries."],["MCP & approval","Expose read-only lookup and bind approvals to exact proposals."],["Evaluation & demo","Verify failed/duplicate actions, test access, explain single vs multi-agent."]]},
{"id":3,"name":"InsightFlow","subtitle":"Secure AI analytics","window":"Days 22–23","tech":"React · TypeScript · SQL · Highcharts","description":"Turn constrained natural-language requests into verified business metrics.","milestones":[["Metric dictionary","Define revenue, open tickets, date grain and tenant."],["Read-only query layer","Create fixtures, allowlisted queries and limits."],["Chart contract","Validate data and choose charts with units and ordering."],["Reporting","Show source query, assumptions and empty states."],["Evaluation","Compare expected data, test unauthorized access and record findings."]]},
{"id":4,"name":"DeployBridge","subtitle":"Customer integration pilot","window":"Days 24–28","tech":"FastAPI · Docker · CI/CD · cloud design","description":"Unify two mock customer APIs and provide a reliable, approved integration workflow.","milestones":[["Discovery","Interview fictional stakeholder; capture baseline and acceptance criteria."],["Adapter","Map external identifiers, normalize schema, manage retry and reconciliation."],["Container & CI","Build repeatable deployment and test persistence."],["Reliability","Add logs, metrics, audit and failure/rollback checklist."],["Customer demonstration","Present pilot, measured evidence, limitations, security and next steps."]]}
]
SCHEDULE=[["08:45","Availability check",""],["09:00","Active recall","30 min"],["09:30","Concept study","90 min"],["11:00","Break","15 min"],["11:15","Guided coding","75 min"],["12:30","Lunch break","60 min"],["13:30","Project lab","120 min"],["15:30","Break","15 min"],["15:45","Advanced cases","60 min"],["16:45","Interview practice","60 min"],["17:45","Assessment","45 min"]]
