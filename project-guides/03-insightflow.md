# InsightFlow AI — Days 22–23
Customer: a fictional business manager wants metrics from data without learning SQL.
1. Define metrics (gross revenue, status count, daily activity), allowed grain, date timezone, currency, tenant and null behavior. Use backend/fixtures.sql as starter or create separate fixtures.
2. Build read-only query templates: monthly revenue, open ticket counts, technician count. Map natural language to intent and validated parameters. No arbitrary model SQL execution. Scope tenant at DB layer.
3. Return typed result columns, rows, units, date range, source query and caveats. Limit rows and query time. Compare against expected totals.
4. Render bar/line/table in React (use familiar Highcharts or AG Grid). Aggregate duplicate time buckets before rendering; sort ascending. Export CSV for permitted records.
5. Tests: ambiguous date, empty data, unsupported metric, malicious SQL, tenant mismatch, duplicates. Demo with three questions and evidence. Document latency and accuracy.
