import unittest
from ml_regression import train
from rag_basics import chunks, cosine, retrieve
from ticket_oop import ServiceTicket
from ticket_exceptions import get_ticket, calculate_cost, TicketNotFoundError, InvalidCostError
from reliable_provider import FakeProvider, ReliableAssistant
class MasterclassTests(unittest.TestCase):
    def test_gradient_first_step(self):
        w,b,loss=train([1,2,3,4,5],[30,40,50,60,70],epochs=1)
        self.assertAlmostEqual(w,3.4);self.assertAlmostEqual(b,1)
        self.assertLess(loss,2700)
    def test_training_convergence(self):
        w,b,loss=train([1,2,3,4,5],[30,40,50,60,70])
        self.assertAlmostEqual(w,10,places=1);self.assertAlmostEqual(b,20,places=1)
        self.assertLess(loss,.001)
    def test_chunk_parameters(self):
        self.assertEqual(chunks(list(range(14)),6,2),[list(range(6)),list(range(4,10)),list(range(8,14))])
        self.assertEqual(chunks([]),[])
        with self.assertRaises(ValueError):chunks([1],2,2)
    def test_vector_math(self):
        self.assertAlmostEqual(cosine([1,0],[.8,.2]),.9701425,places=6)
        with self.assertRaises(ValueError):cosine([0,0],[1,0])
        with self.assertRaises(ValueError):cosine([1],[1,2])
    def test_tenant_and_freshness(self):
        rows=[{"id":"1","tenant":"A","active":False,"text":"leave 10"},
              {"id":"2","tenant":"A","active":True,"text":"leave 12"},
              {"id":"3","tenant":"B","active":True,"text":"leave 18"}]
        self.assertEqual([d["id"] for d in retrieve("leave",rows,"A")],["2"])
        self.assertEqual(retrieve("unrelated",rows,"A"),[])
    def test_oop(self):
        a=ServiceTicket(1,"AC","HIGH");b=ServiceTicket(2,"Water","LOW")
        a.assign("Tech A");a.close()
        self.assertEqual(b.status,"OPEN");self.assertIsNone(b.technician)
        with self.assertRaises(ValueError):a.assign("Tech B")
        with self.assertRaises(ValueError):ServiceTicket(3,"X","unknown")
    def test_custom_exceptions(self):
        self.assertEqual(get_ticket(101)["title"],"AC Repair")
        with self.assertRaises(TicketNotFoundError):get_ticket(999)
        self.assertEqual(calculate_cost(5,100),500)
        with self.assertRaises(InvalidCostError):calculate_cost(-5,100)
        with self.assertRaises(InvalidCostError):calculate_cost(True,100)
    def test_retry_and_fallback(self):
        sleep=[];primary=FakeProvider(2)
        a=ReliableAssistant(primary,FakeProvider(label="fallback"),3,sleep.append)
        self.assertEqual(a.ask("RAG")["provider"],"primary")
        self.assertEqual(sleep,[1,2]);self.assertEqual(primary.calls,3)
        a=ReliableAssistant(FakeProvider(10),FakeProvider(label="fallback"),2)
        self.assertEqual(a.ask("RAG")["provider"],"fallback")
        a=ReliableAssistant(FakeProvider(10),FakeProvider(10),2)
        self.assertIsNone(a.ask("RAG")["provider"])
        with self.assertRaises(ValueError):a.ask(" ")
