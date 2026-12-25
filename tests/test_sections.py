import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from backend.main import create_app
from backend.tutor_course import COURSE, SECTIONS, TEACHING

class SectionsTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.db=Path(self.tmp.name)/"test.sqlite3"
        self.client=TestClient(create_app(self.db))
    def tearDown(self): self.tmp.cleanup()
    def post(self,path,body): return self.client.post('/api/'+path,json=body)
    def test_curriculum(self):
        self.assertEqual(len(COURSE['days']),30)
        self.assertEqual(len(SECTIONS),693)
        self.assertTrue(all(s['check'][0] and s['check'][1] and s['tasks'] for s in SECTIONS.values()))
        self.assertTrue(all(len(s['detail']['diagram'])>=3 and len(s['detail']['walkthrough'])>=3 and s['detail']['mistake'] and s['detail']['practice_check'] for s in SECTIONS.values()))
        self.assertEqual(len({tuple(s['detail']['walkthrough']) for s in SECTIONS.values()}),693)
        self.assertEqual(sum(len(m['sections']) for m in COURSE['days'][0]['modules']),139)
        for day in COURSE['days'][1:]:
            self.assertEqual(len(day['modules']),5)
            for module in day['modules']:
                count = len(module['sections'])
                self.assertGreaterEqual(count,3)
                self.assertEqual([s['id'] for s in module['sections']], [
                    f"{day['day']}/{module['number']}.{n}" for n in range(1, count+1)
                ])
                self.assertEqual(len({s['title'] for s in module['sections']}),count)
        from collections import Counter
        distribution = Counter(len(m['sections']) for d in COURSE['days'][1:] for m in d['modules'])
        self.assertEqual(distribution, {3:57,4:65,5:18,6:3,7:1,8:1})
        self.assertEqual([len(m['sections']) for m in COURSE['days'][1]['modules']], [5,4,6,5,8])
        self.assertEqual([len(m['sections']) for m in COURSE['days'][29]['modules']], [3,3,3,3,3])
        self.assertEqual(len(COURSE['quizzes']),6)
        self.assertEqual(len(COURSE['practicals']),6)
    def test_all_section_teaching_and_quizzes(self):
        self.assertEqual(set(TEACHING),set(SECTIONS))
        for sid,content in TEACHING.items():
            self.assertEqual(len(content['quiz']),5,sid)
            self.assertTrue(content['assignment'] and content['assignment_answer'] and len(content['interviews'])>=2,sid)
            self.assertTrue(content['module_context']['concept'] and content['module_context']['example'],sid)
            for prompt,choices,correct,why in content['quiz']:
                self.assertTrue(prompt and why and len(choices)>=2,sid)
                self.assertEqual(len(choices),len(set(choices)),sid)
                self.assertTrue(0<=correct<len(choices),sid)
        self.assertEqual(self.client.get('/api/section-lesson/999/1.1').status_code,404)
        sample=self.client.get('/api/section-lesson/1/5.9.1').json()
        self.assertEqual(sample['quiz_source'],'authored')
        self.assertEqual(sample['lab'],'ticket-pricing')
        self.assertEqual(len(sample['blocks'][0]['files']),2)
    def test_lesson_assessment_and_assignment_persist(self):
        sid='1/5.9.1'
        quiz=TEACHING[sid]['quiz']
        body={'id':'lesson:'+sid,'answers':[q[2] for q in quiz]}
        self.assertEqual(self.post('section-quiz',body).status_code,409)
        self.assertEqual(self.post('section',{'id':sid,'action':'practice','text':'my solution'}).status_code,409)
        self.post('availability',{'hours':2})
        self.assertEqual(self.post('section-quiz',body).json(),{'score':5,'total':5})
        wrong=[(q[2]+1)%len(q[1]) for q in quiz]
        self.assertEqual(self.post('section-quiz',{'id':'lesson:'+sid,'answers':wrong}).json()['score'],0)
        self.assertEqual(self.post('section-quiz',{'id':'lesson:'+sid,'answers':[999]}).status_code,422)
        self.assertEqual(self.post('section',{'id':sid,'action':'practice','text':'my solution'}).status_code,200)
        state=TestClient(create_app(self.db)).get('/api/section-state').json()
        self.assertEqual(state['lesson_work'][sid],'my solution')
        self.assertEqual([a['score'] for a in state['attempts']['lesson:'+sid]],[5,0])
        self.assertNotIn(sid,state['completed'])
        # Existing quiz and attempt namespaces remain independent.
        self.assertNotIn(COURSE['quizzes'][0]['id'],state['attempts'])
    def test_approval_and_persistence(self):
        id='1/5.8.2'
        self.assertEqual(self.post('section',{'id':id,'action':'complete'}).status_code,409)
        self.post('availability',{'hours':2})
        r=self.post('section',{'id':id,'action':'complete'})
        self.assertEqual(r.status_code,200)
        self.assertIn(id,r.json()['completed'])
        self.post('section',{'id':id,'action':'note','text':'Check exceptions'})
        self.post('section',{'id':id,'action':'open'})
        s=TestClient(create_app(self.db)).get('/api/section-state').json()
        self.assertEqual(s['cursor'],id)
        self.assertEqual(s['notes'][id],'Check exceptions')
        self.assertEqual(s['reviews'][id]['stage'],0)
        self.assertEqual(self.post('section',{'id':id,'action':'review','remembered':True}).status_code,409)
    def test_file_handling_unit_all_eight(self):
        expected = [f"1/5.10.{n}" for n in range(1, 9)]
        python_sections = COURSE["days"][0]["modules"][4]["sections"]
        actual = [s["id"] for s in python_sections if s.get("unit") == "File handling and data processing"]
        self.assertEqual(actual, expected)
        i = next(i for i, s in enumerate(python_sections) if s["id"] == expected[0])
        self.assertEqual(python_sections[i-1]["id"], "1/5.9.5")
        self.assertEqual(python_sections[i+8]["id"], "1/5.11.1")
        labs = set()
        for sid in expected:
            with self.subTest(sid=sid):
                r = self.client.get("/api/section-lesson/" + sid)
                self.assertEqual(r.status_code, 200)
                content = r.json()
                self.assertEqual(content["quiz_source"], "authored")
                self.assertGreaterEqual(len(content["blocks"]), 4)
                self.assertGreaterEqual(len(content["interviews"]), 5)
                self.assertGreaterEqual(len(content["assignment"]), 4)
                self.assertTrue(content["comparison"]["rows"] and content["expected_code_output"])
                self.assertTrue(content["lab"].startswith("file-"))
                labs.add(content["lab"])
                code = SECTIONS[sid]["code"]
                result = self.post("run", {"language":"python", "code":code, "trusted":True})
                self.assertEqual(result.status_code, 200)
                self.assertTrue(result.json()["ok"], result.json())
                self.assertEqual(result.json()["output"].strip(), content["expected_code_output"])
                for b in content["blocks"]:
                    for f in b.get("files", []):
                        if f["name"].endswith(".py"):
                            compile(f["code"], f["name"], "exec")
        self.assertEqual(len(labs), 8)

    def test_file_handling_legacy_and_new_progress(self):
        self.post("availability", {"hours":4})
        old, new = "1/5.10.1", "1/5.10.2"
        self.post("section", {"id":old,"action":"note","text":"Original note"})
        self.post("section", {"id":old,"action":"complete"})
        self.post("section", {"id":new,"action":"open"})
        self.post("section", {"id":new,"action":"practice","text":"Context manager solution"})
        for sid in (old,new):
            self.assertEqual(self.post("section-quiz", {"id":"lesson:"+sid,
                "answers":[q[2] for q in TEACHING[sid]["quiz"]]}).json(), {"score":5,"total":5})
        state = TestClient(create_app(self.db)).get("/api/section-state").json()
        self.assertIn(old, state["completed"])
        self.assertNotIn(new, state["completed"])
        self.assertEqual(state["cursor"], new)
        self.assertEqual(state["notes"][old], "Original note")
        self.assertEqual(state["lesson_work"][new], "Context manager solution")
        self.assertEqual(state["attempts"]["lesson:"+old][0]["score"],5)
        self.assertEqual(state["attempts"]["lesson:"+new][0]["score"],5)

    def test_type_validation_unit_all_seven(self):
        expected = [f"1/5.11.{n}" for n in range(1, 8)]
        python_sections = COURSE["days"][0]["modules"][4]["sections"]
        self.assertEqual([s["id"] for s in python_sections if s.get("unit") == "Type hints, Pydantic and runtime validation"], expected)
        i = next(i for i, s in enumerate(python_sections) if s["id"] == expected[0])
        self.assertEqual(python_sections[i-1]["id"], "1/5.10.8")
        self.assertEqual(python_sections[i+7]["id"], "1/5.12.1")
        labs = set()
        for sid in expected:
            with self.subTest(sid=sid):
                content = self.client.get("/api/section-lesson/" + sid).json()
                self.assertEqual(content["quiz_source"], "authored")
                self.assertGreaterEqual(len(content["blocks"]), 4)
                self.assertGreaterEqual(len(content["interviews"]), 5)
                self.assertEqual(len(content["quiz"]), 5)
                self.assertTrue(content["comparison"]["rows"] and content["assignment"])
                labs.add(content["lab"])
                result = self.post("run", {"language":"python","code":SECTIONS[sid]["code"],"trusted":True})
                self.assertEqual(result.status_code, 200)
                self.assertTrue(result.json()["ok"], result.json())
                # Some FastAPI/Starlette versions print an import deprecation
                # warning to stderr; the playground combines stdout and stderr.
                self.assertTrue(result.json()["output"].strip().endswith(content["expected_code_output"]), result.json())
                for b in content["blocks"]:
                    for f in b.get("files", []):
                        if f["name"].endswith(".py"):
                            compile(f["code"], f["name"], "exec")
        self.assertEqual(len(labs), 7)

    def test_type_validation_progress(self):
        self.post("availability", {"hours":4})
        old, new = "1/5.11.1", "1/5.11.7"
        self.post("section", {"id":old,"action":"complete"})
        self.post("section", {"id":old,"action":"note","text":"Types need runtime validation"})
        self.post("section", {"id":new,"action":"open"})
        self.post("section", {"id":new,"action":"practice","text":"TestClient 201 422 502"})
        self.assertEqual(self.post("section-quiz", {"id":"lesson:"+new,
            "answers":[q[2] for q in TEACHING[new]["quiz"]]}).json(), {"score":5,"total":5})
        state = TestClient(create_app(self.db)).get("/api/section-state").json()
        self.assertIn(old,state["completed"])
        self.assertNotIn(new,state["completed"])
        self.assertEqual(state["notes"][old],"Types need runtime validation")
        self.assertEqual(state["lesson_work"][new],"TestClient 201 422 502")
        self.assertEqual(state["attempts"]["lesson:"+new][0]["score"],5)
        self.assertEqual(state["cursor"],new)

    def test_async_programming_unit_all_eight(self):
        expected = [f"1/5.12.{n}" for n in range(1, 9)]
        sections = COURSE["days"][0]["modules"][4]["sections"]
        self.assertEqual([s["id"] for s in sections if s.get("unit") == "Async programming and concurrency"], expected)
        i = next(i for i, s in enumerate(sections) if s["id"] == expected[0])
        self.assertEqual(sections[i-1]["id"], "1/5.11.7")
        self.assertEqual(sections[i+8]["id"], "1/5.13.1")
        labs = set()
        for sid in expected:
            with self.subTest(sid=sid):
                response = self.client.get("/api/section-lesson/" + sid)
                self.assertEqual(response.status_code, 200)
                content = response.json()
                self.assertEqual(content["quiz_source"], "authored")
                self.assertGreaterEqual(len(content["blocks"]), 4)
                self.assertGreaterEqual(len(content["interviews"]), 5)
                self.assertGreaterEqual(len(content["assignment"]), 4)
                self.assertEqual(len(content["quiz"]), 5)
                self.assertTrue(content["comparison"]["rows"] and content["lab"].startswith("async-"))
                labs.add(content["lab"])
                src = SECTIONS[sid]["code"]
                if sid == expected[-1]:
                    src += """
with TestClient(app) as client:
    for title, valid_sources in (("Broken provider", 1), ("Slow provider", 1), ("Disagreement", 2)):
        r = client.post("/triage", json={"title": title})
        assert r.json() == {"status": "review_required", "priority": None, "valid_sources": valid_sources}
    r = client.post("/triage", json={"title": "Server down"})
    assert r.json() == {"status": "suggested", "priority": "high", "valid_sources": 2}
    assert client.post("/triage", json={"title": ""}).status_code == 422
    assert client.post("/triage", json={"title": "All unavailable"}).status_code == 503
"""
                result = self.post("run", {"language":"python","code":src,"trusted":True})
                self.assertEqual(result.status_code, 200)
                self.assertTrue(result.json()["ok"], result.json())
                self.assertTrue(result.json()["output"].strip().endswith(content["expected_code_output"]), result.json())
                for block in content["blocks"]:
                    for file in block.get("files", []):
                        if file["name"].endswith(".py"):
                            compile(file["code"], file["name"], "exec")
        self.assertEqual(len(labs), 8)

    def test_async_programming_preserves_progress(self):
        self.post("availability", {"hours":4})
        old, new = "1/5.12.1", "1/5.12.8"
        self.post("section", {"id":old,"action":"complete"})
        self.post("section", {"id":old,"action":"note","text":"Existing async notes"})
        self.post("section", {"id":new,"action":"open"})
        self.post("section", {"id":new,"action":"practice","text":"No provider agreement means review"})
        self.assertEqual(self.post("section-quiz", {"id":"lesson:"+new,
            "answers":[q[2] for q in TEACHING[new]["quiz"]]}).json(), {"score":5,"total":5})
        state = TestClient(create_app(self.db)).get("/api/section-state").json()
        self.assertIn(old,state["completed"])
        self.assertNotIn(new,state["completed"])
        self.assertEqual(state["notes"][old],"Existing async notes")
        self.assertEqual(state["lesson_work"][new],"No provider agreement means review")
        self.assertEqual(state["attempts"]["lesson:"+new][0]["score"],5)
        self.assertEqual(state["cursor"],new)

    def test_decorators_streaming_all_eight(self):
        expected = [f"1/5.13.{n}" for n in range(1, 9)]
        sections = COURSE["days"][0]["modules"][4]["sections"]
        self.assertEqual([s["id"] for s in sections if s.get("unit") == "Decorators, generators, and streaming"], expected)
        i = next(i for i, s in enumerate(sections) if s["id"] == expected[0])
        self.assertEqual(sections[i-1]["id"], "1/5.12.8")
        self.assertEqual(sections[i+8]["id"], "1/5.14.1")
        labs = set()
        for sid in expected:
            with self.subTest(sid=sid):
                response = self.client.get("/api/section-lesson/" + sid)
                self.assertEqual(response.status_code, 200)
                content = response.json()
                self.assertEqual(content["quiz_source"], "authored")
                self.assertGreaterEqual(len(content["blocks"]), 4)
                self.assertGreaterEqual(len(content["interviews"]), 5)
                self.assertGreaterEqual(len(content["assignment"]), 4)
                self.assertEqual(len(content["quiz"]), 5)
                self.assertTrue(content["comparison"]["rows"] and content["lab"].startswith("dg-"))
                labs.add(content["lab"])
                src = SECTIONS[sid]["code"]
                if sid == expected[3]:
                    src += """
from io import StringIO
from contextlib import redirect_stdout

async def extra_checks():
    attempts = 0
    @retry_read(2)
    async def unavailable():
        nonlocal attempts
        attempts += 1
        raise TimeoutError("still unavailable")
    try:
        await unavailable()
    except TimeoutError:
        assert attempts == 2
    else:
        raise AssertionError("Timeout must propagate")

    attempts = 0
    @retry_read(3)
    async def forbidden():
        nonlocal attempts
        attempts += 1
        raise PermissionError("denied")
    try:
        await forbidden()
    except PermissionError:
        assert attempts == 1
    else:
        raise AssertionError("Permission error must propagate")

    attempts = 0
    @retry_read(3)
    async def cancelled():
        nonlocal attempts
        attempts += 1
        raise asyncio.CancelledError
    try:
        await cancelled()
    except asyncio.CancelledError:
        assert attempts == 1
    else:
        raise AssertionError("Cancellation must propagate")

with redirect_stdout(StringIO()):
    asyncio.run(extra_checks())
try:
    retry_read(0)
except ValueError:
    pass
else:
    raise AssertionError("Invalid attempt count")
"""
                elif sid == expected[5]:
                    src += """
assert list(batches(iter([1,2,3,4,5]), 2)) == [[1,2],[3,4],[5]]
try:
    next(batches(iter([1]), 0))
except ValueError:
    pass
else:
    raise AssertionError("Invalid batch size")
"""
                elif sid == expected[-1]:
                    src += r"""
with TestClient(app) as client:
    for question, kinds in (("Hello", ["token","token","done"]), ("Broken provider", ["token","stream_error"])):
        r = client.get("/stream", params={"question":question})
        assert r.status_code == 200
        assert "text/event-stream" in r.headers["content-type"]
        assert r.text.endswith("\n\n")
        payloads = []
        for part in r.text.strip().split("\n\n"):
            name, data = part.splitlines()
            event = StreamEvent.model_validate_json(data[6:])
            assert name == "event: " + event.kind
            payloads.append(event)
        assert [e.kind for e in payloads] == kinds
        assert [e.seq for e in payloads] == list(range(1,len(kinds)+1))
    assert client.get("/stream", params={"question":""}).status_code == 422

async def close_check():
    global provider
    original = provider
    closed = []
    async def tracked(question):
        try:
            yield "first"
            await asyncio.Event().wait()
        finally:
            closed.append(True)
    provider = tracked
    try:
        async with aclosing(events("Hello")) as stream:
            assert "event: token" in await anext(stream)
        assert closed == [True]
    finally:
        provider = original
asyncio.run(close_check())
"""
                result = self.post("run", {"language":"python","code":src,"trusted":True})
                self.assertEqual(result.status_code, 200)
                self.assertTrue(result.json()["ok"], result.json())
                self.assertTrue(result.json()["output"].strip().endswith(content["expected_code_output"]), result.json())
                for block in content["blocks"]:
                    for file in block.get("files", []):
                        if file["name"].endswith(".py"):
                            compile(file["code"], file["name"], "exec")
        self.assertEqual(len(labs), 8)

    def test_decorators_streaming_preserves_progress(self):
        self.post("availability", {"hours":4})
        old, new = "1/5.13.1", "1/5.13.8"
        self.post("section", {"id":old,"action":"complete"})
        self.post("section", {"id":old,"action":"note","text":"Existing decorator notes"})
        self.post("section", {"id":new,"action":"open"})
        self.post("section", {"id":new,"action":"practice","text":"Partial stream is not done"})
        self.assertEqual(self.post("section-quiz", {"id":"lesson:"+new,
            "answers":[q[2] for q in TEACHING[new]["quiz"]]}).json(), {"score":5,"total":5})
        state = TestClient(create_app(self.db)).get("/api/section-state").json()
        self.assertIn(old,state["completed"])
        self.assertNotIn(new,state["completed"])
        self.assertEqual(state["notes"][old],"Existing decorator notes")
        self.assertEqual(state["lesson_work"][new],"Partial stream is not done")
        self.assertEqual(state["attempts"]["lesson:"+new][0]["score"],5)
        self.assertEqual(state["cursor"],new)

    def test_api_integration_all_nine(self):
        expected = [f"1/5.14.{n}" for n in range(1, 10)]
        sections = COURSE["days"][0]["modules"][4]["sections"]
        self.assertEqual([s["id"] for s in sections if s.get("unit") == "API integration and adapters"], expected)
        i = next(i for i, s in enumerate(sections) if s["id"] == expected[0])
        self.assertEqual(sections[i-1]["id"], "1/5.13.8")
        self.assertEqual(sections[i+9]["id"], "1/5.15.1")
        labs = set()
        for sid in expected:
            with self.subTest(sid=sid):
                response = self.client.get("/api/section-lesson/" + sid)
                self.assertEqual(response.status_code, 200)
                content = response.json()
                self.assertEqual(content["quiz_source"], "authored")
                self.assertGreaterEqual(len(content["blocks"]), 4)
                self.assertGreaterEqual(len(content["interviews"]), 5)
                self.assertGreaterEqual(len(content["assignment"]), 4)
                self.assertEqual(len(content["quiz"]), 5)
                self.assertTrue(content["comparison"]["rows"] and content["lab"].startswith("api-"))
                labs.add(content["lab"])
                src = SECTIONS[sid]["code"]
                if sid == expected[4]:
                    src += """
from pydantic import ValidationError

for payload, error in [
    ({"case_id":101,"subject":"Subject","state":"UNKNOWN"}, KeyError),
    ({"case_id":999,"subject":"Subject","state":"ACTIVE"}, ValueError),
    ({"case_id":"101","subject":"Subject","state":"ACTIVE"}, ValidationError),
]:
    with httpx.Client(base_url="https://crm.example.test",
                      transport=httpx.MockTransport(lambda request: httpx.Response(200,json=payload))) as c:
        try:
            CRMAdapter(c).fetch(101)
        except error:
            pass
        else:
            raise AssertionError("Invalid provider mapping accepted")
"""
                elif sid == expected[6]:
                    src += """
import tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)/"inbox.sqlite3"
    c = sqlite3.connect(path)
    c.executescript('CREATE TABLE inbox(event_id TEXT PRIMARY KEY,digest TEXT NOT NULL); CREATE TABLE audit(event_id TEXT PRIMARY KEY,invoice_id TEXT NOT NULL);')
    assert accept(c, raw, sign(raw)) == (200, "accepted")
    c.close()
    c = sqlite3.connect(path)
    assert accept(c, raw, sign(raw)) == (200, "duplicate ignored")
    malformed = b'{"event_id":""}'
    assert accept(c, malformed, sign(malformed))[0] == 422
    assert accept(c, raw, "not-ascii-\u2603")[0] == 401
    assert c.execute("SELECT COUNT(*) FROM audit").fetchone()[0] == 1
    # A failed local audit insert rolls back the inbox insert as well.
    with c:
        c.execute("INSERT INTO audit VALUES (?,?)", ("evt-rollback","INV-other"))
    body = raw.replace(b"evt-101", b"evt-rollback")
    try:
        accept(c,body,sign(body))
    except sqlite3.IntegrityError:
        pass
    else:
        raise AssertionError("Expected rollback")
    assert c.execute("SELECT COUNT(*) FROM inbox WHERE event_id='evt-rollback'").fetchone()[0] == 0
    c.close()
"""
                elif sid == expected[7]:
                    src += """
def repeated(request):
    return httpx.Response(200,json={"items":[{"id":101}],"next_cursor":"again"})
with httpx.Client(base_url="https://crm.example.test",transport=httpx.MockTransport(repeated)) as c:
    for budget, message in ((5,"repeated cursor"),(1,"page budget exhausted")):
        try:
            list(iter_tickets(c,max_pages=budget))
        except ValueError as e:
            assert str(e)==message
        else:
            raise AssertionError("Incomplete traversal incorrectly accepted")
"""
                elif sid == expected[-1]:
                    src += """
with TestClient(app) as client:
    assert client.post("/triage",json={"ticket_id":101}).json() == {"ticket_id":101,"status":"suggested","priority":"low"}
    for ticket_id in (102,103):
        assert client.post("/triage",json={"ticket_id":ticket_id}).json() == {"ticket_id":ticket_id,"status":"review_required","priority":None}
    for ticket_id, status in ((999,404),(500,502),(0,422),("101",422),(True,422)):
        assert client.post("/triage",json={"ticket_id":ticket_id}).status_code == status
"""
                result = self.post("run", {"language":"python","code":src,"trusted":True})
                self.assertEqual(result.status_code, 200)
                self.assertTrue(result.json()["ok"], result.json())
                self.assertTrue(result.json()["output"].strip().endswith(content["expected_code_output"]), result.json())
                for block in content["blocks"]:
                    for file in block.get("files", []):
                        if file["name"].endswith(".py"):
                            compile(file["code"], file["name"], "exec")
        self.assertEqual(len(labs), 9)

    def test_api_integration_preserves_progress(self):
        self.post("availability", {"hours":4})
        old, new = "1/5.14.1", "1/5.14.9"
        self.post("section", {"id":old,"action":"complete"})
        self.post("section", {"id":old,"action":"note","text":"Existing integration notes"})
        self.post("section", {"id":new,"action":"open"})
        self.post("section", {"id":new,"action":"practice","text":"Provider failure requires review or safe error"})
        self.assertEqual(self.post("section-quiz", {"id":"lesson:"+new,
            "answers":[q[2] for q in TEACHING[new]["quiz"]]}).json(), {"score":5,"total":5})
        state = TestClient(create_app(self.db)).get("/api/section-state").json()
        self.assertIn(old,state["completed"])
        self.assertNotIn(new,state["completed"])
        self.assertEqual(state["notes"][old],"Existing integration notes")
        self.assertEqual(state["lesson_work"][new],"Provider failure requires review or safe error")
        self.assertEqual(state["attempts"]["lesson:"+new][0]["score"],5)
        self.assertEqual(state["cursor"],new)

    def test_pytest_unit_all_nine(self):
        import ast
        expected = [f"1/5.15.{n}" for n in range(1, 10)]
        counts = [2, 7, 3, 4, 6, 3, 5, 6, 12]
        sections = COURSE["days"][0]["modules"][4]["sections"]
        self.assertEqual([s["id"] for s in sections if s.get("unit") == "Unit testing with pytest"], expected)
        i = next(i for i,s in enumerate(sections) if s["id"] == expected[0])
        self.assertEqual(sections[i-1]["id"], "1/5.14.9")
        self.assertEqual(sections[i+9]["id"], "1/5.16.1")
        labs = set()
        for sid,count in zip(expected,counts):
            with self.subTest(sid=sid):
                content = self.client.get("/api/section-lesson/"+sid).json()
                self.assertEqual(content["quiz_source"], "authored")
                self.assertEqual(len(content["quiz"]), 5)
                self.assertGreaterEqual(len(content["blocks"]), 5)
                self.assertGreaterEqual(len(content["interviews"]), 5)
                self.assertGreaterEqual(len(content["assignment"]), 4)
                self.assertTrue(content["lab"].startswith("pt-"))
                labs.add(content["lab"])
                self.assertEqual(content["expected_code_output"], f"pytest passed: {count}")
                file = content["blocks"][-1]["files"][0]
                self.assertEqual(file["code"], (Path(__file__).resolve().parents[1] / "labs" / "pytest_masterclass" / file["name"]).read_text())
                # Ensure the actual trusted playground runs the same test source.
                source = SECTIONS[sid]["code"]
                tree = ast.parse(source)
                embedded = next(ast.literal_eval(node.value) for node in tree.body if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="test_source" for t in node.targets))
                self.assertEqual(embedded, file["code"])
                run = self.post("run", {"language":"python","code":source,"trusted":True})
                self.assertEqual(run.status_code,200)
                self.assertTrue(run.json()["ok"],run.json())
                self.assertTrue(run.json()["output"].strip().endswith(f"pytest passed: {count}"),run.json())
        self.assertEqual(len(labs), 9)
        self.assertEqual(sum(counts),48)
        # A broken assertion must propagate actual pytest failure, not print success.
        bad = SECTIONS[expected[0]]["code"].replace("assert actual == 7500","assert actual == 7400")
        run = self.post("run", {"language":"python","code":bad,"trusted":True}).json()
        self.assertFalse(run["ok"])
        self.assertIn("1 failed",run["output"])
        self.assertNotIn("pytest passed: 2",run["output"])

    def test_pytest_unit_preserves_progress(self):
        self.post("availability", {"hours":4})
        original,new = "1/5.15.1","1/5.15.9"
        self.post("section", {"id":original,"action":"complete"})
        self.post("section", {"id":original,"action":"note","text":"Prior unit testing notes"})
        self.post("section", {"id":new,"action":"open"})
        self.post("section", {"id":new,"action":"practice","text":"Test that rejected ticket never calls AI"})
        response = self.post("section-quiz", {"id":"lesson:"+new,"answers":[q[2] for q in TEACHING[new]["quiz"]]})
        self.assertEqual(response.json(),{"score":5,"total":5})
        state = TestClient(create_app(self.db)).get("/api/section-state").json()
        self.assertIn(original,state["completed"])
        self.assertNotIn(new,state["completed"])
        self.assertEqual(state["notes"][original],"Prior unit testing notes")
        self.assertEqual(state["lesson_work"][new],"Test that rejected ticket never calls AI")
        self.assertEqual(state["attempts"]["lesson:"+new][0]["score"],5)
        self.assertEqual(state["cursor"],new)

    def test_final_python_unit_all_nine(self):
        import ast
        root = Path(__file__).resolve().parents[1] / "labs" / "invoice_review"
        expected = [f"1/5.16.{n}" for n in range(1,10)]
        self.assertEqual([s["id"] for s in SECTIONS.values() if s.get("unit") == "Final Python project"], expected)
        ids = list(SECTIONS)
        self.assertEqual(ids[ids.index(expected[0])-1], "1/5.15.9")
        self.assertEqual(ids[ids.index(expected[-1])+1], "2/1.1")
        for n,sid in enumerate(expected,1):
            with self.subTest(sid=sid):
                content = self.client.get("/api/section-lesson/"+sid).json()
                self.assertEqual(content["quiz_source"],"authored")
                self.assertEqual(content["lab"],f"fp-{n}")
                self.assertEqual(len(content["quiz"]),5)
                self.assertGreaterEqual(len(content["blocks"]),5)
                self.assertGreaterEqual(len(content["assignment"]),4)
                for file in content["blocks"][-1]["files"]:
                    self.assertEqual(file["code"],(root/file["name"]).read_text())
                source = SECTIONS[sid]["code"]
                self.assertLessEqual(len(source),16000)
                tree = ast.parse(source)
                files = next(ast.literal_eval(node.value) for node in tree.body if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="FILES" for t in node.targets))
                for name,code in files.items():
                    self.assertEqual(code,(root/name).read_text())
                run = self.post("run", {"language":"python","code":source,"trusted":True})
                self.assertEqual(run.status_code,200)
                self.assertTrue(run.json()["ok"],run.json())
                self.assertIn(content["expected_code_output"],run.json()["output"])
                if n == 8:
                    self.assertIn("11 passed",run.json()["output"])
                if n == 9:
                    self.assertIn("Stored reviews: 3",run.json()["output"])

    def test_final_python_preserves_progress(self):
        self.post("availability", {"hours":4})
        old,new = "1/5.16.1","1/5.16.9"
        self.post("section", {"id":old,"action":"complete"})
        self.post("section", {"id":old,"action":"note","text":"Previous final project notes"})
        self.post("section", {"id":new,"action":"open"})
        self.post("section", {"id":new,"action":"practice","text":"180 hours saved; 96 fewer errors"})
        self.assertEqual(self.post("section-quiz", {"id":"lesson:"+new,"answers":[q[2] for q in TEACHING[new]["quiz"]]}).json(),{"score":5,"total":5})
        state = TestClient(create_app(self.db)).get("/api/section-state").json()
        self.assertIn(old,state["completed"])
        self.assertNotIn(new,state["completed"])
        self.assertEqual(state["notes"][old],"Previous final project notes")
        self.assertEqual(state["lesson_work"][new],"180 hours saved; 96 fewer errors")
        self.assertEqual(state["attempts"]["lesson:"+new][0]["score"],5)
        self.assertEqual(state["cursor"],new)

    def test_function_contracts_all_five(self):
        ids = [f"2/1.{n}" for n in range(1,6)]
        self.assertEqual([s["id"] for s in COURSE["days"][1]["modules"][0]["sections"]],ids)
        ordered = list(SECTIONS)
        self.assertEqual(ordered[ordered.index(ids[0])-1],"1/5.16.9")
        self.assertEqual(ordered[ordered.index(ids[-1])+1],"2/2.1")
        prompts = set()
        for n,sid in enumerate(ids,1):
            with self.subTest(sid=sid):
                section = SECTIONS[sid]
                content = self.client.get("/api/section-lesson/"+sid).json()
                self.assertEqual(content["quiz_source"],"authored")
                self.assertEqual(content["lab"],f"fc-{n}")
                self.assertEqual(len(content["quiz"]),5)
                self.assertGreaterEqual(len(content["blocks"]),5)
                self.assertGreaterEqual(len(content["interviews"]),4)
                self.assertGreaterEqual(len(content["assignment"]),4)
                self.assertNotIn("unit",section)  # The whole existing module is one reader group.
                for question in content["quiz"]:
                    self.assertNotIn(question[0],prompts)
                    prompts.add(question[0])
                source = (Path(__file__).resolve().parents[1]/"labs"/"function_contracts"/f"lesson_{n}.py").read_text()
                self.assertEqual(source,section["code"])
                run = self.post("run",{"language":"python","code":source,"trusted":True})
                self.assertEqual(run.status_code,200)
                self.assertTrue(run.json()["ok"],run.json())
                self.assertEqual(run.json()["output"].strip(),content["expected_code_output"])
        self.assertEqual(len(prompts),25)

    def test_function_contracts_preserves_progress(self):
        old,new = "2/1.1","2/1.5"
        self.assertEqual(self.post("section",{"id":old,"action":"complete"}).status_code,409)
        self.assertEqual(self.post("section-quiz",{"id":"lesson:"+old,"answers":[0]*5}).status_code,409)
        self.post("availability",{"hours":2})
        self.post("section",{"id":old,"action":"complete"})
        self.post("section",{"id":old,"action":"note","text":"Existing function notes"})
        self.post("section-quiz",{"id":"lesson:"+old,"answers":[q[2] for q in TEACHING[old]["quiz"]]})
        self.post("section",{"id":new,"action":"open"})
        self.post("section",{"id":new,"action":"practice","text":"A and B are independent; counters are not durable."})
        result=self.post("section-quiz",{"id":"lesson:"+new,"answers":[q[2] for q in TEACHING[new]["quiz"]]})
        self.assertEqual(result.json(),{"score":5,"total":5})
        state=TestClient(create_app(self.db)).get("/api/section-state").json()
        self.assertIn(old,state["completed"])
        self.assertNotIn(new,state["completed"])
        self.assertEqual(state["notes"][old],"Existing function notes")
        self.assertEqual(state["lesson_work"][new],"A and B are independent; counters are not durable.")
        self.assertEqual(state["attempts"]["lesson:"+old][0]["score"],5)
        self.assertEqual(state["attempts"]["lesson:"+new][0]["score"],5)
        self.assertEqual(state["cursor"],new)

    def test_oop_classes_all_four(self):
        ids=[f"2/2.{n}" for n in range(1,5)]
        self.assertEqual([s["id"] for s in COURSE["days"][1]["modules"][1]["sections"]],ids)
        ordered=list(SECTIONS)
        self.assertEqual(ordered[ordered.index(ids[0])-1],"2/1.5")
        self.assertEqual(ordered[ordered.index(ids[-1])+1],"2/3.1")
        prompts=set()
        for n,sid in enumerate(ids,1):
            with self.subTest(sid=sid):
                section=SECTIONS[sid]
                content=self.client.get("/api/section-lesson/"+sid).json()
                self.assertEqual(content["quiz_source"],"authored")
                self.assertEqual(content["lab"],f"oc-{n}")
                self.assertEqual(len(content["quiz"]),5)
                self.assertGreaterEqual(len(content["blocks"]),5)
                self.assertGreaterEqual(len(content["interviews"]),4)
                self.assertGreaterEqual(len(content["assignment"]),4)
                self.assertNotIn("unit",section)
                for question in content["quiz"]:
                    self.assertNotIn(question[0],prompts)
                    prompts.add(question[0])
                source=(Path(__file__).resolve().parents[1]/"labs"/"oop_classes"/f"lesson_{n}.py").read_text()
                self.assertEqual(source,section["code"])
                result=self.post("run",{"language":"python","code":source,"trusted":True})
                self.assertEqual(result.status_code,200)
                self.assertTrue(result.json()["ok"],result.json())
                self.assertEqual(result.json()["output"].strip(),content["expected_code_output"])
        self.assertEqual(len(prompts),20)

    def test_oop_classes_preserves_progress(self):
        old,new="2/2.1","2/2.4"
        self.assertEqual(self.post("section",{"id":old,"action":"complete"}).status_code,409)
        self.assertEqual(self.post("section-quiz",{"id":"lesson:"+old,"answers":[0]*5}).status_code,409)
        self.post("availability",{"hours":2})
        self.post("section",{"id":old,"action":"complete"})
        self.post("section",{"id":old,"action":"note","text":"Existing OOP notes"})
        self.post("section-quiz",{"id":"lesson:"+old,"answers":[q[2] for q in TEACHING[old]["quiz"]]})
        self.post("section",{"id":new,"action":"open"})
        text="Properties validate normal access; they are not authorization."
        self.post("section",{"id":new,"action":"practice","text":text})
        result=self.post("section-quiz",{"id":"lesson:"+new,"answers":[q[2] for q in TEACHING[new]["quiz"]]})
        self.assertEqual(result.json(),{"score":5,"total":5})
        state=TestClient(create_app(self.db)).get("/api/section-state").json()
        self.assertIn(old,state["completed"])
        self.assertNotIn(new,state["completed"])
        self.assertEqual(state["notes"][old],"Existing OOP notes")
        self.assertEqual(state["reviews"][old]["stage"],0)
        self.assertEqual(state["lesson_work"][new],text)
        self.assertEqual(state["attempts"]["lesson:"+old][0]["score"],5)
        self.assertEqual(state["attempts"]["lesson:"+new][0]["score"],5)
        self.assertEqual(state["cursor"],new)

    def test_oop_pillars_all_six(self):
        ids=[f"2/3.{n}" for n in range(1,7)]
        self.assertEqual([s["id"] for s in COURSE["days"][1]["modules"][2]["sections"]],ids)
        ordered=list(SECTIONS)
        self.assertEqual(ordered[ordered.index(ids[0])-1],"2/2.4")
        self.assertEqual(ordered[ordered.index(ids[-1])+1],"2/4.1")
        prompts=set()
        for n,sid in enumerate(ids,1):
            with self.subTest(sid=sid):
                section=SECTIONS[sid]
                content=self.client.get("/api/section-lesson/"+sid).json()
                self.assertEqual(content["quiz_source"],"authored")
                self.assertEqual(content["lab"],f"op-{n}")
                self.assertEqual(len(content["quiz"]),5)
                self.assertGreaterEqual(len(content["blocks"]),5)
                self.assertGreaterEqual(len(content["interviews"]),4)
                self.assertGreaterEqual(len(content["assignment"]),4)
                self.assertNotIn("unit",section)
                for question in content["quiz"]:
                    self.assertNotIn(question[0],prompts)
                    prompts.add(question[0])
                source=(Path(__file__).resolve().parents[1]/"labs"/"oop_pillars"/f"lesson_{n}.py").read_text()
                self.assertEqual(source,section["code"])
                result=self.post("run",{"language":"python","code":source,"trusted":True})
                self.assertEqual(result.status_code,200)
                self.assertTrue(result.json()["ok"],result.json())
                self.assertEqual(result.json()["output"].strip(),content["expected_code_output"])
        self.assertEqual(len(prompts),30)

    def test_oop_pillars_preserves_progress(self):
        old,new="2/3.1","2/3.6"
        self.assertEqual(self.post("section",{"id":old,"action":"complete"}).status_code,409)
        self.assertEqual(self.post("section-quiz",{"id":"lesson:"+old,"answers":[0]*5}).status_code,409)
        self.post("availability",{"hours":2})
        self.post("section",{"id":old,"action":"complete"})
        self.post("section",{"id":old,"action":"note","text":"Existing pillars notes"})
        self.post("section-quiz",{"id":"lesson:"+old,"answers":[q[2] for q in TEACHING[old]["quiz"]]})
        self.post("section",{"id":new,"action":"open"})
        text="Repository contract is upsert and missing returns None."
        self.post("section",{"id":new,"action":"practice","text":text})
        result=self.post("section-quiz",{"id":"lesson:"+new,"answers":[q[2] for q in TEACHING[new]["quiz"]]})
        self.assertEqual(result.json(),{"score":5,"total":5})
        state=TestClient(create_app(self.db)).get("/api/section-state").json()
        self.assertIn(old,state["completed"])
        self.assertNotIn(new,state["completed"])
        self.assertEqual(state["notes"][old],"Existing pillars notes")
        self.assertEqual(state["reviews"][old]["stage"],0)
        self.assertEqual(state["lesson_work"][new],text)
        self.assertEqual(state["attempts"]["lesson:"+old][0]["score"],5)
        self.assertEqual(state["attempts"]["lesson:"+new][0]["score"],5)
        self.assertEqual(state["cursor"],new)

    def test_data_contracts_all_five(self):
        ids=[f"2/4.{n}" for n in range(1,6)]
        self.assertEqual([s["id"] for s in COURSE["days"][1]["modules"][3]["sections"]],ids)
        ordered=list(SECTIONS)
        self.assertEqual(ordered[ordered.index(ids[0])-1],"2/3.6")
        self.assertEqual(ordered[ordered.index(ids[-1])+1],"2/5.1")
        prompts=set()
        for n,sid in enumerate(ids,1):
            with self.subTest(sid=sid):
                section=SECTIONS[sid]
                content=self.client.get("/api/section-lesson/"+sid).json()
                self.assertEqual(content["quiz_source"],"authored")
                self.assertEqual(content["lab"],f"dc-{n}")
                self.assertEqual(len(content["quiz"]),5)
                self.assertGreaterEqual(len(content["blocks"]),5)
                self.assertGreaterEqual(len(content["interviews"]),4)
                self.assertGreaterEqual(len(content["assignment"]),4)
                self.assertNotIn("unit",section)
                for question in content["quiz"]:
                    self.assertNotIn(question[0],prompts)
                    prompts.add(question[0])
                source=(Path(__file__).resolve().parents[1]/"labs"/"data_contracts"/f"lesson_{n}.py").read_text()
                self.assertEqual(source,section["code"])
                result=self.post("run",{"language":"python","code":source,"trusted":True})
                self.assertEqual(result.status_code,200)
                self.assertTrue(result.json()["ok"],result.json())
                self.assertEqual(result.json()["output"].strip(),content["expected_code_output"])
        self.assertEqual(len(prompts),25)

    def test_data_contracts_preserves_progress(self):
        old,new="2/4.1","2/4.5"
        self.assertEqual(self.post("section",{"id":old,"action":"complete"}).status_code,409)
        self.assertEqual(self.post("section-quiz",{"id":"lesson:"+old,"answers":[0]*5}).status_code,409)
        self.post("availability",{"hours":2})
        self.post("section",{"id":old,"action":"complete"})
        self.post("section",{"id":old,"action":"note","text":"Existing data contract notes"})
        self.post("section-quiz",{"id":"lesson:"+old,"answers":[q[2] for q in TEACHING[old]["quiz"]]})
        self.post("section",{"id":new,"action":"open"})
        text="Strict schema does not establish customer authority or factual truth."
        self.post("section",{"id":new,"action":"practice","text":text})
        result=self.post("section-quiz",{"id":"lesson:"+new,"answers":[q[2] for q in TEACHING[new]["quiz"]]})
        self.assertEqual(result.json(),{"score":5,"total":5})
        state=TestClient(create_app(self.db)).get("/api/section-state").json()
        self.assertIn(old,state["completed"])
        self.assertNotIn(new,state["completed"])
        self.assertEqual(state["notes"][old],"Existing data contract notes")
        self.assertEqual(state["reviews"][old]["stage"],0)
        self.assertEqual(state["lesson_work"][new],text)
        self.assertEqual(state["attempts"]["lesson:"+old][0]["score"],5)
        self.assertEqual(state["attempts"]["lesson:"+new][0]["score"],5)
        self.assertEqual(state["cursor"],new)

    def test_clean_pipeline_all_eight(self):
        ids=[f"2/5.{n}" for n in range(1,9)]
        self.assertEqual([s["id"] for s in COURSE["days"][1]["modules"][4]["sections"]],ids)
        ordered=list(SECTIONS)
        self.assertEqual(ordered[ordered.index(ids[0])-1],"2/4.5")
        self.assertEqual(ordered[ordered.index(ids[-1])+1],"3/1.1")
        prompts=set()
        for n,sid in enumerate(ids,1):
            with self.subTest(sid=sid):
                section=SECTIONS[sid]
                content=self.client.get("/api/section-lesson/"+sid).json()
                self.assertEqual(content["quiz_source"],"authored")
                self.assertEqual(content["lab"],f"cp-{n}")
                self.assertEqual(len(content["quiz"]),5)
                self.assertGreaterEqual(len(content["blocks"]),5)
                self.assertGreaterEqual(len(content["interviews"]),4)
                self.assertGreaterEqual(len(content["assignment"]),4)
                self.assertNotIn("unit",section)
                for question in content["quiz"]:
                    self.assertNotIn(question[0],prompts)
                    prompts.add(question[0])
                source=(Path(__file__).resolve().parents[1]/"labs"/"clean_pipeline"/f"lesson_{n}.py").read_text()
                self.assertEqual(source,section["code"])
                result=self.post("run",{"language":"python","code":source,"trusted":True})
                self.assertEqual(result.status_code,200)
                self.assertTrue(result.json()["ok"],result.json())
                self.assertEqual(result.json()["output"].strip(),content["expected_code_output"])
        self.assertEqual(len(prompts),40)

    def test_clean_pipeline_preserves_progress(self):
        old,new="2/5.1","2/5.8"
        self.assertEqual(self.post("section",{"id":old,"action":"complete"}).status_code,409)
        self.assertEqual(self.post("section-quiz",{"id":"lesson:"+old,"answers":[0]*5}).status_code,409)
        self.post("availability",{"hours":2})
        self.post("section",{"id":old,"action":"complete"})
        self.post("section",{"id":old,"action":"note","text":"Existing pipeline notes"})
        self.post("section-quiz",{"id":"lesson:"+old,"answers":[q[2] for q in TEACHING[old]["quiz"]]})
        self.post("section",{"id":new,"action":"open"})
        text="Sequential replay is not concurrent exactly-once processing."
        self.post("section",{"id":new,"action":"practice","text":text})
        result=self.post("section-quiz",{"id":"lesson:"+new,"answers":[q[2] for q in TEACHING[new]["quiz"]]})
        self.assertEqual(result.json(),{"score":5,"total":5})
        state=TestClient(create_app(self.db)).get("/api/section-state").json()
        self.assertIn(old,state["completed"])
        self.assertNotIn(new,state["completed"])
        self.assertEqual(state["notes"][old],"Existing pipeline notes")
        self.assertEqual(state["reviews"][old]["stage"],0)
        self.assertEqual(state["lesson_work"][new],text)
        self.assertEqual(state["attempts"]["lesson:"+old][0]["score"],5)
        self.assertEqual(state["attempts"]["lesson:"+new][0]["score"],5)
        self.assertEqual(state["cursor"],new)

    def test_exception_flow_all_four(self):
        ids=[f"3/1.{n}" for n in range(1,5)]
        self.assertEqual([s["id"] for s in COURSE["days"][2]["modules"][0]["sections"]],ids)
        self.assertEqual([SECTIONS[sid]["title"] for sid in ids],[
            "Exceptions and control flow", "Try, except, else and finally",
            "Exception propagation and context managers", "Exception chaining and error taxonomy"
        ])
        order=list(SECTIONS)
        self.assertEqual(order[order.index(ids[0])-1],"2/5.8")
        self.assertEqual(order[order.index(ids[-1])+1],"3/2.1")
        prompts=set()
        for n,sid in enumerate(ids,1):
            with self.subTest(sid=sid):
                section=SECTIONS[sid]
                content=self.client.get("/api/section-lesson/"+sid).json()
                self.assertEqual(content["quiz_source"],"authored")
                self.assertEqual(content["lab"],f"ef-{n}")
                self.assertEqual(len(content["quiz"]),5)
                self.assertGreaterEqual(len(content["blocks"]),5)
                self.assertGreaterEqual(len(content["interviews"]),4)
                self.assertGreaterEqual(len(content["assignment"]),4)
                for question in content["quiz"]:
                    self.assertNotIn(question[0],prompts)
                    prompts.add(question[0])
                source=(Path(__file__).resolve().parents[1]/"labs"/"exception_flow"/f"lesson_{n}.py").read_text()
                self.assertEqual(source,section["code"])
                result=self.post("run",{"language":"python","code":source,"trusted":True})
                self.assertEqual(result.status_code,200)
                self.assertTrue(result.json()["ok"],result.json())
                self.assertEqual(result.json()["output"].strip(),content["expected_code_output"])
        self.assertEqual(len(prompts),20)

    def test_exception_flow_preserves_progress(self):
        old,new="3/1.1","3/1.4"
        self.assertEqual(self.post("section",{"id":old,"action":"complete"}).status_code,409)
        self.assertEqual(self.post("section-quiz",{"id":"lesson:"+old,"answers":[0]*5}).status_code,409)
        self.post("availability",{"hours":2})
        self.post("section",{"id":old,"action":"complete"})
        self.post("section",{"id":old,"action":"note","text":"Existing exception notes"})
        self.post("section-quiz",{"id":"lesson:"+old,"answers":[q[2] for q in TEACHING[old]["quiz"]]})
        self.post("section",{"id":new,"action":"open"})
        text="Use chained exceptions to preserve the cause; expose safe messages."
        self.post("section",{"id":new,"action":"practice","text":text})
        result=self.post("section-quiz",{"id":"lesson:"+new,"answers":[q[2] for q in TEACHING[new]["quiz"]]})
        self.assertEqual(result.json(),{"score":5,"total":5})
        state=TestClient(create_app(self.db)).get("/api/section-state").json()
        self.assertIn(old,state["completed"])
        self.assertNotIn(new,state["completed"])
        self.assertEqual(state["notes"][old],"Existing exception notes")
        self.assertEqual(state["reviews"][old]["stage"],0)
        self.assertEqual(state["lesson_work"][new],text)
        self.assertEqual(state["attempts"]["lesson:"+old][0]["score"],5)
        self.assertEqual(state["attempts"]["lesson:"+new][0]["score"],5)
        self.assertEqual(state["cursor"],new)

    def test_validation_logging_all_three(self):
        ids=[f"3/2.{n}" for n in range(1,4)]
        self.assertEqual([s["id"] for s in COURSE["days"][2]["modules"][1]["sections"]],ids)
        self.assertEqual([SECTIONS[sid]["title"] for sid in ids],[
            "Custom errors, logs and validation", "Domain exceptions and validation boundaries",
            "Structured logging and debugging context"
        ])
        order=list(SECTIONS)
        self.assertEqual(order[order.index(ids[0])-1],"3/1.4")
        self.assertEqual(order[order.index(ids[-1])+1],"3/3.1")
        prompts=set()
        for n,sid in enumerate(ids,1):
            with self.subTest(sid=sid):
                section=SECTIONS[sid]
                content=self.client.get("/api/section-lesson/"+sid).json()
                self.assertEqual(content["quiz_source"],"authored")
                self.assertEqual(content["lab"],f"vl-{n}")
                self.assertEqual(len(content["quiz"]),5)
                self.assertGreaterEqual(len(content["blocks"]),5)
                self.assertGreaterEqual(len(content["interviews"]),4)
                self.assertGreaterEqual(len(content["assignment"]),4)
                for question in content["quiz"]:
                    self.assertNotIn(question[0],prompts)
                    prompts.add(question[0])
                source=(Path(__file__).resolve().parents[1]/"labs"/"validation_logging"/f"lesson_{n}.py").read_text()
                self.assertEqual(source,section["code"])
                result=self.post("run",{"language":"python","code":source,"trusted":True})
                self.assertEqual(result.status_code,200)
                self.assertTrue(result.json()["ok"],result.json())
                self.assertEqual(result.json()["output"].strip(),content["expected_code_output"])
        self.assertEqual(len(prompts),15)

    def test_validation_logging_preserves_progress(self):
        old,new="3/2.1","3/2.3"
        self.assertEqual(self.post("section",{"id":old,"action":"complete"}).status_code,409)
        self.assertEqual(self.post("section-quiz",{"id":"lesson:"+old,"answers":[0]*5}).status_code,409)
        self.post("availability",{"hours":2})
        self.post("section",{"id":old,"action":"complete"})
        self.post("section",{"id":old,"action":"note","text":"Existing validation notes"})
        self.post("section-quiz",{"id":"lesson:"+old,"answers":[q[2] for q in TEACHING[old]["quiz"]]})
        self.post("section",{"id":new,"action":"open"})
        text="Use stable event and error codes; do not log private data."
        self.post("section",{"id":new,"action":"practice","text":text})
        result=self.post("section-quiz",{"id":"lesson:"+new,"answers":[q[2] for q in TEACHING[new]["quiz"]]})
        self.assertEqual(result.json(),{"score":5,"total":5})
        state=TestClient(create_app(self.db)).get("/api/section-state").json()
        self.assertIn(old,state["completed"])
        self.assertNotIn(new,state["completed"])
        self.assertEqual(state["notes"][old],"Existing validation notes")
        self.assertEqual(state["reviews"][old]["stage"],0)
        self.assertEqual(state["lesson_work"][new],text)
        self.assertEqual(state["attempts"]["lesson:"+old][0]["score"],5)
        self.assertEqual(state["attempts"]["lesson:"+new][0]["score"],5)
        self.assertEqual(state["cursor"],new)

    def test_concurrent_workflows_all_six(self):
        ids=[f"3/3.{n}" for n in range(1,7)]
        self.assertEqual([s["id"] for s in COURSE["days"][2]["modules"][2]["sections"]],ids)
        self.assertEqual([SECTIONS[sid]["title"] for sid in ids],[
            "Async, concurrency and parallelism", "Coroutines and the event loop",
            "Concurrency limits and CPU offloading", "Tasks, gather and TaskGroup",
            "Cancellation, deadlines and resource cleanup", "Thread pool versus process pool"
        ])
        order=list(SECTIONS)
        self.assertEqual(order[order.index(ids[0])-1],"3/2.3")
        self.assertEqual(order[order.index(ids[-1])+1],"3/4.1")
        prompts=set()
        for n,sid in enumerate(ids,1):
            with self.subTest(sid=sid):
                section=SECTIONS[sid]
                content=self.client.get("/api/section-lesson/"+sid).json()
                self.assertEqual(content["quiz_source"],"authored")
                self.assertEqual(content["lab"],f"cw-{n}")
                self.assertEqual(len(content["quiz"]),5)
                self.assertGreaterEqual(len(content["blocks"]),5)
                self.assertGreaterEqual(len(content["interviews"]),4)
                self.assertGreaterEqual(len(content["assignment"]),4)
                for question in content["quiz"]:
                    self.assertNotIn(question[0],prompts)
                    prompts.add(question[0])
                source=(Path(__file__).resolve().parents[1]/"labs"/"concurrent_workflows"/f"lesson_{n}.py").read_text()
                self.assertEqual(source,section["code"])
                result=self.post("run",{"language":"python","code":source,"trusted":True})
                self.assertEqual(result.status_code,200)
                self.assertTrue(result.json()["ok"],result.json())
                self.assertEqual(result.json()["output"].strip(),content["expected_code_output"])
        self.assertEqual(len(prompts),30)

    def test_concurrent_workflows_preserves_progress(self):
        old,new="3/3.1","3/3.6"
        self.assertEqual(self.post("section",{"id":old,"action":"complete"}).status_code,409)
        self.assertEqual(self.post("section-quiz",{"id":"lesson:"+old,"answers":[0]*5}).status_code,409)
        self.post("availability",{"hours":2})
        self.post("section",{"id":old,"action":"complete"})
        self.post("section",{"id":old,"action":"note","text":"Existing concurrency notes"})
        self.post("section-quiz",{"id":"lesson:"+old,"answers":[q[2] for q in TEACHING[old]["quiz"]]})
        self.post("section",{"id":new,"action":"open"})
        text="Bound work and propagate cancellation; measure worker overhead."
        self.post("section",{"id":new,"action":"practice","text":text})
        result=self.post("section-quiz",{"id":"lesson:"+new,"answers":[q[2] for q in TEACHING[new]["quiz"]]})
        self.assertEqual(result.json(),{"score":5,"total":5})
        state=TestClient(create_app(self.db)).get("/api/section-state").json()
        self.assertIn(old,state["completed"])
        self.assertNotIn(new,state["completed"])
        self.assertEqual(state["notes"][old],"Existing concurrency notes")
        self.assertEqual(state["reviews"][old]["stage"],0)
        self.assertEqual(state["lesson_work"][new],text)
        self.assertEqual(state["attempts"]["lesson:"+old][0]["score"],5)
        self.assertEqual(state["attempts"]["lesson:"+new][0]["score"],5)
        self.assertEqual(state["cursor"],new)

    def test_reliable_operations_all_five(self):
        ids=[f"3/4.{n}" for n in range(1,6)]
        self.assertEqual([s["id"] for s in COURSE["days"][2]["modules"][3]["sections"]],ids)
        self.assertEqual([SECTIONS[sid]["title"] for sid in ids],[
            "Retry, timeout and idempotency", "Timeouts, backoff and retry policy",
            "Idempotency and duplicate side effects",
            "Exponential backoff calculation and retry budgets",
            "Atomic idempotency reservations and request hashes"
        ])
        order=list(SECTIONS)
        self.assertEqual(order[order.index(ids[0])-1],"3/3.6")
        self.assertEqual(order[order.index(ids[-1])+1],"3/5.1")
        prompts=set()
        for n,sid in enumerate(ids,1):
            with self.subTest(sid=sid):
                section=SECTIONS[sid]
                content=self.client.get("/api/section-lesson/"+sid).json()
                self.assertEqual(content["quiz_source"],"authored")
                self.assertEqual(content["lab"],f"ro-{n}")
                self.assertEqual(len(content["quiz"]),5)
                self.assertGreaterEqual(len(content["blocks"]),5)
                self.assertGreaterEqual(len(content["interviews"]),4)
                self.assertGreaterEqual(len(content["assignment"]),4)
                for question in content["quiz"]:
                    self.assertNotIn(question[0],prompts)
                    prompts.add(question[0])
                source=(Path(__file__).resolve().parents[1]/"labs"/"reliable_operations"/f"lesson_{n}.py").read_text()
                self.assertEqual(source,section["code"])
                result=self.post("run",{"language":"python","code":source,"trusted":True})
                self.assertEqual(result.status_code,200)
                self.assertTrue(result.json()["ok"],result.json())
                self.assertEqual(result.json()["output"].strip(),content["expected_code_output"])
        self.assertEqual(len(prompts),25)

    def test_reliable_operations_preserves_progress(self):
        old,new="3/4.1","3/4.5"
        self.assertEqual(self.post("section",{"id":old,"action":"complete"}).status_code,409)
        self.assertEqual(self.post("section-quiz",{"id":"lesson:"+old,"answers":[0]*5}).status_code,409)
        self.post("availability",{"hours":2})
        self.post("section",{"id":old,"action":"complete"})
        self.post("section",{"id":old,"action":"note","text":"Existing retry notes"})
        self.post("section-quiz",{"id":"lesson:"+old,"answers":[q[2] for q in TEACHING[old]["quiz"]]})
        self.post("section",{"id":new,"action":"open"})
        text="Reserve atomically and reconcile ambiguous outcomes."
        self.post("section",{"id":new,"action":"practice","text":text})
        result=self.post("section-quiz",{"id":"lesson:"+new,"answers":[q[2] for q in TEACHING[new]["quiz"]]})
        self.assertEqual(result.json(),{"score":5,"total":5})
        state=TestClient(create_app(self.db)).get("/api/section-state").json()
        self.assertIn(old,state["completed"])
        self.assertNotIn(new,state["completed"])
        self.assertEqual(state["notes"][old],"Existing retry notes")
        self.assertEqual(state["reviews"][old]["stage"],0)
        self.assertEqual(state["lesson_work"][new],text)
        self.assertEqual(state["attempts"]["lesson:"+old][0]["score"],5)
        self.assertEqual(state["attempts"]["lesson:"+new][0]["score"],5)
        self.assertEqual(state["cursor"],new)

    def test_testing_reliability_all_five(self):
        ids=[f"3/5.{n}" for n in range(1,6)]
        self.assertEqual([s["id"] for s in COURSE["days"][2]["modules"][4]["sections"]],ids)
        self.assertEqual([SECTIONS[sid]["title"] for sid in ids],[
            "Testing: unit, integration and regression", "Unit tests and mocking dependencies",
            "Integration tests, fixtures and regressions",
            "Pytest fixtures, parametrization and isolation",
            "Testing failure paths and assertions on side effects"
        ])
        order=list(SECTIONS)
        self.assertEqual(order[order.index(ids[0])-1],"3/4.5")
        self.assertEqual(order[order.index(ids[-1])+1],"4/1.1")
        prompts=set()
        for n,sid in enumerate(ids,1):
            with self.subTest(sid=sid):
                section=SECTIONS[sid]
                content=self.client.get("/api/section-lesson/"+sid).json()
                self.assertEqual(content["quiz_source"],"authored")
                self.assertEqual(content["lab"],f"tr-{n}")
                self.assertEqual(len(content["quiz"]),5)
                self.assertGreaterEqual(len(content["blocks"]),5)
                self.assertGreaterEqual(len(content["interviews"]),4)
                self.assertGreaterEqual(len(content["assignment"]),4)
                for question in content["quiz"]:
                    self.assertNotIn(question[0],prompts)
                    prompts.add(question[0])
                source=(Path(__file__).resolve().parents[1]/"labs"/"testing_reliability"/f"lesson_{n}.py").read_text()
                self.assertEqual(source,section["code"])
                result=self.post("run",{"language":"python","code":source,"trusted":True})
                self.assertEqual(result.status_code,200)
                self.assertTrue(result.json()["ok"],result.json())
                self.assertEqual(result.json()["output"].strip(),content["expected_code_output"])
        self.assertEqual(len(prompts),25)

    def test_testing_reliability_preserves_progress(self):
        old,new="3/5.1","3/5.5"
        self.assertEqual(self.post("section",{"id":old,"action":"complete"}).status_code,409)
        self.assertEqual(self.post("section-quiz",{"id":"lesson:"+old,"answers":[0]*5}).status_code,409)
        self.post("availability",{"hours":2})
        self.post("section",{"id":old,"action":"complete"})
        self.post("section",{"id":old,"action":"note","text":"Existing testing notes"})
        self.post("section-quiz",{"id":"lesson:"+old,"answers":[q[2] for q in TEACHING[old]["quiz"]]})
        self.post("section",{"id":new,"action":"open"})
        text="Assert return values and absence of forbidden side effects."
        self.post("section",{"id":new,"action":"practice","text":text})
        result=self.post("section-quiz",{"id":"lesson:"+new,"answers":[q[2] for q in TEACHING[new]["quiz"]]})
        self.assertEqual(result.json(),{"score":5,"total":5})
        state=TestClient(create_app(self.db)).get("/api/section-state").json()
        self.assertIn(old,state["completed"])
        self.assertNotIn(new,state["completed"])
        self.assertEqual(state["notes"][old],"Existing testing notes")
        self.assertEqual(state["reviews"][old]["stage"],0)
        self.assertEqual(state["lesson_work"][new],text)
        self.assertEqual(state["attempts"]["lesson:"+old][0]["score"],5)
        self.assertEqual(state["attempts"]["lesson:"+new][0]["score"],5)
        self.assertEqual(state["cursor"],new)

    def test_http_contracts_all_four(self):
        ids=[f"4/1.{n}" for n in range(1,5)]
        self.assertEqual([s["id"] for s in COURSE["days"][3]["modules"][0]["sections"]],ids)
        self.assertEqual([SECTIONS[sid]["title"] for sid in ids],[
            "HTTP, REST and API contracts", "HTTP methods, status codes and REST resources",
            "Headers, JSON contracts and API versioning",
            "Idempotent HTTP semantics and conditional requests"
        ])
        order=list(SECTIONS)
        self.assertEqual(order[order.index(ids[0])-1],"3/5.5")
        self.assertEqual(order[order.index(ids[-1])+1],"4/2.1")
        prompts=set()
        for n,sid in enumerate(ids,1):
            with self.subTest(sid=sid):
                section=SECTIONS[sid]
                content=self.client.get("/api/section-lesson/"+sid).json()
                self.assertEqual(content["quiz_source"],"authored")
                self.assertEqual(content["lab"],f"hc-{n}")
                self.assertEqual(len(content["quiz"]),5)
                self.assertGreaterEqual(len(content["blocks"]),5)
                self.assertGreaterEqual(len(content["interviews"]),4)
                self.assertGreaterEqual(len(content["assignment"]),4)
                for question in content["quiz"]:
                    self.assertNotIn(question[0],prompts)
                    prompts.add(question[0])
                source=(Path(__file__).resolve().parents[1]/"labs"/"http_contracts"/f"lesson_{n}.py").read_text()
                self.assertEqual(source,section["code"])
                result=self.post("run",{"language":"python","code":source,"trusted":True})
                self.assertEqual(result.status_code,200)
                self.assertTrue(result.json()["ok"],result.json())
                self.assertEqual(result.json()["output"].strip(),content["expected_code_output"])
        self.assertEqual(len(prompts),20)

    def test_http_contracts_preserves_progress(self):
        old,new="4/1.1","4/1.4"
        self.assertEqual(self.post("section",{"id":old,"action":"complete"}).status_code,409)
        self.assertEqual(self.post("section-quiz",{"id":"lesson:"+old,"answers":[0]*5}).status_code,409)
        self.post("availability",{"hours":2})
        self.post("section",{"id":old,"action":"complete"})
        self.post("section",{"id":old,"action":"note","text":"Existing HTTP notes"})
        self.post("section-quiz",{"id":"lesson:"+old,"answers":[q[2] for q in TEACHING[old]["quiz"]]})
        self.post("section",{"id":new,"action":"open"})
        text="Verify status, media type, schema and conditional validators."
        self.post("section",{"id":new,"action":"practice","text":text})
        result=self.post("section-quiz",{"id":"lesson:"+new,"answers":[q[2] for q in TEACHING[new]["quiz"]]})
        self.assertEqual(result.json(),{"score":5,"total":5})
        state=TestClient(create_app(self.db)).get("/api/section-state").json()
        self.assertIn(old,state["completed"])
        self.assertNotIn(new,state["completed"])
        self.assertEqual(state["notes"][old],"Existing HTTP notes")
        self.assertEqual(state["reviews"][old]["stage"],0)
        self.assertEqual(state["lesson_work"][new],text)
        self.assertEqual(state["attempts"]["lesson:"+old][0]["score"],5)
        self.assertEqual(state["attempts"]["lesson:"+new][0]["score"],5)
        self.assertEqual(state["cursor"],new)

    def test_future_code_examples(self):
        import subprocess,sys
        examples = [s['code'] for s in SECTIONS.values() if not s['id'].startswith('1/') and 'code' in s]
        self.assertEqual(len(examples),68)
        for code in examples:
            with self.subTest(code=code[:50]):
                result=subprocess.run([sys.executable,'-c',code],capture_output=True,text=True,timeout=5)
                self.assertEqual(result.returncode,0,result.stderr)
    def test_future_subsections_preserve_prior_state(self):
        self.post('availability',{'hours':2})
        old_id='2/1.1'
        new_id='2/1.5'
        self.post('section',{'id':old_id,'action':'complete'})
        self.post('section',{'id':old_id,'action':'note','text':'Original section note'})
        self.post('section',{'id':new_id,'action':'open'})
        state=TestClient(create_app(self.db)).get('/api/section-state').json()
        self.assertIn(old_id,state['completed'])
        self.assertNotIn(new_id,state['completed'])
        self.assertEqual(state['notes'][old_id],'Original section note')
        self.assertEqual(state['cursor'],new_id)
        self.assertEqual(self.post('section',{'id':new_id,'action':'complete'}).status_code,200)
    def test_history_import_no_fake_completion(self):
        r=self.post('section-import',{'cursor':'1/5.9.1','evidence':[['test','9/10','reported']], 'scheduled':[['2026-12-23','recall']]})
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.json()['cursor'],'1/5.9.1')
        self.assertEqual(r.json()['completed'],{})
        self.assertEqual(self.post('section-import',{'cursor':'bad','evidence':[],'scheduled':[]}).status_code,404)
    def test_quiz_and_practical(self):
        self.post('availability',{'hours':2})
        q=COURSE['quizzes'][0]
        r=self.post('section-quiz',{'id':q['id'],'answers':[s[2] for s in q['questions']]})
        self.assertEqual(r.json()['score'],len(q['questions']))
        self.assertEqual(self.post('section-quiz',{'id':q['id'],'answers':[999]}).status_code,422)
        self.assertEqual(self.post('section-practical',{'index':0,'text':'My solution'}).json()['practicals']['0'],'My solution')
    def test_review_due(self):
        import sqlite3,json
        id='1/2.8'
        self.post('availability',{'hours':2})
        self.post('section',{'id':id,'action':'complete'})
        with sqlite3.connect(self.db) as c:
            s=json.loads(c.execute('SELECT data FROM academy').fetchone()[0]);t=s['section_tutor'];t['completed'][id]='2026-01-01';t['reviews'][id]['due']='2026-01-02';c.execute('UPDATE academy SET data=?',(json.dumps(s),))
        r=self.post('section',{'id':id,'action':'review','remembered':True})
        self.assertEqual(r.status_code,200);self.assertEqual(r.json()['reviews'][id]['stage'],1)
