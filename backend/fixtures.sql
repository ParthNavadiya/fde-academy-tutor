-- Fictional training data; each execution creates a fresh in-memory database.
CREATE TABLE customers(id INTEGER PRIMARY KEY, email TEXT, name TEXT);
INSERT INTO customers VALUES(1,'alex@example.test','Alpha'),(2,'beta@example.test','Beta'),(3,'alex@example.test','Gamma');
CREATE TABLE technicians(id INTEGER PRIMARY KEY, name TEXT);
INSERT INTO technicians VALUES(1,'Sam'),(2,'Jo'),(3,'Ravi');
CREATE TABLE tickets(id INTEGER PRIMARY KEY,tenant TEXT,external_id TEXT,customer_id INTEGER,technician_id INTEGER,status TEXT,priority TEXT,created_at TEXT,resolution_minutes INTEGER,due_at TEXT,resolved_at TEXT);
INSERT INTO tickets VALUES
(1,'a','X1',1,1,'open','high','2026-12-01',NULL,'2026-12-03',NULL),
(2,'a','X2',1,2,'closed','low','2026-11-02',120,'2026-11-03','2026-11-02'),
(3,'b','X1',2,1,'closed','high','2026-12-05',180,'2026-12-06','2026-12-07'),
(4,'a','X3',2,NULL,'open','low','2026-12-10',NULL,'2026-12-12',NULL);
CREATE TABLE sales(id INTEGER PRIMARY KEY,customer_id INTEGER,month TEXT,revenue INTEGER,tenant TEXT);
INSERT INTO sales VALUES(1,1,'2026-01',100,'a'),(2,1,'2026-02',150,'a'),(3,2,'2026-02',200,'b'),(4,2,'2026-03',225,'b');
CREATE VIEW monthly_sales AS SELECT month,SUM(revenue) revenue FROM sales GROUP BY month;
CREATE VIEW customer_totals AS SELECT tenant,customer_id,SUM(revenue) revenue FROM sales GROUP BY tenant,customer_id;
CREATE VIEW technician_counts AS SELECT technician_id,COUNT(*) n FROM tickets WHERE technician_id IS NOT NULL GROUP BY technician_id;
CREATE TABLE events(user_id INTEGER,event_at TEXT);
INSERT INTO events VALUES(1,'2026-12-01'),(1,'2026-12-01'),(2,'2026-12-01'),(3,'2026-12-02');
CREATE TABLE logs(request_type TEXT,level TEXT);
INSERT INTO logs VALUES('retrieve','error'),('retrieve','error'),('chat','info');
