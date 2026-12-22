import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from backend.main import create_app
from backend.tutor_course import COURSE, SECTIONS

class SectionsTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.db=Path(self.tmp.name)/"test.sqlite3"
        self.client=TestClient(create_app(self.db))
    def tearDown(self): self.tmp.cleanup()
    def post(self,path,body): return self.client.post('/api/'+path,json=body)
    def test_curriculum(self):
        self.assertEqual(len(COURSE['days']),30)
        self.assertEqual(len(SECTIONS),233)
        self.assertTrue(all(s['check'][0] and s['check'][1] and s['tasks'] for s in SECTIONS.values()))
        self.assertTrue(all(len(s['detail']['diagram'])>=3 and len(s['detail']['walkthrough'])>=3 and s['detail']['mistake'] and s['detail']['practice_check'] for s in SECTIONS.values()))
        self.assertEqual(len({tuple(s['detail']['walkthrough']) for s in SECTIONS.values()}),233)
        self.assertEqual(len(COURSE['quizzes']),6)
        self.assertEqual(len(COURSE['practicals']),6)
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
