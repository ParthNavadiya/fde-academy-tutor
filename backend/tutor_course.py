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

# Expand combined units in place while preserving previously published IDs.
# New sections start incomplete; stored completion/notes/attempts are not copied.
def expand_python_unit(filename, unit_number, count, unit_title):
    records = json.loads(Path(__file__).with_name(filename).read_text())
    expected = [f"1/5.{unit_number}.{n}" for n in range(1, count + 1)]
    if list(records) != expected:
        raise ValueError(f"Invalid sequence in {filename}")
    target = COURSE["days"][0]["modules"][4]["sections"]
    index = next(i for i, s in enumerate(target) if s["id"] == expected[0])
    existing_ids = {s["id"] for s in target}
    for sid, record in records.items():
        section, teaching = record["section"], record["teaching"]
        detail = section["detail"]
        if (section["id"] != sid or section["number"] != sid.split("/")[1]
                or (sid != expected[0] and sid in existing_ids)
                or not section["code"].strip() or len(detail["diagram"]) < 3
                or len(detail["walkthrough"]) < 3 or not detail["mistake"]
                or not detail["practice_check"] or section["unit"] != unit_title
                or not teaching["blocks"] or not teaching["expected_code_output"]):
            raise ValueError(f"Invalid expanded lesson: {sid}")
    target[index:index + 1] = [records[sid]["section"] for sid in expected]
    return {sid: record["teaching"] for sid, record in records.items()}

expanded_teaching = expand_python_unit("file_handling.json", 10, 8, "File handling and data processing")
expanded_teaching.update(expand_python_unit("type_validation.json", 11, 7, "Type hints, Pydantic and runtime validation"))
expanded_teaching.update(expand_python_unit("async_programming.json", 12, 8, "Async programming and concurrency"))
expanded_teaching.update(expand_python_unit("decorators_streaming.json", 13, 8, "Decorators, generators, and streaming"))
expanded_teaching.update(expand_python_unit("api_integration.json", 14, 9, "API integration and adapters"))
expanded_teaching.update(expand_python_unit("pytest_testing.json", 15, 9, "Unit testing with pytest"))
expanded_teaching.update(expand_python_unit("final_python.json", 16, 9, "Final Python project"))
SECTIONS = {s["id"]: s for d in COURSE["days"] for m in d["modules"] for s in m["sections"]}

# Keep all previously published section IDs and add only meaningful learning
# outcomes. Modules have variable depths, determined by the authored content.
# The original two additions per module remain required for compatibility;
# further sections are contiguous and may be extended without a fixed quota.
future_ids = set()
for filename, baseline in (("future_sections.txt", True), ("depth_sections.txt", False)):
    file_ids = set()
    for line in Path(__file__).with_name(filename).read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        sid, title, concept, diagram, walkthrough, example, mistake, exercise, expected, interview = line.split("|")
        day_text, number = sid.split("/")
        day_number = int(day_text)
        module_number, section_number = map(int, number.split("."))
        nodes = [node.strip() for node in diagram.split(" > ")]
        steps = [step.strip() for step in walkthrough.split("~")]
        question, answer = interview.split("~")
        if (sid in SECTIONS or sid in future_ids or not 2 <= day_number <= 30
                or not 1 <= module_number <= 5
                or (section_number not in (2, 3) if baseline else section_number < 4)
                or len(nodes) < 3 or len(steps) < 3
                or not all([title, concept, *nodes, *steps, example, mistake, exercise, expected, question, answer])):
            raise ValueError(f"Invalid future subsection in {filename}: {sid}")
        target = COURSE["days"][day_number - 1]["modules"][module_number - 1]["sections"]
        section = {
            "id": sid, "number": number, "title": title, "concepts": [concept],
            "example": example, "tasks": [exercise], "check": [exercise, expected],
            "interview": [question, answer], "status": "upcoming",
            "detail": {"diagram": nodes, "walkthrough": steps, "mistake": mistake, "practice_check": expected},
        }
        target.append(section)
        file_ids.add(sid)
        future_ids.add(sid)
    if baseline:
        expected_ids = {f"{d}/{m}.{n}" for d in range(2, 31) for m in range(1, 6) for n in (2, 3)}
        if file_ids != expected_ids:
            raise ValueError(f"Original future subsection coverage mismatch: {file_ids ^ expected_ids}")
for day in COURSE["days"][1:]:
    for module in day["modules"]:
        module["sections"].sort(key=lambda sec: int(sec["number"].split(".")[-1]))
        expected = [f"{day['day']}/{module['number']}.{n}" for n in range(1, len(module["sections"]) + 1)]
        if [sec["id"] for sec in module["sections"]] != expected:
            raise ValueError(f"Non-contiguous sections in Day {day['day']} module {module['number']}")
# Rebuild the lookup in teaching order so traversal follows each module.
SECTIONS = {s["id"]: s for d in COURSE["days"] for m in d["modules"] for s in m["sections"]}

for sid, source in json.loads(Path(__file__).with_name("future_examples.json").read_text()).items():
    if sid not in future_ids or not source.strip():
        raise ValueError(f"Invalid future code example: {sid}")
    SECTIONS[sid]["code"] = source

# Deepen existing modules in place without changing section IDs or order.
# The same standalone sources are shown and executed by the tutor.
def deepen_module(filename, day, module):
    records = json.loads(Path(__file__).with_name(filename).read_text())
    target = COURSE["days"][day - 1]["modules"][module - 1]["sections"]
    if list(records) != [sec["id"] for sec in target]:
        raise ValueError(f"Existing module section sequence mismatch: {filename}")
    for original in target:
        sid = original["id"]
        record = records[sid]
        replacement, teaching = record["section"], record["teaching"]
        if (replacement["id"] != sid or replacement["number"] != original["number"]
                or replacement["title"] != original["title"]
                or len(replacement["detail"]["diagram"]) < 3
                or len(replacement["detail"]["walkthrough"]) < 3
                or not replacement["code"].strip() or not teaching["expected_code_output"]
                or sid in expanded_teaching):
            raise ValueError(f"Invalid detailed lesson: {sid}")
        original.update(replacement)
        expanded_teaching[sid] = teaching

deepen_module("function_contracts.json", 2, 1)
deepen_module("oop_classes.json", 2, 2)
deepen_module("oop_pillars.json", 2, 3)
deepen_module("data_contracts.json", 2, 4)
deepen_module("clean_pipeline.json", 2, 5)
deepen_module("exception_flow.json", 3, 1)
deepen_module("validation_logging.json", 3, 2)
deepen_module("concurrent_workflows.json", 3, 3)
deepen_module("reliable_operations.json", 3, 4)
deepen_module("testing_reliability.json", 3, 5)
deepen_module("http_contracts.json", 4, 1)

from .teaching import build_teaching
TEACHING = build_teaching(COURSE, SECTIONS, expanded_teaching)
QUIZZES = {q["id"]: q for q in COURSE["quizzes"]}
LESSON_QUIZZES = {"lesson:" + sid: {"questions": content["quiz"]} for sid, content in TEACHING.items()}
INTERVALS = [1, 3, 7, 14, 30]

def blank():
    return {"cursor": next(iter(SECTIONS)), "completed": {}, "reviews": {}, "notes": {}, "attempts": {}, "practicals": {}, "evidence": [], "scheduled": []}

def shift(value, n):
    return (date.fromisoformat(value) + timedelta(days=n)).isoformat()

class Section(BaseModel):
    id: str
    action: Literal["open", "complete", "note", "review", "practice"]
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

    @app.get("/api/section-lesson/{day}/{number}")
    def lesson_teaching(day: int, number: str):
        sid = f"{day}/{number}"
        check_id(sid)
        return TEACHING[sid]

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
                elif body.action == "practice":
                    t.setdefault("lesson_work", {})[body.id] = body.text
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
        q = QUIZZES.get(body.id) or LESSON_QUIZZES.get(body.id)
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
