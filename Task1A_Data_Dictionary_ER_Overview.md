# CadetX Task 1A — Data Dictionary & Entity-Relationship Overview
**Project:** Heavy Suppliers Warehouse Analytics & Operations Optimization  
**Student:** Yousaf Qayyum (Data Analyst)  
**Dataset:** 12 CSV tables, 605,141 rows in total. Orders cover 2019-01-01 to 2024-12-31; invoices, payments and stock movements run into early 2025.

## How the business flows
Suppliers → purchase orders → stock IN → inventory at a branch → sales orders → stock OUT → invoices → payments. Customers and products are master data used across sales; branches are the warehouse locations for stock, purchasing and sales.

## Entity-relationship overview (text diagram)
```
branches (6) ──< customers (500) ──< sales_orders_header (20,000) ──< sales_orders_lines (130,402) >── products (30)
     │                                      │                                                        │
     │                                      └──< invoices (18,033) ──< payments (19,257)             │
     ├──< purchase_orders_header (24,000) ──< purchase_orders_lines (155,495) >────────────────────┘
     │              ▲
     │         suppliers (8)
     ├──< inventory_master (180 = 30 products x 6 branches) >── products
     └──< stock_ledger (237,230 movements) >── products
          stock_ledger.reference_id → sales order (OUT), purchase order (IN), or adjustment (ADJ)
```
`──<` means one-to-many. All 17 foreign-key relationships tested have **zero orphan rows** (see audit report).

## Tables
### branches — 6 rows, 13 columns
Warehouse/branch master. One row per branch (6).
**Grain / primary key:** `branch_id`

| Column | Meaning | Missing % | Unique values | Range / top values |
|---|---|---:|---:|---|
| `branch_id` | Branch code (key) | 0.0 | 6 | DEL001:1; PUN001:1; CHN001:1; HYD001:1; KOL001:1 |
| `branch_name` | Branch name | 0.0 | 6 | Delhi Central:1; Pune Distribution:1; Chennai South Hub:1; Hyderabad Logistics:1; Kolkata  |
| `city` | City | 0.0 | 6 | Delhi:1; Pune:1; Chennai:1; Hyderabad:1; Kolkata:1 |
| `state` | State | 0.0 | 6 | Delhi:1; Maharashtra:1; Tamil Nadu:1; Telangana:1; West Bengal:1 |
| `region` | Region | 0.0 | 4 | West:2; South:2; North:1; East:1 |
| `warehouse_type` | Warehouse type | 0.0 | 4 | Regional:2; Branch:2; Central:1; Service Hub:1 |
| `warehouse_capacity` | Warehouse capacity | 0.0 | 6 | 45230 sqft:1; 38750 sqft:1; 41890 sqft:1; 36210 sqft:1; 29880 sqft:1 |
| `service_center_available` | Service center available | 0.0 | 2 | Yes:4; No:2 |
| `manager_id` | Manager id | 0.0 | 6 | 4390.0 to 9593.0 |
| `total_employees` | Total employees | 0.0 | 6 | 49.0 to 92.0 |
| `avg_monthly_revenue` | Avg monthly revenue | 0.0 | 6 | 2894770.0 to 5234890.0 |
| `monthly_operational_cost` | Monthly operational cost | 0.0 | 6 | 1743000.0 to 3189000.0 |
| `market_demand_index` | Market demand index | 0.0 | 4 | 6.0 to 9.0 |

### customers — 500 rows, 15 columns
Customer master. One row per customer (500), assigned to a branch.
**Grain / primary key:** `customer_id`

| Column | Meaning | Missing % | Unique values | Range / top values |
|---|---|---:|---:|---|
| `customer_id` | Customer code (key) | 0.0 | 500 | C0001:1; C0330:1; C0343:1; C0342:1; C0341:1 |
| `customer_type` | Customer type | 0.0 | 5 | Government:114; Corporate:104; Dealer:99; Fleet Owner:95; Retail:88 |
| `industry_segment` | Industry segment | 0.0 | 6 | Mining:98; Logistics:96; Construction:90; Infrastructure:79; Manufacturing:70 |
| `city` | City | 0.0 | 21 | Chennai:73; Kolkata:63; Ahmedabad:60; Delhi:57; Pune:48 |
| `state` | State | 0.0 | 16 | Gujarat:86; Tamil Nadu:83; Maharashtra:65; West Bengal:63; Delhi:57 |
| `pincode` | Pincode | 0.0 | 500 | 100171.0 to 999725.0 |
| `region` | Region | 0.0 | 6 | South:158; West:151; East:87; North:82; Central:11 |
| `branch_id` | Branch code (key) | 0.0 | 6 | CHN001:102; KOL001:96; AHM001:88; PUN001:75; DEL001:71 |
| `credit_limit` | Credit limit | 0.0 | 500 | 10552.0 to 1493816.0 |
| `current_balance` | Current balance | 0.0 | 499 | 63.0 to 1435105.0 |
| `payment_terms` | Payment terms | 0.0 | 5 | Net 45:113; Net 60:107; Advance:103; Net 30:90; Net 15:87 |
| `customer_since` | Customer since | 0.0 | 467 | 2015-01-07 to 2024-12-15 |
| `last_purchase_date` | Last purchase date | 0.0 | 449 | 2015-04-30 to 2024-12-27 |
| `total_purchase_value` | Total purchase value | 0.0 | 500 | 5173.0 to 4998438.0 |
| `customer_rating` | Customer rating | 0.0 | 5 | 1.0 to 5.0 |

### inventory_master — 180 rows, 8 columns
Stock snapshot by product and branch. One row per product-branch (30 x 6 = 180).
**Grain / primary key:** `product_id+branch_id`

| Column | Meaning | Missing % | Unique values | Range / top values |
|---|---|---:|---:|---|
| `product_id` | Product code (key) | 0.0 | 30 | P001:6; P002:6; P029:6; P028:6; P027:6 |
| `branch_id` | Branch code (key) | 0.0 | 6 | DEL001:30; PUN001:30; CHN001:30; HYD001:30; KOL001:30 |
| `opening_stock` | Opening stock | 0.0 | 127 | 80.0 to 300.0 |
| `reorder_level` | Reorder level | 0.0 | 75 | 24.0 to 119.0 |
| `safety_stock` | Safety stock | 0.0 | 63 | 16.0 to 85.0 |
| `max_stock` | Max stock | 0.0 | 148 | 131.0 to 582.0 |
| `current_stock` | Stock balance in snapshot | 0.0 | 180 | 88853.0 to 121013.0 |
| `warehouse_bin` | Warehouse bin | 0.0 | 95 | E17:5; F08:5; B09:4; A15:4; B15:3 |

### invoices — 18,033 rows, 10 columns
Invoice issued for a delivered sales order. Intended one row per invoice.
**Grain / primary key:** `invoice_id`

| Column | Meaning | Missing % | Unique values | Range / top values |
|---|---|---:|---:|---|
| `invoice_id` | Invoice ID (intended key) | 0.0 | 17,836 | INV-341709:3; INV-670479:2; INV-729386:2; INV-172424:2; INV-625811:2 |
| `so_id` | Sales order ID (key) | 0.0 | 18,033 | SO-990591:1; SO-618417:1; SO-551108:1; SO-478636:1; SO-988955:1 |
| `customer_id` | Customer code (key) | 0.0 | 500 | C0153:56; C0475:55; C0288:55; C0178:54; C0119:51 |
| `branch_id` | Branch code (key) | 0.0 | 6 | CHN001:3677; KOL001:3413; AHM001:3115; DEL001:2682; PUN001:2668 |
| `invoice_date` | Invoice date | 0.0 | 2,203 | 2019-01-03 to 2025-01-13 |
| `due_date` | Due date | 0.0 | 2,235 | 2019-01-20 to 2025-03-14 |
| `total_order_value` | Total order value | 0.0 | 16,248 | 310.0 to 8169760.0 |
| `total_gst_amount` | Total gst amount | 0.0 | 16,951 | 55.8 to 2282221.8000000003 |
| `grand_total` | Total including GST | 0.0 | 16,938 | 365.8 to 10451981.8 |
| `payment_status` | Payment status | 0.0 | 3 | Paid:12536; Partially Paid:3660; Unpaid:1837 |

### payments — 19,257 rows, 5 columns
Customer payment against an invoice. One row per payment; an invoice can have many payments.
**Grain / primary key:** `payment_id`

| Column | Meaning | Missing % | Unique values | Range / top values |
|---|---|---:|---:|---|
| `payment_id` | Payment ID (intended key) | 0.0 | 19,055 | PAY-361416:3; PAY-711253:2; PAY-336216:2; PAY-396619:2; PAY-435746:2 |
| `invoice_id` | Invoice ID (intended key) | 0.0 | 16,036 | INV-351420:5; INV-887834:5; INV-365434:4; INV-682749:4; INV-341709:4 |
| `payment_date` | Payment date | 0.0 | 2,243 | 2019-01-09 to 2025-03-20 |
| `payment_amount` | Payment amount | 0.0 | 18,778 | 19.13 to 9970301.0 |
| `payment_method` | Payment method | 0.0 | 5 | UPI:3905; Credit Card:3887; Bank Transfer:3871; Cheque:3819; Cash:3775 |

### products — 30 rows, 23 columns
Product master. One row per product (30).
**Grain / primary key:** `product_id`

| Column | Meaning | Missing % | Unique values | Range / top values |
|---|---|---:|---:|---|
| `product_id` | Product code (key) | 0.0 | 30 | P001:1; P002:1; P029:1; P028:1; P027:1 |
| `product_name` | Product name | 0.0 | 30 | Hydraulic Pump HP-300:1; Engine Oil Filter OF-90:1; Pressure Sensor PS-90:1; Light Assembl |
| `category` | Category | 0.0 | 15 | Hydraulic:6; Undercarriage:4; Engine:4; Electrical:3; Filters:2 |
| `machine_type` | Machine type | 0.0 | 6 | Excavator:16; Loader:5; Bulldozer:5; All:2; Crane:1 |
| `brand` | Brand | 0.0 | 6 | CAT:7; JCB:6; Volvo:6; Komatsu:4; Tata Hitachi:4 |
| `model_compatibility` | Model compatibility | 0.0 | 18 | JCB 3DX:5; CAT 320D:4; Tata Hitachi EX 200:2; Volvo EC210:2; All Models:2 |
| `unit_cost` | Unit cost | 0.0 | 30 | 180.0 to 95500.0 |
| `unit_price` | Unit price | 0.0 | 28 | 310.0 to 119000.0 |
| `margin_percentage` | Margin percentage | 0.0 | 30 | 20.8 to 84.6 |
| `gst_rate` | GST % | 0.0 | 2 | 18.0 to 28.0 |
| `weight_kg` | Weight kg | 0.0 | 29 | 0.2 to 320.0 |
| `dimensions_cm` | Dimensions cm | 0.0 | 29 | 40x25x25:2; 80x3x3:1; 10x8x6:1; 22x16x14:1; 8x8x4:1 |
| `material_type` | Material type | 0.0 | 10 | steel:13; alloy:5; rubber:4; synthetic:2; paper:1 |
| `warranty_months` | Warranty months | 0.0 | 5 | 3.0 to 24.0 |
| `reorder_level` | Reorder level | 0.0 | 20 | 3.0 to 200.0 |
| `safety_stock` | Safety stock | 0.0 | 17 | 2.0 to 100.0 |
| `max_stock_level` | Max stock level | 0.0 | 19 | 8.0 to 500.0 |
| `lead_time_days` | Lead time days | 0.0 | 19 | 4.0 to 40.0 |
| `criticality_level` | Criticality level | 0.0 | 3 | High:16; Medium:11; Low:3 |
| `usage_frequency` | Usage frequency | 0.0 | 3 | Medium:17; High:9; Low:4 |
| `uom` | Uom | 0.0 | 3 | piece:24; set:5; cartridge:1 |
| `last_purchase_price` | Last purchase price | 0.0 | 30 | 170.0 to 94000.0 |
| `last_purchase_date` | Last purchase date | 0.0 | 30 | 2019-03-15 to 2025-04-27 |

### purchase_orders_header — 24,000 rows, 10 columns
Purchase order header. One row per PO to a supplier for a branch.
**Grain / primary key:** `po_id`

| Column | Meaning | Missing % | Unique values | Range / top values |
|---|---|---:|---:|---|
| `po_id` | Purchase order ID (key) | 0.0 | 24,000 | PO-141186:1; PO-568718:1; PO-992812:1; PO-979519:1; PO-541725:1 |
| `supplier_id` | Supplier code (key) | 0.0 | 8 | SUP0005:3044; SUP0006:3038; SUP0003:3033; SUP0007:3028; SUP0008:3010 |
| `branch_id` | Branch code (key) | 0.0 | 6 | PUN001:4039; CHN001:4018; HYD001:4011; AHM001:4007; DEL001:4006 |
| `order_date` | Order date | 0.0 | 2,192 | 2019-01-01 to 2024-12-31 |
| `expected_delivery_date` | Expected delivery date | 0.0 | 2,207 | 2019-01-11 to 2025-01-28 |
| `received_date` | Received date | 9.88 | 2,207 | 2019-01-11 to 2025-01-28 |
| `po_status` | Po status | 0.0 | 2 | Received:21630; Cancelled:2370 |
| `total_cost` | Total cost | 0.0 | 24,000 | 5675.01 to 87121612.67 |
| `total_gst_amount` | Total gst amount | 0.0 | 24,000 | 1021.5018 to 24394051.5476 |
| `grand_total` | Total including GST | 0.0 | 24,000 | 6696.5118 to 111515664.2176 |

### purchase_orders_lines — 155,495 rows, 9 columns
PO detail. One row per PO line/product.
**Grain / primary key:** `po_id+line_number`

| Column | Meaning | Missing % | Unique values | Range / top values |
|---|---|---:|---:|---|
| `po_id` | Purchase order ID (key) | 0.0 | 24,000 | PO-551156:12; PO-878667:12; PO-440074:12; PO-503072:12; PO-329927:12 |
| `line_number` | Line number within order | 0.0 | 12 | 1.0 to 12.0 |
| `product_id` | Product code (key) | 0.0 | 30 | P024:5313; P014:5312; P012:5294; P018:5288; P010:5285 |
| `quantity` | Units ordered/moved | 0.0 | 281 | 20.0 to 300.0 |
| `unit_cost` | Unit cost | 0.0 | 142,292 | 186.05 to 107090.25 |
| `gst_rate` | GST % | 0.0 | 2 | 18.0 to 28.0 |
| `line_total` | Quantity x unit amount, before GST | 0.0 | 155,278 | 3763.6 to 32102145.0 |
| `gst_amount` | GST money amount | 0.0 | 155,288 | 677.4480000000001 to 8988600.600000001 |
| `line_grand_total` | Line total including GST | 0.0 | 155,287 | 4441.048000000001 to 41090745.6 |

### sales_orders_header — 20,000 rows, 11 columns
Sales order header. One row per customer order at a branch.
**Grain / primary key:** `so_id`

| Column | Meaning | Missing % | Unique values | Range / top values |
|---|---|---:|---:|---|
| `so_id` | Sales order ID (key) | 0.0 | 20,000 | SO-990591:1; SO-600707:1; SO-426702:1; SO-793799:1; SO-369154:1 |
| `customer_id` | Customer code (key) | 0.0 | 500 | C0288:63; C0153:59; C0119:58; C0475:58; C0380:58 |
| `branch_id` | Branch code (key) | 0.0 | 6 | CHN001:4067; KOL001:3794; AHM001:3446; PUN001:2972; DEL001:2953 |
| `order_date` | Order date | 0.0 | 2,192 | 2019-01-01 to 2024-12-31 |
| `delivery_date` | Delivery date | 0.0 | 2,204 | 2019-01-02 to 2025-01-13 |
| `order_status` | Order status | 0.0 | 2 | Delivered:18033; Cancelled:1967 |
| `payment_terms` | Payment terms | 0.0 | 5 | Net 45:4485; Net 60:4235; Advance:4183; Net 30:3604; Net 15:3493 |
| `total_order_value` | Total order value | 0.0 | 17,905 | 310.0 to 8169760.0 |
| `total_gst_amount` | Total gst amount | 0.0 | 18,758 | 55.8 to 2282221.8000000003 |
| `grand_total` | Total including GST | 0.0 | 18,735 | 365.8 to 10451981.8 |
| `sales_channel` | Sales channel | 0.0 | 4 | Field Sales:5036; Dealer Network:5028; Counter Sale:5014; Online:4922 |

### sales_orders_lines — 130,402 rows, 9 columns
Sales detail. One row per sales-order line/product.
**Grain / primary key:** `so_id+line_number`

| Column | Meaning | Missing % | Unique values | Range / top values |
|---|---|---:|---:|---|
| `so_id` | Sales order ID (key) | 0.0 | 20,000 | SO-213377:12; SO-998592:12; SO-287312:12; SO-479336:12; SO-909219:12 |
| `line_number` | Line number within order | 0.0 | 12 | 1.0 to 12.0 |
| `product_id` | Product code (key) | 0.0 | 30 | P011:4462; P006:4440; P016:4437; P010:4434; P017:4434 |
| `quantity` | Units ordered/moved | 0.0 | 20 | 1.0 to 20.0 |
| `unit_price` | Unit price | 0.0 | 28 | 310.0 to 119000.0 |
| `gst_rate` | GST % | 0.0 | 2 | 18.0 to 28.0 |
| `line_total` | Quantity x unit amount, before GST | 0.0 | 534 | 310.0 to 2380000.0 |
| `gst_amount` | GST money amount | 0.0 | 534 | 55.8 to 666400.0000000001 |
| `line_grand_total` | Line total including GST | 0.0 | 534 | 365.8 to 3046400.0 |

### stock_ledger — 237,230 rows, 9 columns
Stock movement history. One row per IN / OUT / ADJUSTMENT movement.
**Grain / primary key:** `movement_id`

| Column | Meaning | Missing % | Unique values | Range / top values |
|---|---|---:|---:|---|
| `movement_id` | Stock movement ID (key) | 0.0 | 237,230 | MOV-OUT-184742:1; MOV-OUT-186530:1; MOV-OUT-257956:1; MOV-IN-44915:1; MOV-IN-44912:1 |
| `product_id` | Product code (key) | 0.0 | 30 | P012:8082; P011:8081; P010:8072; P017:8023; P007:8001 |
| `branch_id` | Branch code (key) | 0.0 | 6 | CHN001:44029; KOL001:41272; AHM001:39911; DEL001:37967; PUN001:37751 |
| `movement_type` | Movement type | 0.0 | 3 | IN:127611; OUT:107165; ADJUSTMENT:2454 |
| `movement_date` | Movement date | 0.0 | 2,218 | 2019-01-01 to 2025-01-28 |
| `quantity` | Units ordered/moved | 0.0 | 300 | 1.0 to 300.0 |
| `reference_type` | Reference type | 0.0 | 3 | PO:127611; SO:107165; ADJ:2454 |
| `reference_id` | Source document ID (SO/PO/adjustment) | 0.0 | 43,709 | PO-143567:12; SO-382786:12; PO-185159:12; SO-336029:12; SO-282982:12 |
| `running_balance` | Stock balance after movement | 0.0 | 98,171 | 14.0 to 121013.0 |

### suppliers — 8 rows, 12 columns
Supplier master. One row per supplier (8).
**Grain / primary key:** `supplier_id`

| Column | Meaning | Missing % | Unique values | Range / top values |
|---|---|---:|---:|---|
| `supplier_id` | Supplier code (key) | 0.0 | 8 | SUP0001:1; SUP0002:1; SUP0003:1; SUP0004:1; SUP0005:1 |
| `supplier_name` | Supplier name | 0.0 | 8 | Shenzhen OEM Supplies:1; Guangzhou Local Vendor Supplies:1; Shanghai Distributor Supplies: |
| `supplier_type` | Supplier type | 0.0 | 3 | OEM:3; Distributor:3; Local Vendor:2 |
| `product_category` | Product category | 0.0 | 3 | Small Parts:3; Large Parts:3; Medium Parts:2 |
| `city` | City | 0.0 | 8 | Shenzhen:1; Guangzhou:1; Shanghai:1; Ningbo:1; Tianjin:1 |
| `province` | Province | 0.0 | 6 | Guangdong:2; Zhejiang:2; Shanghai:1; Tianjin:1; Shandong:1 |
| `region` | Region | 0.0 | 3 | East China:5; South China:2; North China:1 |
| `pincode` | Pincode | 0.0 | 8 | 202099.0 to 966203.0 |
| `lead_time_days` | Lead time days | 0.0 | 7 | 10.0 to 28.0 |
| `reliability_score` | Reliability score | 0.0 | 3 | 3.0 to 5.0 |
| `import_duty_rate` | Import duty rate | 0.0 | 4 | 5.0 to 15.0 |
| `china_tax_id` | China tax id | 0.0 | 8 | 90SUZHOU398241:1; 89TIANJI357980:1; 96SHENZH983302:1; 39GUANGZ946640:1; 59GUANGZ986793:1 |

## Key relationships to use in analysis
- Sales value: `sales_orders_lines` joined to header for date/branch/customer/status; always exclude or separately report `Cancelled` orders (1,967).
- Purchasing: `purchase_orders_lines` joined to header for supplier/branch/status; exclude `Cancelled` POs (2,370) from received-stock analysis.
- Receivables: `invoices` to `payments` on `invoice_id` — **warning:** invoice_id is not unique (196 duplicated values), so aggregate payments by invoice_id and treat row-level allocation carefully.
- Inventory: `inventory_master` is the snapshot; `stock_ledger` is the movement history by product + branch. Do not sum `running_balance`.
- Product profitability: sales lines (unit_price) vs purchase lines/products (unit_cost), both with GST separated.