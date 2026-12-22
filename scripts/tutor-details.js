// Additional runnable examples and diagrams for the delivered masterclass.
const tutorDetails = {
  "1/1.1": {
    "code": "ids = [101, 102, 101, 103]\nseen = set()\nfor ticket_id in ids:\n    seen.add(ticket_id)\nprint(len(seen))  # 3",
    "flow": "Input IDs → iterate once → add to set → unique count",
    "solution": "A single scan of 4 IDs does 4 visits. All unordered pairs of distinct positions use 4×3/2=6 comparisons. Nested complete scans use 4×4=16.",
    "bridge": "Python set maps to JS Set; Python dict is similar to JS Map."
  },
  "1/1.5": {
    "code": "from decimal import Decimal\nqty = 3\nunit = Decimal(\"120.00\")\ntax = Decimal(\"0.18\")\nsubtotal = qty * unit\ntotal = (subtotal * (1 + tax)).quantize(Decimal(\"0.01\"))\nprint(total)  # 424.80",
    "flow": "Invoice → extract fields → validate → deterministic total → human approval → send",
    "solution": "AI: extract uncertain supplier names and line descriptions; deterministic: calculate totals and validate IDs; human: confirm recipient and exception/approval."
  },
  "1/2.2": {
    "flow": "Actual label + predicted label → TP / FP / FN / TN → precision, recall, accuracy",
    "solution": "TP=8, FP=4, FN=2, TN=986. Accuracy 99.4%; precision 66.67%; recall 80%; F1≈72.73%."
  },
  "1/2.7": {
    "solution": "Accuracy=(8+986)/1000=99.4%; precision=8/12≈66.7%; recall=8/10=80%; F1=16/(16+4+2)=72.7%.",
    "lab": "confusion"
  },
  "1/2.8": {
    "solution": "500 × 6 = 3000 minutes = 50 gross hours; 75% time reduction. Before: 30 errors, after: 10 errors, 20 fewer. Rate decline is 4 percentage points. Other KPIs: cost, approvals, SLA and successful completion.",
    "lab": "kpi"
  },
  "1/2.9": {
    "flow": "Distance x → multiply by weight w → add bias b → charge prediction",
    "solution": "8×4+15=47, actual 10×4+20=60, error −13, absolute error 13, squared loss 169.",
    "lab": "regression"
  },
  "1/2.10": {
    "solution": "Errors −5 and +10. MAE=(5+10)/2=7.5; MSE=(25+100)/2=62.5.",
    "lab": "regression"
  },
  "1/2.11": {
    "code": "\"\"\"Module 2: standard-library batch gradient descent, no paid APIs.\"\"\"\ndef train(xs, ys, lr=.01, epochs=2000):\n    if len(xs) != len(ys) or not xs:\n        raise ValueError(\"Equal, nonempty training arrays required\")\n    w = b = 0.0\n    for _ in range(epochs):\n        errors = [w*x+b-y for x,y in zip(xs, ys)]\n        dw = sum(2*e*x for e,x in zip(errors, xs)) / len(xs)\n        db = sum(2*e for e in errors) / len(xs)\n        w -= lr * dw\n        b -= lr * db\n    mse = sum((w*x+b-y)**2 for x,y in zip(xs,ys))/len(xs)\n    return w,b,mse\n\nif __name__ == \"__main__\":\n    w,b,loss = train([1,2,3,4,5],[30,40,50,60,70])\n    print(f\"Weight {w:.2f}, bias {b:.2f}, MSE {loss:.4f}\")\n    print(f\"6 km prediction: Rs {w*6+b:.2f}\")\n    assert abs(w*6+b-80)<.1\n",
    "flow": "Initialize parameters → predict → compute loss → calculate gradients → update → repeat",
    "solution": "First batch update w=3.4, b=1.0. Try 2000 epochs at .01 and verify prediction near 80 for 6km.",
    "lab": "training",
    "conceptsAppend": [
      "The batch gradients are dw=mean(2×error×x) and db=mean(2×error). A model updates w←w−lr×dw and b←b−lr×db. This lab implements actual gradient descent; it is not a neural network."
    ]
  },
  "1/3.5": {
    "flow": "Trusted instructions + question + authorized retrieved evidence + history → model → output budget",
    "solution": "Example: 300 trusted instructions, 200 question/history, 1,148 evidence, 400 reserved output = 2,048 tokens. Use the target model tokenizer to measure."
  },
  "1/3.7": {
    "code": "import json\nraw = '{\"priority\":\"HIGH\",\"evidence\":\"Outage reported\"}'\ndata = json.loads(raw)\nif data.get(\"priority\") not in {\"LOW\",\"MEDIUM\",\"HIGH\"}:\n    raise ValueError(\"Invalid label\")\nif not data.get(\"evidence\"):\n    raise ValueError(\"Missing evidence\")\nprint(data)",
    "solution": "Prompt: Summarize only the given ticket. Produce priority, evidence and needs_review. If no confirmed diagnosis, use unknown; never invent a cause. Validate output programmatically."
  },
  "1/4.4": {
    "code": "def chunk(tokens, size, overlap):\n    if not 0 <= overlap < size:\n        raise ValueError(\"Invalid overlap\")\n    start = 0\n    while start < len(tokens):\n        yield tokens[start:start + size]\n        if start + size >= len(tokens):\n            break\n        start += size - overlap\n\nprint(list(chunk(list(range(14)),6,2)))",
    "solution": "Starts 0,4,8 with ranges [0,6),[4,10),[8,14). Each adjacent full window overlaps 2 tokens.",
    "lab": "chunk"
  },
  "1/4.5": {
    "code": "\"\"\"A lightweight retrieval demonstration, not a trained embedding model.\"\"\"\nimport math\n\ndef chunks(tokens, size=200, overlap=40):\n    if not 0 <= overlap < size:\n        raise ValueError(\"Require 0 <= overlap < size\")\n    result = []\n    start = 0\n    while start < len(tokens):\n        result.append(tokens[start:start+size])\n        if start+size >= len(tokens):\n            break\n        start += size-overlap\n    return result\n\ndef cosine(a,b):\n    if len(a) != len(b) or not a:\n        raise ValueError(\"Vectors must have matching nonzero dimension\")\n    denom = math.sqrt(sum(x*x for x in a))*math.sqrt(sum(y*y for y in b))\n    if denom == 0:\n        raise ValueError(\"Zero vector\")\n    return sum(x*y for x,y in zip(a,b))/denom\n\ndef retrieve(query, docs, tenant, k=3):\n    terms=set(query.lower().split())\n    candidates = [(len(terms & set(d[\"text\"].lower().split())), d)\n                  for d in docs if d[\"tenant\"]==tenant and d[\"active\"]]\n    return [d for score,d in sorted(candidates,key=lambda row:(-row[0],row[1][\"id\"]))[:k] if score>0]\n\nif __name__ == \"__main__\":\n    print(chunks(list(range(14)),6,2))\n    print(round(cosine([1,0],[.8,.2]),3))\n    docs=[{\"id\":\"HR1\",\"tenant\":\"A\",\"active\":False,\"text\":\"leave 10 days\"},\n          {\"id\":\"HR2\",\"tenant\":\"A\",\"active\":True,\"text\":\"leave 12 days\"},\n          {\"id\":\"HR3\",\"tenant\":\"B\",\"active\":True,\"text\":\"leave 18 days\"}]\n    found=retrieve(\"leave\",docs,\"A\")\n    assert [d[\"id\"] for d in found]==[\"HR2\"]\n    print(\"Authorized current evidence:\",found)\n",
    "solution": "A=(1,0), B=(.8,.2), C=(0,1). B cosine≈.970, C=0. Actual vectors are produced by an embedding model, not hand-picked coordinates.",
    "lab": "vector"
  },
  "1/4.6": {
    "flow": "Upload → parse → chunk → embed/index → authorize + retrieve → augment prompt → generate → cite/verify",
    "solution": "Select HR2 (active, authorized), exclude HR1 (stale) and HR3 (other tenant), then answer 12 days only if evidence supports it."
  },
  "1/4.7": {
    "code": "def get_ticket(ticket_id, tenant):\n    records = {101: {\"tenant\": \"A\", \"status\":\"open\"}}\n    row = records.get(ticket_id)\n    if not row or row[\"tenant\"] != tenant:\n        return {\"error\":\"not found\"}\n    return {\"status\":row[\"status\"]}\ntools = {\"get_ticket\":get_ticket}\n# Tenant comes from trusted app state, not model arguments.\nprint(tools[\"get_ticket\"](101, \"A\"))",
    "flow": "User → model proposes get_ticket → schema + tenant check → execute → result as evidence → model response",
    "solution": "Validate requested tool name against the registry, validate ID type, derive tenant from authenticated identity, call a bounded read, return allowed fields. Unknown names and cross-tenant data must be denied."
  },
  "1/4.8": {
    "flow": "Observe → propose action → validate/authorize → execute → observe result → stop or repeat within limit",
    "solution": "Use RAG to answer policy text, a deterministic function for totals and an agent for genuinely uncertain multi-step ticket investigation. Approval before external writes."
  },
  "1/4.9": {
    "flow": "User/AI host → MCP client → scoped MCP server → data/tool boundary → validated result",
    "solution": "Host orchestrates model/UX, client manages protocol session, server exposes capabilities. Server authorization must check the actor and resource."
  },
  "1/5.1.2": {
    "code": "print(\"Hello FDE\")",
    "solution": "Run python3 --version, create hello.py and execute python3 hello.py. Optional: python3 -m venv .venv and source .venv/bin/activate.",
    "bridge": "Terminal: python3 hello.py; npm scripts run JavaScript tooling, while python3 runs a Python file."
  },
  "1/5.2.2": {
    "code": "print(7 / 2)\nprint(7 // 2)\nprint(-7 // 2)\nprint(10 % 3)\nprint(3 ** 2)",
    "solution": "3.5, 3, −4, 1, 9. JavaScript Math.floor(7/2) corresponds to this simple positive // example."
  },
  "1/5.2.3": {
    "code": "for v in [0, [], \"0\", \"False\", None, \"\"]:\n    print(repr(v), bool(v))\nticket_count = 12\nprint(ticket_count)",
    "solution": "False, False, True, True, False, False. ticket_count is a valid snake_case name."
  },
  "1/5.3.2": {
    "code": "name = \" service \"\nclean = name.strip()\nprint(clean[:3])\nprint(clean[-1])\nprint(f\"Ticket type: {clean}\")",
    "solution": "ser, e, Ticket type: service"
  },
  "1/5.4.2": {
    "code": "values = [10,20,30,40]\nprint(values[1:3])\nprint(values[::-1])\nprint(sorted(values, reverse=True))\nprint(values)",
    "solution": "[20,30]; [40,30,20,10]; sorted copy reversed; original still unchanged."
  },
  "1/5.4.3": {
    "code": "tickets={101:{\"status\":\"open\"},102:{\"status\":\"closed\"}}\nprint(tickets.get(999,\"not found\"))\nfor key, value in tickets.items():\n    print(key,value[\"status\"])",
    "solution": "Use scoped ID as key. get avoids KeyError; default must not be confused with valid empty/None state."
  },
  "1/5.4.4": {
    "code": "ids = [3,1,3,2]\nprint(set(ids))\nprint(list(dict.fromkeys(ids)))",
    "solution": "A set deduplicates with unspecified iteration order. dict.fromkeys preserves first-seen order: [3,1,2]."
  },
  "1/5.5.2": {
    "code": "def priority(description, overdue):\n    if not description.strip():\n        return \"review\"\n    if \"outage\" in description.lower():\n        return \"high\"\n    elif overdue:\n        return \"medium\"\n    return \"normal\"\n\nprint(priority(\"Outage at site\", True))",
    "solution": "high; the outage branch takes precedence over overdue. Test empty description, overdue non-outage and normal."
  },
  "1/5.5.3": {
    "code": "for i in range(1,10,2):\n    print(i)\nfor i in range(3):\n    print(\"Attempt\", i+1)",
    "solution": "Print 1,3,5,7,9 and exactly three retry attempts."
  },
  "1/5.5.4": {
    "code": "n,m=3,4\ncount=0\nfor _ in range(n):\n    for _ in range(m):\n        count+=1\nprint(count)  # 12\ncustomers={1:\"A\",2:\"B\"}\nprint(customers.get(2))",
    "solution": "12 inner iterations, O(nm). Index all customers once, then perform lookups in expected constant time."
  },
  "1/5.6.2": {
    "code": "def total(qty,price=100):\n    if qty < 0 or price < 0:\n        raise ValueError(\"Negative amount\")\n    return qty*price\nprint(total(5))\nprint(total(price=20,qty=3))\ndef add(value, items=None):\n    if items is None:\n        items=[]\n    items.append(value)\n    return items\nprint(add(1),add(2))",
    "solution": "500,60,[1],[2]. None default creates a fresh list per call."
  },
  "1/5.6.3": {
    "code": "amounts=[100,200,300]\nprint([x*2 for x in amounts])\nprint(list(map(lambda x:x*2,amounts)))\nprint([x for x in amounts if x>=200])",
    "solution": "[200,400,600] both transform examples; filter returns [200,300].",
    "bridge": "JS amounts.map(x=>x*2) ↔ Python [x*2 for x in amounts]. Python map returns an iterator."
  },
  "1/5.7.2": {
    "code": "\"\"\"Standalone OOP practice: run python3 labs/ticket_oop.py.\"\"\"\nclass ServiceTicket:\n    def __init__(self, ticket_id: int, title: str, priority: str):\n        if not title.strip() or not self.validate_priority(priority):\n            raise ValueError(\"Invalid title or priority\")\n        self.ticket_id = ticket_id\n        self.title = title\n        self.priority = priority\n        self.status = \"OPEN\"\n        self.technician = None\n\n    def close(self):\n        self.status = \"CLOSED\"\n\n    def assign(self, technician: str):\n        if self.status == \"CLOSED\" or not technician.strip():\n            raise ValueError(\"Cannot assign this ticket\")\n        self.technician = technician\n\n    @staticmethod\n    def validate_priority(priority: str) -> bool:\n        return priority in (\"LOW\", \"MEDIUM\", \"HIGH\")\n\nif __name__ == \"__main__\":\n    first = ServiceTicket(101, \"AC Repair\", \"HIGH\")\n    second = ServiceTicket(102, \"Water Leak\", \"MEDIUM\")\n    first.assign(\"Tech A\")\n    first.close()\n    assert first.status == \"CLOSED\"\n    assert second.status == \"OPEN\" and second.technician is None\n    print(first.ticket_id, first.status, first.technician)\n    print(second.ticket_id, second.status, second.technician)\n",
    "flow": "Class template → create ticket 101 and ticket 102 → mutate only 101",
    "solution": "Ticket 101 CLOSED, Tech A; ticket 102 OPEN, None. Independent instance state.",
    "bridge": "JS constructor and this correspond loosely to Python __init__ and self.",
    "lab": "oop"
  },
  "1/5.7.4": {
    "code": "from abc import ABC, abstractmethod\nclass Provider(ABC):\n    @abstractmethod\n    def generate(self, prompt): ...\nclass Mock(Provider):\n    def generate(self,prompt):\n        return \"Mock: \"+prompt\nclass Offline(Provider):\n    def generate(self,prompt):\n        return \"Offline notes: \"+prompt\nfor p in [Mock(), Offline()]:\n    print(p.generate(\"RAG\"))",
    "solution": "Both implement generate(prompt); the loop need not know which provider is used."
  },
  "1/5.7.5": {
    "code": "class Ticket:\n    count=0\n    def __init__(self,title):\n        self.title=title\n        self.history=[]\n        Ticket.count+=1\n    @classmethod\n    def from_dict(cls,data):\n        return cls(data[\"title\"])\n    @staticmethod\n    def valid_priority(value):\n        return value in (\"LOW\",\"MEDIUM\",\"HIGH\")\na=Ticket(\"AC\")\nb=Ticket.from_dict({\"title\":\"Leak\"})\na.history.append(\"closed\")\nprint(Ticket.count,a.history,b.history)",
    "solution": "2 ['closed'] []; individual histories must be initialized per instance."
  },
  "1/5.7.6": {
    "code": "class FakeProvider:\n    def generate(self,prompt):\n        return \"Fixture: \"+prompt\nclass Assistant:\n    def __init__(self,provider):\n        self.provider=provider\n    def ask(self,question):\n        return self.provider.generate(question)\nprint(Assistant(FakeProvider()).ask(\"Explain RAG\"))",
    "flow": "Question → Assistant → injected Provider interface → Mock / Local provider",
    "solution": "Assistant depends only on generate; add a real adapter without changing service logic."
  },
  "1/5.7.7": {
    "code": "\"\"\"Standalone OOP practice: run python3 labs/ticket_oop.py.\"\"\"\nclass ServiceTicket:\n    def __init__(self, ticket_id: int, title: str, priority: str):\n        if not title.strip() or not self.validate_priority(priority):\n            raise ValueError(\"Invalid title or priority\")\n        self.ticket_id = ticket_id\n        self.title = title\n        self.priority = priority\n        self.status = \"OPEN\"\n        self.technician = None\n\n    def close(self):\n        self.status = \"CLOSED\"\n\n    def assign(self, technician: str):\n        if self.status == \"CLOSED\" or not technician.strip():\n            raise ValueError(\"Cannot assign this ticket\")\n        self.technician = technician\n\n    @staticmethod\n    def validate_priority(priority: str) -> bool:\n        return priority in (\"LOW\", \"MEDIUM\", \"HIGH\")\n\nif __name__ == \"__main__\":\n    first = ServiceTicket(101, \"AC Repair\", \"HIGH\")\n    second = ServiceTicket(102, \"Water Leak\", \"MEDIUM\")\n    first.assign(\"Tech A\")\n    first.close()\n    assert first.status == \"CLOSED\"\n    assert second.status == \"OPEN\" and second.technician is None\n    print(first.ticket_id, first.status, first.technician)\n    print(second.ticket_id, second.status, second.technician)\n",
    "solution": "Run python3 labs/ticket_oop.py. Verify the two independent object states and add a negative test that refuses assignment after closure."
  },
  "1/5.8.1": {
    "code": "try:\n    print(10 / 0)\nexcept ZeroDivisionError:\n    print(\"Cannot divide by zero\")\nprint(\"Application continues\")",
    "solution": "Result is a handled runtime exception followed by a successful print. A missing colon must be fixed before the code can execute.",
    "conceptsAppend": [
      "Syntax error: invalid grammar prevents parsing that code. Runtime exception: valid code fails during execution. Logical error: code executes but returns wrong business result. Tests catch logical mistakes that try/except cannot."
    ]
  },
  "1/5.8.2": {
    "code": "try:\n    number = int(\"20\")\n    result = 100 / number\nexcept ValueError:\n    print(\"Invalid number\")\nexcept ZeroDivisionError:\n    print(\"Cannot divide by zero\")\nelse:\n    print(f\"Result: {result}\")\nfinally:\n    print(\"Operation finished\")",
    "flow": "try → success: else → finally; matching failure: except → finally; unmatched failure: finally → propagate",
    "solution": "20 → 5.0 and Operation finished; 0 → Cannot divide by zero and cleanup; hello → Invalid number and cleanup.",
    "lab": "exceptions"
  },
  "1/5.8.3": {
    "code": "try:\n    raise ValueError(\"API failed\")\nexcept ValueError as error:\n    print(error)\nfinally:\n    print(\"Cleanup\")",
    "solution": "Python 10/0 raises ZeroDivisionError; JS number division returns Infinity. Both have cleanup blocks.",
    "bridge": "Python uses raise/except; JS uses throw/catch. Await JS promises inside try and use specific Python exception types."
  },
  "1/5.8.4": {
    "code": "for action in [lambda: int(\"hello\"),lambda: [1][5],lambda: {}[\"missing\"],lambda: \"10\"+5]:\n    try:\n        action()\n    except (ValueError,IndexError,KeyError,TypeError) as error:\n        print(type(error).__name__)",
    "solution": "ValueError; IndexError; KeyError; TypeError.",
    "conceptsAppend": [
      "ZeroDivisionError: division by zero; ValueError: invalid value; TypeError: incompatible type; IndexError: invalid sequence index; KeyError: dict key missing; NameError: undefined name; AttributeError: missing attribute; FileNotFoundError: absent file; ModuleNotFoundError: unavailable module. Timeout and connection error types may be library-specific."
    ]
  },
  "1/5.8.5": {
    "code": "class BudgetExceededError(Exception):\n    pass\ndef prepare_order(amount,budget):\n    if amount>budget:\n        raise BudgetExceededError(\"Above authorized budget\")\n    return {\"amount\":amount,\"status\":\"pending_approval\"}\ntry:\n    print(prepare_order(7000,5000))\nexcept BudgetExceededError as error:\n    print(\"Blocked:\",error)",
    "solution": "The request is blocked, not silently approved. An amount within budget still requires any applicable approval."
  },
  "1/5.8.6": {
    "code": "class InvalidResponse(Exception): pass\ndef gateway():\n    try:\n        return int(\"not-a-number\")\n    except ValueError as exc:\n        raise InvalidResponse(\"Invalid upstream data\") from exc\ntry:\n    gateway()\nexcept InvalidResponse as exc:\n    print(type(exc.__cause__).__name__, str(exc))",
    "flow": "main → controller → service → gateway raises → propagates to matching handler",
    "solution": "InvalidResponse is caught at the boundary; its cause is retained as ValueError."
  },
  "1/5.8.7": {
    "solution": "Invalid ID: permanent validation failure. Timeout: unknown remote result; safe reads may retry, writes require operation status/reconciliation.",
    "conceptsAppend": [
      "HTTP 400 input invalid; 401 authenticate; 403 forbidden; 429 rate-limit (respect server guidance); 503 temporary availability. Per-attempt timeout and overall deadline are separate."
    ]
  },
  "1/5.8.8": {
    "code": "\"\"\"Mock-only OOP reliability lab, no network or paid provider.\"\"\"\nclass ModelUnavailableError(Exception):\n    pass\n\nclass FakeProvider:\n    def __init__(self, failures=0, label=\"primary\"):\n        self.failures=failures\n        self.label=label\n        self.calls=0\n\n    def generate(self, prompt):\n        self.calls+=1\n        if self.calls<=self.failures:\n            raise ModelUnavailableError(\"Model unavailable\")\n        return f\"{self.label} fixture response: {prompt}\"\n\nclass ReliableAssistant:\n    def __init__(self, primary, fallback, attempts=3, sleep=lambda _:None):\n        if attempts<1:\n            raise ValueError(\"Positive attempt count required\")\n        self.primary,self.fallback,self.attempts,self.sleep=primary,fallback,attempts,sleep\n\n    def ask(self, prompt):\n        if not isinstance(prompt,str) or not prompt.strip():\n            raise ValueError(\"Nonempty text required\")\n        for i in range(self.attempts):\n            try:\n                return {\"provider\":\"primary\",\"answer\":self.primary.generate(prompt)}\n            except ModelUnavailableError:\n                if i+1<self.attempts:\n                    self.sleep(min(2**i,8))\n        try:\n            return {\"provider\":\"fallback\",\"answer\":self.fallback.generate(prompt)}\n        except ModelUnavailableError:\n            return {\"provider\":None,\"answer\":\"Service temporarily unavailable; try again later.\"}\n\nif __name__ == \"__main__\":\n    primary=FakeProvider(2)\n    backup=FakeProvider(label=\"fallback\")\n    demo=ReliableAssistant(primary,backup)\n    assert demo.ask(\"Explain RAG\")[\"provider\"]==\"primary\"\n    assert primary.calls==3\n    demo=ReliableAssistant(FakeProvider(5),backup)\n    assert demo.ask(\"Explain RAG\")[\"provider\"]==\"fallback\"\n    demo=ReliableAssistant(FakeProvider(5),FakeProvider(5))\n    assert demo.ask(\"Explain RAG\")[\"provider\"] is None\n    print(\"Passed primary success, fallback and unavailable cases\")\n",
    "flow": "Attempt → transient failure → wait 1s,2s,4s… + jitter → retry within limit → success or fallback",
    "solution": "With 2 failures and max attempts 3: attempt 1 and 2 fail, attempt 3 succeeds. With max 2, stop after 2. Never retry indefinitely.",
    "lab": "retry"
  },
  "1/5.8.9": {
    "solution": "Primary fails: retry within budget. Valid fallback must be labeled and locally authorized. If both unavailable, report controlled failure, do not invent a response.",
    "lab": "retry"
  },
  "1/5.8.10": {
    "code": "import logging\nlogging.basicConfig(level=logging.INFO)\nlogger=logging.getLogger(__name__)\ntry:\n    raise TimeoutError(\"fixture timeout\")\nexcept TimeoutError:\n    logger.warning(\"event=upstream_timeout request_id=fixture-101\")\n    print(\"Draft unavailable; continue manually\")",
    "solution": "Log safe event name, request ID, stage, duration and outcome; not API credentials, private document text or raw customer data."
  },
  "1/5.8.11": {
    "code": "\"\"\"Module 5.8: application-specific failures and cleanup.\"\"\"\n\nclass TicketNotFoundError(Exception):\n    pass\n\nclass InvalidCostError(Exception):\n    pass\n\nTICKETS = {101: {\"title\": \"AC Repair\", \"cost\": 2500},\n           102: {\"title\": \"Water Leak\", \"cost\": 1500}}\n\ndef get_ticket(ticket_id):\n    if ticket_id not in TICKETS:\n        raise TicketNotFoundError(\"Ticket does not exist\")\n    return TICKETS[ticket_id].copy()\n\ndef calculate_cost(quantity, unit_price):\n    if type(quantity) is not int or type(unit_price) is not int:\n        raise InvalidCostError(\"Use integer quantities and prices in smallest currency units\")\n    if quantity < 0 or unit_price < 0:\n        raise InvalidCostError(\"Cost inputs cannot be negative\")\n    return quantity * unit_price\n\ndef process_ticket(ticket_id):\n    try:\n        ticket = get_ticket(ticket_id)\n    except TicketNotFoundError as exc:\n        print(f\"Request failed: {exc}\")\n        return None\n    else:\n        print(ticket)\n        return ticket\n    finally:\n        print(\"Processing completed\")\n\nif __name__ == \"__main__\":\n    assert process_ticket(101)[\"title\"] == \"AC Repair\"\n    assert process_ticket(999) is None\n    assert calculate_cost(5, 100) == 500\n    try:\n        calculate_cost(-5, 100)\n    except InvalidCostError:\n        print(\"Invalid cost correctly rejected\")\n    else:\n        raise AssertionError(\"Invalid cost accepted\")\n",
    "solution": "Existing ID prints ticket and cleanup; missing ID prints controlled error and cleanup; negative amount raises InvalidCostError."
  },
  "1/5.8.13": {
    "flow": "CLOSED (normal) → threshold failures → OPEN (fail fast) → cooldown → HALF-OPEN (probe) → success: CLOSED; failure: OPEN",
    "solution": "Run python3 labs/reliable_provider.py. Change mock failures to 2, 5 and 5 for both providers; verify success, fallback and safe failure. Production requires actual timeouts, jitter and shared-state strategy.",
    "lab": "retry"
  },
  "1/5.8.14": {
    "code": "\"\"\"Module 5.8: application-specific failures and cleanup.\"\"\"\n\nclass TicketNotFoundError(Exception):\n    pass\n\nclass InvalidCostError(Exception):\n    pass\n\nTICKETS = {101: {\"title\": \"AC Repair\", \"cost\": 2500},\n           102: {\"title\": \"Water Leak\", \"cost\": 1500}}\n\ndef get_ticket(ticket_id):\n    if ticket_id not in TICKETS:\n        raise TicketNotFoundError(\"Ticket does not exist\")\n    return TICKETS[ticket_id].copy()\n\ndef calculate_cost(quantity, unit_price):\n    if type(quantity) is not int or type(unit_price) is not int:\n        raise InvalidCostError(\"Use integer quantities and prices in smallest currency units\")\n    if quantity < 0 or unit_price < 0:\n        raise InvalidCostError(\"Cost inputs cannot be negative\")\n    return quantity * unit_price\n\ndef process_ticket(ticket_id):\n    try:\n        ticket = get_ticket(ticket_id)\n    except TicketNotFoundError as exc:\n        print(f\"Request failed: {exc}\")\n        return None\n    else:\n        print(ticket)\n        return ticket\n    finally:\n        print(\"Processing completed\")\n\nif __name__ == \"__main__\":\n    assert process_ticket(101)[\"title\"] == \"AC Repair\"\n    assert process_ticket(999) is None\n    assert calculate_cost(5, 100) == 500\n    try:\n        calculate_cost(-5, 100)\n    except InvalidCostError:\n        print(\"Invalid cost correctly rejected\")\n    else:\n        raise AssertionError(\"Invalid cost accepted\")\n",
    "solution": "Run the supplied lab and write your own answer first. Use the Assessment tab for the 18-question exam. A 100-point coding rubric is included separately."
  }
};
