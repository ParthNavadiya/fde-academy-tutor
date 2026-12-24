"""Offline masterclass presentation and recall assessments.

All lesson facts are supplied by the authored curriculum. Generated recall
questions use actual section answers or diagram/walkthrough stages, not AI.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).parent

def build_teaching(course, sections, extensions=None):
    supplements = json.loads((ROOT / "teaching_content.json").read_text())
    if extensions:
        if supplements.keys() & extensions.keys():
            raise ValueError("Duplicate detailed teaching section")
        supplements.update(extensions)
    if not supplements.keys() <= sections.keys():
        raise ValueError("Unknown detailed teaching section")
    module_context = {}
    day = 0
    module = 0
    for line in (ROOT / "modules.txt").read_text().splitlines():
        if not line.strip():
            continue
        if line.startswith("#"):
            day, module = int(line[1:].strip()), 0
            continue
        module += 1
        _, concept, example, task, question, answer = line.split("|")
        module_context[(day, module)] = {"concept": concept, "example": example, "task": task, "question": question, "answer": answer}
    result = {}
    for d in course["days"]:
        for mindex, mod in enumerate(d["modules"], 1):
            group = mod["sections"]
            for sec in group:
                # Prefer same module/unit distractors. They are other real notes,
                # deliberately not fabricated technical statements.
                peers = [p for p in group if p["id"] != sec["id"]]
                if sec.get("unit"):
                    peers.sort(key=lambda p: p.get("unit") != sec["unit"])
                if len(peers) < 2:
                    peers += [p for p in sections.values() if p["id"] != sec["id"] and p not in peers][:5]
                detail = sec["detail"]
                def question(prompt, correct, distractors, explanation, salt):
                    candidates = [correct]
                    for alt in distractors:
                        if alt.strip() and alt.casefold() not in {a.casefold() for a in candidates}:
                            candidates.append(alt)
                        if len(candidates) == 4:
                            break
                    if len(candidates) < 2:
                        raise ValueError(f"Insufficient recall choices for {sec['id']}")
                    # Fixed hash order, stable across server restarts.
                    candidates.sort(key=lambda a: hashlib.sha256((sec["id"] + salt + a).encode()).digest())
                    return [prompt, candidates, candidates.index(correct), explanation]
                check, interview = sec["check"], sec["interview"]
                steps = detail["walkthrough"]
                quiz = [
                    question("Which prepared answer best matches this lesson's recall question? " + check[0],
                             check[1], [p["check"][1] for p in peers], check[1], "recall"),
                    question("Which prepared answer best matches the interview question? " + interview[0],
                             interview[1], [p["interview"][1] for p in peers], interview[1], "interview"),
                    question("Which is the first step in the taught walkthrough?", steps[0], steps[1:], steps[0], "first"),
                    question("Which is the last step in the taught walkthrough?", steps[-1], steps[:-1], steps[-1], "last"),
                    question("Which caution belongs specifically to this lesson?", detail["mistake"],
                             [p["detail"]["mistake"] for p in peers], detail["mistake"], "caution"),
                ]
                extra = supplements.get(sec["id"], {})
                quiz = extra.get("quiz", quiz)
                if len(quiz) != 5 or any(len(q) != 4 or not 0 <= q[2] < len(q[1]) or len(set(q[1])) != len(q[1]) for q in quiz):
                    raise ValueError(f"Invalid lesson quiz for {sec['id']}")
                context = module_context[(d["day"], mindex)]
                interview_pairs = extra.get("interviews") or [sec["interview"], sec["check"]]
                # A practice/recall prompt is not necessarily an interview; show
                # the separate module-level interview if useful.
                if not extra.get("interviews"):
                    module_pair = [context["question"], context["answer"]]
                    if module_pair not in interview_pairs:
                        interview_pairs.append(module_pair)
                result[sec["id"]] = {
                    **extra,
                    "module_title": mod["title"],
                    "module_context": context,
                    "interviews": interview_pairs,
                    "quiz": quiz,
                    "quiz_source": "authored" if "quiz" in extra else "curriculum recall",
                    "assignment": extra.get("assignment", sec["tasks"]),
                    "assignment_answer": extra.get("assignment_answer", detail["practice_check"])
                }
    return result
