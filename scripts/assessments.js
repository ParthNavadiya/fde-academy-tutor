// Each question has exactly one keyed response and an explanation.
const quizSource = [
 {id:"fde", title:"Module 1 · FDE & complexity", section:"1/1.4", questions:[
 ["A customer wants an AI invoice system. What should you do first?",["Select a model","Clarify the workflow, baseline and constraints","Build the dashboard"],1,"Discovery and measurable acceptance criteria precede implementation."],
 ["Which invoice task should use deterministic programming?",["Extract ambiguous notes","Draft a description","Calculate amount and tax from validated numbers"],2,"Financial arithmetic and rounding should be explicit, tested rules."],
 ["What is the expected time complexity of deduplicating n IDs with a set?",["O(n)","O(n²)","O(1)"],0,"Process each ID once with expected constant-time membership."],
 ["What makes a production pilot different from a demo?",["It always uses a bigger LLM","It validates agreed outcomes and operational controls","It requires no testing"],1,"A bounded pilot needs measurable evidence and risk controls."],
 ["Before sending a real invoice, what must be verified?",["Model confidence only","Generated wording only","Recipient, amount, authorization and exact approval"],2,"Verify deterministic fields and enforce the required human approval."]
 ]},
 {id:"ml",title:"Module 2 · ML concepts and metrics",section:"1/2.4",questions:[
 ["Predict future sales using labeled historical targets.",["Reinforcement learning","Supervised regression","Unsupervised clustering"],1,"Regression predicts numeric outcomes from labeled examples."],
 ["Classify orders as fraudulent or legitimate from historical labels.",["Supervised classification","Unsupervised clustering","Reinforcement learning"],0,"Known class labels enable supervised learning."],
 ["Group customers without predefined categories.",["Supervised regression","Classification with labels","Unsupervised clustering"],2,"Clustering discovers groups without predefined labels."],
 ["A model detects 3 of 10 frauds. Which metric is 30%?",["Precision","Recall","Accuracy"],1,"Recall = detected actual frauds / all actual frauds."],
 ["1,200 invoices take 12 minutes before and 3 after. Gross employee-hours saved per day?",["15","75","180"],2,"1200 × 9 / 60 = 180 hours."],
 ["1,200 invoices: errors drop from 10% to 2%. Fewer errors per day?",["96","8","24"],0,"1200 × (0.10 − 0.02) = 96."],
 ["In y=8x+15, what is weight?",["15","8","x"],1,"Weight multiplies the input."],
 ["Actual charge 50, prediction 40. Squared loss?",["10","90","100"],2,"(40−50)² = 100."],
 ["How does gradient descent update parameters?",["Toward lower loss via gradients","By increasing temperature","By chunking training files"],0,"Subtract a scaled gradient; measure convergence."],
 ["What is one epoch?",["One token","One pass through training data","One prediction"],1,"An epoch covers one full pass of the training set."]
 ]},
 {id:"llm",title:"Module 3 · LLM and prompting",section:"1/3.4",questions:[
 ["Why choose an LLM for ambiguous customer requests?",["Always gives true answers","Never needs evidence","Can interpret varied phrasing and context"],2,"LLMs can generalize language patterns; accuracy must still be evaluated."],
 ["Company leave policy is missing from model context. What do you do?",["Retrieve current authorized policy evidence","Raise temperature","Ask it to invent a policy"],0,"Retrieve authoritative evidence or abstain."],
 ["Should every question include all 200 company documents?",["Yes, always","No, retrieve relevant permitted evidence","Yes, if low temperature"],1,"Use relevant sources within the context budget."],
 ["What does lower temperature guarantee?",["Factual correctness","Permanent memory","Neither factual accuracy nor permanent memory"],2,"Temperature changes sampling, not truth or trained weights."],
 ["How do you verify a generated JSON business decision?",["Parse, validate schema and apply deterministic rules","Trust any valid JSON","Only inspect wording"],0,"Business semantics and permissions require independent validation."]
 ]},
 {id:"rag",title:"Module 4 · RAG, embeddings and agents",section:"1/4.4",questions:[
 ["RAG stands for?",["Retrieval-Augmented Generation","Random Automatic Generation","Rules and Gradients"],0,"Retrieve evidence, augment context, generate a response."],
 ["Chunk size 200, overlap 40. Stride?",["240","160","40"],1,"Stride = 200−40."],
 ["What must happen when the source policy changes?",["Only lower temperature","Always retrain the LLM","Ingest and activate a fresh index revision"],2,"RAG retrieves from the index; update and select current source."],
 ["What is cosine similarity measuring?",["Vector direction similarity","Number of records","The truth of a claim"],0,"It is the normalized dot product."],
 ["Who executes model-requested tools?",["The model text itself","The application runtime after checks","The embedding index"],1,"The runtime validates, authorizes and dispatches."],
 ["Which situation best fits a fixed workflow?",["Uncertain multi-step investigation","Creative exploration","Stable known steps and rules"],2,"Deterministic orchestration is reliable for well-defined processes."],
 ["What is MCP?",["A protocol for connecting hosts/clients to tools/resources/prompts","A large language model","A training loss"],0,"MCP standardizes capability integration, not permission grants."]
 ]},
 {id:"python",title:"Module 5.1–5.7 · Python & OOP",section:"1/5.7.2",questions:[
 ["What is 7 // 2?",["3.5","3","4"],1,"Floor division rounds down."],
 ["What is bool('False')?",["False","None","True"],2,"A nonempty string is truthy."],
 ["What is [10,20,30,40][1:3]?",["[20,30]","[20,30,40]","[10,20]"],0,"Python slices include start, exclude stop."],
 ["What is the expected time for n by n nested loops?",["O(n)","O(n²)","O(log n)"],1,"There are n² constant-time inner iterations."],
 ["Why avoid mutable defaults like [] in functions?",["They are invalid syntax","They become tuples","The same object may be reused"],2,"Defaults are evaluated once."],
 ["What is self?",["Current object instance","Parent class only","Global variable"],0,"Ordinary instance methods receive the instance."],
 ["Which special method initializes attributes?",["__start__","__init__","__main__"],1,"__init__ initializes the instance."],
 ["Different providers implement generate(). Which pillar?",["Encapsulation only","Recursion","Polymorphism"],2,"Common operation, different implementation."],
 ["An assistant contains a model provider. Which relationship?",["Composition","Inheritance","Recursion"],0,"Composition represents a has-a relationship."],
 ["Why inject a fake repository?",["Improve temperature","Make tests independent of a real database","Train model weights"],1,"Dependency injection improves substitutability and deterministic tests."]
 ]},
 {id:"exception",title:"Module 5.8 · Exception handling + spaced revision",section:"1/5.8.1",questions:[
 ["Which Python keyword handles an exception?",["catch","except","throw"],1,"Python uses except."],
 ["What exception does int('hello') raise?",["TypeError","KeyError","ValueError"],2,"The string has an invalid value for integer conversion."],
 ["What exception does 10 / 0 raise?",["ZeroDivisionError","ValueError","IndexError"],0,"Python does not permit division by zero."],
 ["When does the else block of a try statement execute?",["Whenever an exception occurs","When try completes normally","Before try"],1,"else is the normal-success path."],
 ["Which block is primarily used for cleanup?",["raise","except","finally"],2,"finally executes when leaving the try statement under normal execution."],
 ["Which keyword manually raises an exception?",["raise","throw","catch"],0,"Python uses raise."],
 ["What should a custom application exception normally inherit from?",["str","Exception","list"],1,"Custom exceptions generally derive from Exception."],
 ["What happens to an unhandled exception?",["It is automatically ignored","It becomes None","It propagates up the call stack"],2,"It propagates until handled or execution terminates."],
 ["Which construct automatically manages file cleanup?",["with open(...)","lambda","range()"],0,"The context manager closes the resource."],
 ["Which failure is generally appropriate for bounded retry?",["Invalid password","Temporary network failure","Invalid business input"],1,"Temporary failures may recover if retries are safe."],
 ["What does exponential backoff do?",["Removes validation","Retries infinitely","Increases delay between retries"],2,"Backoff reduces pressure on failing dependencies."],
 ["What is the purpose of a circuit breaker?",["Temporarily block calls to a repeatedly failing service","Increase model temperature","Generate embeddings"],0,"It helps prevent cascading failures."],
 ["What is the weight in y=12x+25?",["25","12","37"],1,"The weight multiplies the input."],
 ["Actual value 60, prediction 50. Squared loss?",["10","110","100"],2,"(50−60)²=100."],
 ["Different LLM providers implement generate(). Which OOP concept?",["Polymorphism","Recursion","Encapsulation only"],0,"Common interface, different implementations."],
 ["What is [10,20,30,40][1:3]?",["[20,30,40]","[20,30]","[10,20]"],1,"Stop index is excluded."],
 ["What is time complexity of n by n nested loops?",["O(1)","O(n)","O(n²)"],2,"Total constant-time iterations are n×n."],
 ["300 requests daily go from 9 to 3 min. Employee-hours saved?",["30 hours","6 hours","1800 hours"],0,"300×6÷60 = 30 hours."]
 ]}
];
const practicals = [
 {title:"FDE customer discovery · invoice automation", module:"1", tasks:["Ask about current process, volume, time, errors and staffing cost (20).","Define AI vs deterministic responsibilities (20).","Identify exact human approval and actor (20).","Write measurable success/quality KPIs (20).","Describe testing, rollout and failure recovery (20)."], solution:"A hybrid pilot: extract invoice fields, validate/calculate totals with normal code, display draft and source, authorized approver verifies amount and recipient, then send via idempotent service. Measure gross/net time, error severity, review rate, cost and adoption against a matched baseline. Use synthetic tests, shadow run and rollback to manual flow."},
 {title:"Module 2 · KPI reinforcement", module:"2", tasks:["Calculate relative time reduction for 1200 invoices 12→3 min (25).","Calculate total gross employee-hours saved/day (25).","Calculate fewer errors when rate moves 10%→2% (25).","Name four distinct KPIs beyond time and error reduction (25)."],solution:"75%; 180 gross employee-hours (1200 × 9 ÷ 60); 96 fewer errors (120 − 24). Other KPIs: cost per processed invoice, approval/override rate, SLA compliance, successful straight-through completion, user adoption. Net savings subtract review overhead."},
 {title:"Module 3 · HR assistant",module:"3",tasks:["Explain why LLM vs keyword matching (20).","Handle missing company policy (20).","Explain why not all 200 docs (20).","Pick sampling strategy and limitations (20).","Calculate 200 questions × 10→4 min and list 2 other KPIs (20)."],solution:"LLM handles paraphrases; exact keyword lookup useful for codes. Retrieve current authorized policy and cite it or abstain. Context is finite; only select relevant evidence. Use low variation and validate against policy (not truth guarantee). 20 gross hours saved; measure citation support and escalation rate."},
 {title:"Module 4 · document chunking & RAG",module:"4",tasks:["Explain targeted retrieval and context limits (25).","Explain overlap (25).","Calculate stride for 200/40 (25).","Describe both small and large chunk tradeoffs (25)."],solution:"Chunking enables targeted evidence search. Repeat boundary context with overlap; stride 160. Small chunks may lose qualifiers; large chunks can bury relevant facts and consume context. Use evaluation and versioned authorized retrieval."},
 {title:"Module 5.7 · ServiceTicket OOP",module:"5",tasks:["Constructor with ID/title/priority (20).","close method (20).","assign technician (20).","static priority validation (20).","Two independent instances and test results (20)."],solution:"Use labs/ticket_oop.py as a reference after attempting it. A Ticket validates priority, owns independent status/technician fields, closes via a method and rejects assigning a closed ticket. Verify ticket 102 remains open after ticket 101 closes."},
 {title:"Module 5.8 · Reliable ticket processing",module:"5",tasks:["Define TicketNotFoundError and InvalidCostError (20).","Retrieve existing ticket and handle missing ID (20).","Validate and calculate cost (20).","Use specific except and finally cleanup (20).","Test existing/missing ID, valid and negative price (20)."],solution:"See labs/ticket_exceptions.py after attempting. The code raises explicit domain errors, prints a safe failure message, uses finally for cleanup, tests negative values and missing record, and verifies calculation without AI."}
];
