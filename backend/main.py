from __future__ import annotations
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from pathlib import Path
from contextlib import contextmanager
import json, os, sqlite3, subprocess, sys, tempfile, urllib.request
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from typing import Literal
from .curriculum import DAYS, PROJECTS, SCHEDULE
from .tutor_course import register as register_sections

ROOT=Path(__file__).resolve().parents[1]
TZ=ZoneInfo("Asia/Kolkata")
INTERVALS=[1,3,7,14,30]
def today(): return datetime.now(TZ).date().isoformat()
def stamp(): return datetime.now(TZ).isoformat()
def day_data(day):
    if not 1<=day<=len(DAYS): raise HTTPException(404,"Lesson not found")
    return DAYS[day-1]
def require(condition,message):
    if not condition: raise HTTPException(409,message)
def initial():
    return {"completed":{},"tasks":{},"quizzes":{},"reviews":{},"availability":{},"notes":{},"projects":{},"interviews":{},"settings":{"theme":"dark","notifications":False,"model":"qwen2.5:1.5b"}}
def current(s): return next((d["id"] for d in DAYS if str(d["id"]) not in s["completed"]),31)
def approve_check(s,day):
    require(day==current(s),"Only the current pending lesson can be updated.")
    approval=s["availability"].get(today(),{})
    require(approval.get("hours",0)>0,"Confirm today's availability first.")
    require(approval.get("day")==day,"Approve this lesson for today first.")

class Approval(BaseModel): hours: Literal[0,2,4,8]
class Task(BaseModel): day:int; task:str; checked:bool
class Quiz(BaseModel): day:int; answers:list[int]=Field(max_length=20)
class Review(BaseModel): id:str; remembered:bool
class Note(BaseModel): day:int; text:str=Field(max_length=40000)
class Milestone(BaseModel): project:int; index:int; checked:bool
class Interview(BaseModel): day:int; index:int; answer:str=Field(max_length=10000); score:int=Field(ge=0,le=5)
class Settings(BaseModel): theme:Literal["light","dark"]; notifications:bool; model:str=Field(min_length=1,max_length=100,pattern=r"^[A-Za-z0-9_.:/-]+$")
class Tutor(BaseModel): day:int=Field(ge=1,le=30); question:str=Field(min_length=1,max_length=4000)
class Code(BaseModel): language:Literal["python","sql"]; code:str=Field(min_length=1,max_length=16000); trusted:bool=False

def create_app(db_path=None):
    path=Path(db_path or os.environ.get("FDE_DB",str(ROOT/"data"/"academy.sqlite3")))
    path.parent.mkdir(parents=True,exist_ok=True)
    app=FastAPI(title="FDE Academy",version="1.0")
    with sqlite3.connect(path) as c:
        c.execute("CREATE TABLE IF NOT EXISTS academy (id INTEGER PRIMARY KEY CHECK(id=1), data TEXT NOT NULL)")
        c.execute("INSERT OR IGNORE INTO academy VALUES (1,?)",(json.dumps(initial()),))
    @contextmanager
    def state(write=False):
        c=sqlite3.connect(path,timeout=10)
        try:
            if write: c.execute("BEGIN IMMEDIATE")
            s=json.loads(c.execute("SELECT data FROM academy WHERE id=1").fetchone()[0])
            yield s
            if write:
                c.execute("UPDATE academy SET data=? WHERE id=1",(json.dumps(s),))
                c.commit()
        finally: c.close()

    @app.middleware("http")
    async def local_boundary(req:Request,call_next):
        # Restrict browser-origin mutations. Direct local CLI is trusted by design.
        authority=req.headers.get("host","")
        host=authority.split(":")[0]
        # TestClient uses testserver; allow only in test factory.
        if host not in ({"localhost","127.0.0.1","testserver"} if db_path else {"localhost","127.0.0.1"}):
            from fastapi.responses import JSONResponse
            return JSONResponse({"detail":"Local use only"},status_code=403)
        origin=req.headers.get("origin")
        allowed_origins={f"http://{authority}","http://localhost:5173","http://127.0.0.1:5173"}
        if origin and origin not in allowed_origins:
            from fastapi.responses import JSONResponse
            return JSONResponse({"detail":"Origin not permitted"},status_code=403)
        return await call_next(req)

    @app.get("/api/health")
    def health(): return {"status":"ok","mode":"local"}
    @app.get("/api/course")
    def course(): return {"days":DAYS,"projects":PROJECTS,"schedule":SCHEDULE,"fixtures":Path(__file__).with_name("fixtures.sql").read_text()}
    @app.get("/api/state")
    def get_state():
        with state() as s: return {**s,"today":today(),"current":current(s)}
    @app.post("/api/availability")
    def availability(body:Approval):
        with state(True) as s:
            s["availability"][today()]={"hours":body.hours,"day":current(s),"at":stamp()}
            return {"ok":True}
    @app.post("/api/task")
    def task(body:Task):
        d=day_data(body.day)
        require(body.task in [t["id"] for t in d["tasks"]],"Invalid task")
        with state(True) as s:
            approve_check(s,body.day)
            s["tasks"].setdefault(str(body.day),{})[body.task]=body.checked
        return {"ok":True}
    @app.post("/api/quiz")
    def quiz(body:Quiz):
        d=day_data(body.day)
        require(len(body.answers)==len(d["quiz"]) and all(0<=a<len(q["choices"]) for a,q in zip(body.answers,d["quiz"])),"Answer every question.")
        results=[a==q["answer"] for a,q in zip(body.answers,d["quiz"])]
        score=round(sum(results)/len(results)*100)
        with state(True) as s:
            approve_check(s,body.day)
            record=s["quizzes"].setdefault(str(body.day),{"best":0,"attempts":[]})
            record["best"]=max(record["best"],score)
            record["attempts"].append({"score":score,"answers":body.answers,"at":stamp()})
        return {"score":score,"results":results}
    @app.post("/api/complete/{day}")
    def complete(day:int):
        d=day_data(day)
        with state(True) as s:
            approve_check(s,day)
            require(all(s["tasks"].get(str(day),{}).get(t["id"]) for t in d["tasks"]),"Finish all seven study blocks.")
            require(s["quizzes"].get(str(day),{}).get("best",0)>=80,"Achieve at least 80% in the quiz.")
            s["completed"][str(day)]={"date":today(),"minutes":480}
            for card in d["flashcards"]:
                s["reviews"].setdefault(card["id"],{"stage":0,"due":(datetime.now(TZ).date()+timedelta(days=1)).isoformat(),"history":[]})
            # Previous approval does not automatically unlock the next day.
            return {"ok":True,"next":current(s)}
    @app.post("/api/review")
    def review(body:Review):
        all_ids={c["id"] for d in DAYS for c in d["flashcards"]}
        require(body.id in all_ids,"Unknown flashcard")
        with state(True) as s:
            r=s["reviews"].get(body.id)
            require(r is not None,"Complete its lesson before reviewing this card.")
            require(r["due"]<=today(),"This card is not due yet.")
            stage=min(r["stage"]+1,len(INTERVALS)-1) if body.remembered else 0
            # Intervals relative to completion for early scheduled stages; later repeat practice.
            gap=(INTERVALS[stage]-INTERVALS[stage-1]) if body.remembered and stage>0 and r["stage"]<len(INTERVALS)-1 else (30 if body.remembered else 1)
            r.update({"stage":stage,"due":(datetime.now(TZ).date()+timedelta(days=gap)).isoformat()})
            r["history"].append({"at":stamp(),"remembered":body.remembered})
        return {"ok":True}
    @app.post("/api/note")
    def note(body:Note):
        day_data(body.day)
        with state(True) as s:s["notes"][str(body.day)]=body.text
        return {"ok":True}
    @app.post("/api/project")
    def project(body:Milestone):
        require(1<=body.project<=len(PROJECTS) and 0<=body.index<len(PROJECTS[body.project-1]["milestones"]),"Unknown milestone")
        with state(True) as s:s["projects"].setdefault(str(body.project),{})[str(body.index)]=body.checked
        return {"ok":True}
    @app.post("/api/interview")
    def interview(body:Interview):
        d=day_data(body.day)
        require(0<=body.index<len(d["interview"]),"Unknown interview question")
        with state(True) as s:s["interviews"][f"{body.day}-{body.index}"]={"answer":body.answer,"score":body.score,"at":stamp()}
        return {"ok":True}
    @app.post("/api/settings")
    def settings(body:Settings):
        with state(True) as s:s["settings"]=body.model_dump()
        return {"ok":True}
    @app.get("/api/backup")
    def backup():
        with state() as s:return s
    @app.get("/api/ollama")
    def ollama():
        try:
            with urllib.request.urlopen("http://127.0.0.1:11434/api/tags",timeout=2) as r: models=json.load(r).get("models",[])
            return {"available":True,"models":[m["name"] for m in models]}
        except Exception:return {"available":False,"models":[]}
    @app.post("/api/tutor")
    def tutor(body:Tutor):
        d=day_data(body.day)
        with state() as s:model=s["settings"]["model"]
        prompt="You are an FDE tutor using local course content. Explain in plain language with a practical example; ask one recall question. Admit uncertainty. Never claim to execute code. Lesson: "+d["title"]+"\n"+"\n".join(d["concepts"])
        payload={"model":model,"messages":[{"role":"system","content":prompt},{"role":"user","content":body.question}],"stream":False,"options":{"num_ctx":2048,"num_predict":350,"temperature":0.3}}
        try:
            req=urllib.request.Request("http://127.0.0.1:11434/api/chat",json.dumps(payload).encode(),{"Content-Type":"application/json"})
            with urllib.request.urlopen(req,timeout=120) as r: response=json.load(r)
            return {"answer":response["message"]["content"],"source":"Local Ollama"}
        except Exception:
            return {"answer":"Local tutor unavailable. Start Ollama and download the selected model. Meanwhile, review these course notes:\n\n"+"\n\n".join(d["concepts"]),"source":"Offline course notes"}
    @app.post("/api/run")
    def run(body:Code):
        if body.language=="sql":
            # Disposable in-memory database, no access to the academy database or file attachments.
            c=sqlite3.connect(":memory:")
            c.enable_load_extension(False)
            def authorize(action,a,b,db,src):
                return sqlite3.SQLITE_DENY if action in (sqlite3.SQLITE_ATTACH,sqlite3.SQLITE_DETACH) else sqlite3.SQLITE_OK
            c.set_authorizer(authorize)
            ticks=[0]
            def progress():
                ticks[0]+=1
                return int(ticks[0]>2000)
            c.set_progress_handler(progress,1000)
            output=[]
            try:
                buffer=""
                for char in body.code:
                    buffer+=char
                    if char==";" and sqlite3.complete_statement(buffer):
                        cur=c.execute(buffer)
                        if cur.description: output.append(json.dumps({"columns":[x[0] for x in cur.description],"rows":cur.fetchmany(100)},indent=2,default=str))
                        else: output.append("OK")
                        buffer=""
                if buffer.strip():
                    cur=c.execute(buffer)
                    output.append(json.dumps({"columns":[x[0] for x in cur.description],"rows":cur.fetchmany(100)},indent=2,default=str) if cur.description else "OK")
                return {"output":"\n".join(output)[:16000],"ok":True}
            except sqlite3.Error as e:return {"output":str(e),"ok":False}
            finally:c.close()
        if not body.trusted: raise HTTPException(400,"Confirm that you trust the Python code. It runs on your computer, not in a security sandbox.")
        # Local trusted code only: environment minimized, timeout, output file limits; not a sandbox.
        # Pytest/FastAPI imports can take longer on low-memory machines; retain 5 seconds of CPU.
        wrapper="import resource,sys; resource.setrlimit(resource.RLIMIT_CPU,(5,5)); resource.setrlimit(resource.RLIMIT_FSIZE,(65536,65536)); exec(compile(sys.argv[1], '<playground>', 'exec'))"
        try:
            with tempfile.TemporaryDirectory(prefix="fde-code-") as tmp, tempfile.TemporaryFile() as out:
                p=subprocess.run([sys.executable,"-I","-c",wrapper,body.code],cwd=tmp,env={"PATH":os.environ.get("PATH",""),"PYTHONIOENCODING":"utf-8"},stdout=out,stderr=subprocess.STDOUT,timeout=15)
                out.seek(0)
                return {"output":out.read(16000).decode("utf-8","replace") or "(no output)","ok":p.returncode==0}
        except subprocess.TimeoutExpired:return {"output":"Execution timed out after 15 seconds.","ok":False}
        except Exception as e:return {"output":f"Execution unavailable: {type(e).__name__}","ok":False}

    dist=ROOT/"frontend"/"dist"
    if (dist/"assets").is_dir():app.mount("/assets",StaticFiles(directory=dist/"assets"),name="assets")
    register_sections(app, state, today)

    @app.get("/{path:path}")
    def frontend(path:str):
        if path.startswith(("api/","assets/")):raise HTTPException(404,"Resource not found")
        index=dist/"index.html"
        if not index.exists():raise HTTPException(503,"Build the frontend with npm run build, then restart.")
        return FileResponse(index, headers={"Cache-Control":"no-cache"})
    return app
app=create_app()
