"""Section-level tutoring stored in the same transactional SQLite workspace."""
import json
from datetime import date, timedelta
from pathlib import Path
from fastapi import HTTPException
from pydantic import BaseModel, Field
from typing import Literal

COURSE = json.loads(Path(__file__).with_name("sections.json").read_text())
SECTIONS = {s["id"]: s for d in COURSE["days"] for m in d["modules"] for s in m["sections"]}
# The expanded explanations are maintained separately from stable section IDs.
# Fail loudly on missing, duplicate, empty, or malformed lesson content.
details = {}
for line in Path(__file__).with_name("lesson_details.txt").read_text().splitlines():
    if not line.strip() or line.startswith("#"):
        continue
    section_id, diagram, walkthrough, mistake, practice_check = line.split("|")
    nodes = [node.strip() for node in diagram.split(" > ")]
    steps = [step.strip() for step in walkthrough.split("~")]
    if section_id in details or len(nodes) < 3 or len(steps) < 3 or not all([*nodes, *steps, mistake, practice_check]):
        raise ValueError(f"Invalid detailed lesson: {section_id}")
    details[section_id] = {"diagram": nodes, "walkthrough": steps, "mistake": mistake, "practice_check": practice_check}
if details.keys() != SECTIONS.keys():
    raise ValueError(f"Detailed lesson coverage mismatch: {SECTIONS.keys() ^ details.keys()}")
for sid, section in SECTIONS.items():
    section["detail"] = details[sid]

QUIZZES = {q["id"]: q for q in COURSE["quizzes"]}
INTERVALS = [1, 3, 7, 14, 30]

def blank():
    return {"cursor": next(iter(SECTIONS)), "completed": {}, "reviews": {}, "notes": {}, "attempts": {}, "practicals": {}, "evidence": [], "scheduled": []}

def shift(value, n):
    return (date.fromisoformat(value) + timedelta(days=n)).isoformat()

class Section(BaseModel):
    id: str
    action: Literal["open", "complete", "note", "review"]
    text: str = Field(default="", max_length=20000)
    remembered: bool = False

class Quiz(BaseModel):
    id: str
    answers: list[int] = Field(max_length=100)

class Practical(BaseModel):
    index: int
    text: str = Field(max_length=20000)

class History(BaseModel):
    cursor: str
    evidence: list[tuple[str, str, str]] = Field(max_length=100)
    scheduled: list[tuple[str, str]] = Field(max_length=100)

def register(app, state, today):
    def check_id(id):
        if id not in SECTIONS: raise HTTPException(404, "Section not found")
    def approved(s):
        if not s["availability"].get(today(), {}).get("hours", 0):
            raise HTTPException(409, "Approve today's learning availability first.")
    @app.get("/api/sections")
    def course(): return COURSE

    @app.get("/api/section-state")
    def study():
        with state() as s:
            return s.get("section_tutor", blank())

    @app.post("/api/section")
    def section(body: Section):
        check_id(body.id)
        with state(True) as s:
            t = s.setdefault("section_tutor", blank())
            if body.action == "open":
                t["cursor"] = body.id
            else:
                approved(s)
                if body.action == "complete":
                    if body.id not in t["completed"]:
                        t["completed"][body.id] = today()
                        t["reviews"][body.id] = {"stage": 0, "due": shift(today(), 1)}
                elif body.action == "note":
                    t["notes"][body.id] = body.text
                elif body.action == "review":
                    r = t["reviews"].get(body.id)
                    if not r or not r["due"] or r["due"] > today():
                        raise HTTPException(409, "This card is not due.")
                    stage = r["stage"] + int(body.remembered)
                    due = None if stage == len(INTERVALS) else max(shift(today(),1),shift(t["completed"][body.id],INTERVALS[stage])) if body.remembered else shift(today(),1)
                    t["reviews"][body.id] = {"stage":stage,"due":due}
            return t

    @app.post("/api/section-quiz")
    def quiz(body: Quiz):
        q = QUIZZES.get(body.id)
        if not q: raise HTTPException(404,"Quiz not found")
        questions = q["questions"]
        if len(body.answers)!=len(questions) or any(not 0 <= a < len(question[1]) for a,question in zip(body.answers,questions)):
            raise HTTPException(422,"Answer every question.")
        score=sum(a==question[2] for a,question in zip(body.answers,questions))
        with state(True) as s:
            approved(s)
            t=s.setdefault("section_tutor",blank())
            t["attempts"].setdefault(body.id,[]).append({"date":today(),"score":score,"total":len(questions)})
        return {"score":score,"total":len(questions)}

    @app.post("/api/section-practical")
    def practical(body: Practical):
        if not 0<=body.index<len(COURSE["practicals"]): raise HTTPException(404,"Practical not found")
        with state(True) as s:
            approved(s)
            t=s.setdefault("section_tutor",blank())
            t["practicals"][str(body.index)]=body.text
            return t

    @app.post("/api/section-import")
    def history(body: History):
        check_id(body.cursor)
        try:
            for due,_ in body.scheduled: date.fromisoformat(due)
        except ValueError: raise HTTPException(422,"Invalid review date")
        if any(len(x)>2000 for row in [*body.evidence,*body.scheduled] for x in row):
            raise HTTPException(422,"History field too large")
        with state(True) as s:
            t=s.setdefault("section_tutor",blank())
            t.update(cursor=body.cursor,evidence=[list(r) for r in body.evidence],scheduled=[list(r) for r in body.scheduled])
            return t
