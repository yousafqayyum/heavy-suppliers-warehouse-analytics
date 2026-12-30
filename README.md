# Heavy Suppliers Warehouse Analytics — Task 1 (Week 1)

CadetX Virtual Work Experience, Data Analyst track.
Author: Yousaf Qayyum. Start date: 30 December 2026.

## What this is
Week 1 Data Foundation & Preparation for the Heavy Suppliers Warehouse
Analytics & Operations Optimization project (12 tables, 605,141 rows).

- **Task A — Data Discovery & Understanding:** `Task1A_Data_Dictionary_ER_Overview.md`
  Every table, field, relationship and business meaning, with an
  entity-relationship overview for the team.
- **Task B — Data Quality Audit:** `Task1B_Data_Quality_Audit_Report.md`
  Completeness, duplicates, inconsistencies and missing values, each issue
  quantified with likely operational cause and reporting impact.

## Headline findings
1. Inventory scale: all 180 product-branch rows hold current_stock
   88,853–121,013 against max_stock 131–582 (100% above max), so
   overstock/reorder analysis must use movement rates, not current vs max.
2. ID collisions: 196 duplicated invoice_id values and 201 duplicated
   payment_id values — different transactions reusing IDs.
3. Cancelled-document contamination: 1,967 cancelled sales orders (9.84%)
   and 2,370 cancelled purchase orders (9.88%) remain in the data; every
   KPI must filter status first.
4. Clean structure: ~0 missing values and 0 orphan foreign keys across all
   17 relationships; header/line arithmetic reconciles.

## Reproduce
`python3 cadetx_task1_audit.py <dataset.zip> <output_folder>`
Summary tables are in `audit_output/`.
