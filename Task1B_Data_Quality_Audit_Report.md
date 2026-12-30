# CadetX Task 1B — Data Quality Audit Report
**Project:** Heavy Suppliers Warehouse Analytics & Operations Optimization
**Student:** Yousaf Qayyum (Data Analyst) — Week 1, Task 1: Data Understanding & Quality Audit
**Method:** Reproducible Python script `cadetx_task1_audit.py` run on the original zip; summary tables in `audit_output/`. No source data was changed.

## Executive summary
The dataset has **12 tables and 605,141 rows**. Structure is generally clean: almost no missing values, **zero orphan foreign keys in all 17 relationships tested**, and order/invoice arithmetic reconciles. The serious problems are concentrated in three places:

1. **Inventory scale is not believable:** all 180 product-branch rows have `current_stock` (88,853–121,013 units) far above `max_stock` (131–582). Reorder/overstock analysis cannot use these fields at face value.
2. **Invoice and payment IDs collide:** 196 invoice_id values and 201 payment_id values are reused for different transactions, so ID-level joins and receivables allocation are ambiguous.
3. **Cancelled documents still carry detail and stock movements:** 12,746 sales lines, 15,418 purchase lines, 1,275 stock OUT and 1,542 stock IN movements belong to cancelled orders. Every KPI must filter status first.

## 1. Completeness / missing values
| Check | Count | % | Interpretation |
|---|---:|---:|---|
| Missing cells, all tables except PO header | 0 | 0.00% | Capture is complete |
| `purchase_orders_header.received_date` missing | 2,370 / 24,000 | 9.88% | Exactly equals cancelled POs (2,370) — expected, not an error. Filter `po_status` before lead-time analysis |
| Sales orders with no invoice | 1,967 / 20,000 | 9.84% | Exactly equals cancelled sales orders — expected |
| Invoices with no payment | 1,802 / 18,033 | 9.99% | All have status `Unpaid` — consistent; this is the true receivables backlog |

**Impact:** Low, provided status filters are applied. Reporting delivered/received activity without excluding cancelled documents overstates volume by about 10%.

## 2. Duplicates and key integrity
| Check | Count | % | Severity |
|---|---:|---:|---|
| Exact duplicate rows (any table) | 0 | 0.00% | — |
| Duplicate `invoice_id` rows | 197 extra rows; 196 duplicated values; 393 rows involved; max 3 rows per ID | 1.09% of invoices | **High** |
| Duplicate `payment_id` rows | 202 extra rows; 201 duplicated values; 403 rows involved; max 3 rows per ID | 1.05% of payments | **High** |
| Possible duplicate stock movements (same product/branch/date/type/quantity/reference) | 608 / 237,230 | 0.26% | Medium |

Duplicated invoice/payment IDs are **different transactions** (different orders, customers, dates and amounts), i.e. ID collisions, not repeated rows. Likely cause: ID sequence reset or manual ID generation without a uniqueness constraint.
**Impact:** Joining payments to invoices at row level creates 312 apparent overpayments (1.73% of invoice rows). When grouped by `invoice_id`, **zero** invoice IDs are overpaid — so cash totals are right, but which invoice/customer a payment belongs to cannot always be proven. Receivables ageing by customer is therefore unreliable for the affected IDs until IDs are re-issued.

## 3. Referential integrity
All 17 foreign keys tested (customers→branches, inventory→products/branches, invoices→sales orders/customers/branches, payments→invoices, PO header→suppliers/branches, PO/sales lines→headers/products, sales header→customers/branches, stock ledger→products/branches) have **0 missing keys and 0 orphan rows**.
**Impact:** Joins will not silently drop rows. This is a strong point of the dataset.

## 4. Accuracy / arithmetic checks (all passed)
- `grand_total = order value + GST` on invoices, sales and purchase headers: **0 failures** (tolerance 1 currency unit).
- `line_total = quantity × unit price/cost`, `line_grand_total = line_total + GST`, `gst_amount = line_total × GST rate`: **0 failures** on 130,402 sales lines and 155,495 purchase lines.
- Header grand total = sum of its lines: **0 failures** for sales and purchase orders.
- Invoice customer/branch/grand total vs its sales order: **0 mismatches**.
- No zero/negative quantity, price, cost, payment or grand-total values.
- One product (1/30, 3.33%) has `margin_percentage` inconsistent with its price/cost — stale manually stored margin; recalculate margin in analysis instead of trusting the stored field.
- No product is priced below cost; GST rates are all standard values; no customer balance exceeds credit limit; all pincodes are 6 digits; supplier reliability scores are within 0–5.

## 5. Inventory and stock-ledger consistency — main risk area
| Check | Count | % |
|---|---:|---:|
| `current_stock` above `max_stock` | 180 / 180 | **100%** |
| `current_stock` range vs `max_stock` range | 88,853–121,013 vs 131–582 | about 200–900× max level |
| `opening_stock` range | 80–300 | consistent with reorder/max levels |
| Inventory rows where `current_stock` ≠ latest ledger `running_balance` | 14 / 180 | 7.78% (max difference 515 units) |
| Inventory rows where opening + net movements ≠ `current_stock` | 180 / 180 | 100% |
| Negative stock / negative running balance | 0 | 0% |
| ADJUSTMENT movements (quantity always positive, sign unclear) | 2,454 / 237,230 | 1.03% |

Interpretation: purchase quantities (20–300 per line) are far larger than sales quantities (1–20 per line), so balances accumulate to ~100k units while planning levels (reorder 24–119, max 131–582) were set for a much smaller scale. Likely cause: purchasing and sales generated at different scales, and/or planning parameters never updated.
**Impact:** Stockout/overstock, reorder and warehouse-capacity conclusions from `current_stock` vs `max_stock` would be meaningless. Week 2+ analysis should use movement rates (IN vs OUT per month) and turnover relative to sales, and flag the planning-parameter mismatch as an operational finding. The 14 snapshot-vs-ledger differences (7.78%) also need a cut-off-date explanation before valuation.

## 6. Date and status anomalies
| Check | Count | % | Interpretation |
|---|---:|---:|---|
| Delivery before order / due before invoice / receipt before PO | 0 | 0% | Date logic is clean |
| Payment date before invoice date | 208 payment rows (merge affected by duplicate invoice IDs) | ~1.06% | Advance payments or ID-collision artefact; collection-days KPI needs care |
| Invoice due days ≠ sales payment terms | 3,755 / 18,033 | 20.82% | Terms changed at invoicing or due date set manually; ageing buckets should use actual due_date |
| Fully paid by amount but status not `Paid` | 65 / 18,033 | 0.36% | Status refresh lag and/or duplicate-ID effect |
| Customer region ≠ assigned branch region | 106 / 500 | 21.20% | Cross-region servicing or master-data error; branch performance by region must state which region field is used |

Date coverage: sales/purchase orders 2019-01-01 to 2024-12-31; invoices to 2025-01-13; payments to 2025-03-20; stock movements to 2025-01-28. Analysis periods must not compare a full order year with partial invoice/payment years.

## 7. Cancelled-document contamination
- Cancelled sales orders: 1,967 (9.84%), carrying 12,746 sales lines and 1,275 stock OUT movements.
- Cancelled purchase orders: 2,370 (9.88%), carrying 15,418 purchase lines and 1,542 stock IN movements.
Likely cause: cancellation recorded on the header only; detail and stock postings were not reversed.
**Impact:** Revenue, purchasing, demand and stock-flow KPIs are overstated unless `order_status`/`po_status = Cancelled` is excluded everywhere, including the stock ledger via reference_id.

## Recommendations before Week 2 analysis
1. Build analysis views that exclude cancelled sales/purchase orders and their lines/movements.
2. Re-issue or surrogate-key duplicated invoice/payment IDs; keep a mapping table.
3. Do not use `current_stock` vs `max_stock` for overstock claims; use IN/OUT movement rates, months-of-cover from sales quantity, and report the planning-level mismatch.
4. Recalculate margin from price/cost; use actual invoice due_date for ageing.
5. Confirm ADJUSTMENT sign convention and the 14 snapshot-vs-ledger differences with the data owner.
6. Add uniqueness constraints on invoice_id/payment_id and status-reversal rules for cancelled documents in the source system.

## Files produced
- `Task1A_Data_Dictionary_ER_Overview.md` — dictionary + ER overview
- `Task1B_Data_Quality_Audit_Report.md` — this report
- `cadetx_task1_audit.py` — reproducible audit script (usage in file header)
- `audit_output/` — `table_summary.csv`, `column_profile.csv`, `referential_integrity.csv`, `findings_summary.csv`, `category_values.csv`, `extra_checks.csv`, `findings.json`
