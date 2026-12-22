from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import timedelta,date
from unittest import TestCase,main
from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.main import create_app,today
from backend.curriculum import DAYS,PROJECTS

class AcademyTests(TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory()
        self.db=Path(self.tmp.name)/"test.sqlite3"
        self.client=TestClient(create_app(self.db))
    def tearDown(self):
        self.client.close()
        self.tmp.cleanup()
    def post(self,url,body=None):
        return self.client.post("/api/"+url,json=body or {})
    def state(self):
        return self.client.get("/api/state").json()
    def finish(self,day=1):
        self.assertEqual(self.post("availability",{"hours":8}).status_code,200)
        d=DAYS[day-1]
        for t in d["tasks"]: self.assertEqual(self.post("task",{"day":day,"task":t["id"],"checked":True}).status_code,200)
        self.assertEqual(self.post("quiz",{"day":day,"answers":[q["answer"] for q in d["quiz"]]}).json()["score"],100)
        self.assertEqual(self.post(f"complete/{day}").status_code,200)
    def test_course_complete(self):
        c=self.client.get("/api/course").json()
        self.assertEqual(len(c["days"]),30)
        self.assertEqual(sum(len(d["quiz"]) for d in c["days"]),90)
        self.assertEqual(sum(len(d["interview"]) for d in c["days"]),300)
        self.assertEqual(len(c["projects"]),4)
        for i,d in enumerate(c["days"],1):
            self.assertEqual(d["id"],i)
            self.assertEqual(sum(t["minutes"] for t in d["tasks"]),480)
            self.assertEqual(len(d["concepts"]),5)
            self.assertTrue(d["code"])
    def test_approval_and_progression(self):
        self.assertEqual(self.post("task",{"day":1,"task":"recall","checked":True}).status_code,409)
        self.post("availability",{"hours":0})
        self.assertEqual(self.post("quiz",{"day":1,"answers":[0,0,0]}).status_code,409)
        self.post("availability",{"hours":2})
        self.assertEqual(self.post("task",{"day":1,"task":"recall","checked":True}).status_code,200)
        self.assertEqual(self.post("task",{"day":2,"task":"recall","checked":True}).status_code,409)
        self.assertEqual(self.post("complete/1").status_code,409)
        self.assertEqual(self.state()["current"],1)
        self.finish()
        self.assertEqual(self.state()["current"],2)
        self.assertEqual(self.post("task",{"day":2,"task":"recall","checked":True}).status_code,409)
    def test_quiz_gate(self):
        self.post("availability",{"hours":8})
        for t in DAYS[0]["tasks"]: self.post("task",{"day":1,"task":t["id"],"checked":True})
        wrong=[(q["answer"]+1)%4 for q in DAYS[0]["quiz"]]
        self.assertEqual(self.post("quiz",{"day":1,"answers":wrong}).json()["score"],0)
        self.assertEqual(self.post("complete/1").status_code,409)
        self.assertEqual(self.post("quiz",{"day":1,"answers":[0]}).status_code,409)
    def test_persistence(self):
        self.finish()
        self.post("note",{"day":1,"text":"Persistent note"})
        self.post("project",{"project":1,"index":0,"checked":True})
        self.post("interview",{"day":1,"index":0,"answer":"Test","score":4})
        with TestClient(create_app(self.db)) as reopened:
            s=reopened.get("/api/state").json()
            self.assertEqual(s["current"],2)
            self.assertEqual(s["notes"]["1"],"Persistent note")
            self.assertTrue(s["projects"]["1"]["0"])
            self.assertEqual(s["interviews"]["1-0"]["score"],4)
    def test_review_intervals(self):
        self.finish()
        d0=date.fromisoformat(today())
        self.assertEqual(self.state()["reviews"]["1-0"]["due"],(d0+timedelta(days=1)).isoformat())
        self.assertEqual(self.post("review",{"id":"1-0","remembered":True}).status_code,409)
        for start,end in [(1,3),(3,7),(7,14),(14,30),(30,60)]:
            with patch("backend.main.today",return_value=(d0+timedelta(days=start)).isoformat()), patch("backend.main.datetime") as clock:
                from datetime import datetime as RealDate
                clock.now.return_value=RealDate.combine(d0+timedelta(days=start),RealDate.min.time())
                self.assertEqual(self.post("review",{"id":"1-0","remembered":True}).status_code,200)
                self.assertEqual(self.state()["reviews"]["1-0"]["due"],(d0+timedelta(days=end)).isoformat())
    def test_sql_and_python(self):
        self.assertIn("42",self.post("run",{"language":"sql","code":"SELECT 42;"}).json()["output"])
        self.assertFalse(self.post("run",{"language":"sql","code":"ATTACH DATABASE '/tmp/unsafe.db' AS x;"}).json()["ok"])
        self.assertEqual(self.post("run",{"language":"python","code":"print(42)"}).status_code,400)
        self.assertIn("42",self.post("run",{"language":"python","code":"print(6*7)","trusted":True}).json()["output"])
    def test_settings_and_ollama_fallback(self):
        self.assertEqual(self.post("settings",{"theme":"light","notifications":False,"model":"qwen2.5:1.5b"}).status_code,200)
        self.assertEqual(self.state()["settings"]["theme"],"light")
        with patch("backend.main.urllib.request.urlopen",side_effect=OSError("offline")):
            self.assertFalse(self.client.get("/api/ollama").json()["available"])
            r=self.post("tutor",{"day":1,"question":"Explain AI"}).json()
            self.assertEqual(r["source"],"Offline course notes")
            self.assertIn("machine learning",r["answer"].lower())
    def test_cross_origin(self):
        r=self.client.post("/api/availability",json={"hours":8},headers={"Origin":"https://evil.example"})
        self.assertEqual(r.status_code,403)
    def test_alternate_port_origin(self):
        for host in ("127.0.0.1","localhost"):
            authority=f"{host}:8001"
            headers={"Host":authority,"Origin":f"http://{authority}"}
            self.assertEqual(self.client.get("/api/course",headers=headers).status_code,200)
            self.assertEqual(self.client.post("/api/availability",json={"hours":2},headers=headers).status_code,200)
            headers["Origin"]=f"http://{host}:9999"
            self.assertEqual(self.client.post("/api/availability",json={"hours":0},headers=headers).status_code,403)
    def test_all_days(self):
        for day in range(1,31): self.finish(day)
        self.assertEqual(self.state()["current"],31)
        self.assertEqual(len(self.state()["completed"]),30)
        self.assertEqual(len(self.state()["reviews"]),90)
if __name__=="__main__":main()
