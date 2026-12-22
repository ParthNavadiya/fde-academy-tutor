import sqlite3
from pathlib import Path
from unittest import TestCase
from backend.curriculum import DAYS
from backend.main import create_app
from tempfile import TemporaryDirectory
from fastapi.testclient import TestClient
ROOT=Path(__file__).resolve().parents[1]
class ExampleTests(TestCase):
    def test_all_sql_drills(self):
        fixtures=(ROOT/'backend'/'fixtures.sql').read_text()
        for d in DAYS:
            with self.subTest(day=d['id']), sqlite3.connect(':memory:') as c:
                c.executescript(fixtures)
                c.executescript(d['drills'][2]['hint'])
    def test_drill_counts(self):
        kinds=[x['kind'] for d in DAYS for x in d['drills']]
        self.assertEqual(kinds.count('DSA'),60)
        self.assertEqual(kinds.count('SQL'),30)
    def test_static_app_and_fixture(self):
        with TemporaryDirectory() as temp,TestClient(create_app(Path(temp)/'smoke.sqlite3')) as c:
            # Production assets shipped in the archive; tests also work before rebuilding them.
            self.assertEqual(c.get('/api/health').json()['status'],'ok')
            result=c.get('/api/course').json()
            res=c.post('/api/run',json={'language':'sql','code':result['fixtures']+'\nSELECT COUNT(*) FROM tickets;'}).json()
            self.assertTrue(res['ok'])
            if (ROOT/'frontend'/'dist'/'index.html').exists():
                import re
                page=c.get('/')
                self.assertEqual(page.status_code,200)
                self.assertIn('FDE Academy',page.text)
                for name in re.findall(r'(?:src|href)="(/assets/[^"]+)"',page.text):
                    self.assertEqual(c.get(name).status_code,200)
