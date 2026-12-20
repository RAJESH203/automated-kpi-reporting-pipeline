# Automated KPI Reporting & Data Quality Pipeline

**By Rajesh Reddy** - Data Analyst (SQL, Python, Power BI, Tableau, Excel/VBA)
Synthetic data only. No employer or customer data used.

## The business problem
Monthly KPI reporting done manually in spreadsheets is slow, inconsistent and
quietly wrong: duplicates inflate orders, negative prices distort revenue, and
missing values disappear without a trace. This project automates the whole
path from raw extract to stakeholder-ready KPI report, with every data-quality
decision logged.

## What it does
1. **Ingest** - raw transaction extract (20,050 synthetic rows, Jan 2025-Nov 2026)
2. **Validate** - duplicate order IDs, negative unit prices, missing regions,
   unparseable dates; each check counted and logged, never silently dropped
3. **Clean layer** - 19,940 rows after de-duplication and quarantine
4. **KPI layer** - monthly orders, revenue, average order value, cancellation
   rate, month-on-month change, rolling anomaly flags (>2 SD = "Review")
5. **Outputs** - Power BI-ready CSVs (`kpi_monthly.csv`,
   `transactions_clean.csv`), a data-quality log, and an HTML report

Equivalent SQL for the KPI and DQ layers is in `sql/kpi_queries.sql`, so the
same logic runs in a warehouse or in Python.

## Results from the run
- 17,951 completed orders, £3,895,851 synthetic revenue, £217.02 average order value
- 190 data-quality issues caught and logged: 50 duplicates, 60 negative
  prices quarantined, 80 missing regions labelled Unknown
- Monthly KPIs across 23 months with cancellation rate and anomaly flags

## How AI fits in - honestly
AI assistance was used to draft and document code faster. Verification stayed
human: row counts reconciled at each stage, DQ actions logged, KPI logic
mirrored in SQL, and every number in the report traces back to the clean
layer. That is the workflow I bring to analyst roles - AI for speed, analyst
judgement for trust.

## Run it
```bash
python3 pipeline.py
```
Outputs land in `output/`; open `output/report.html` for the report.
