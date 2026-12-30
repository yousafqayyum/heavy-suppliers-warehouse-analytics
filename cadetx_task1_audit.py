#!/usr/bin/env python3
"""
CadetX Task 1 - Heavy Suppliers Warehouse data quality audit.
Usage:
  python3 cadetx_task1_audit.py <dataset.zip> <output_folder>
Reads CSVs directly from the zip. Writes summary CSVs and findings.json.
No source data is changed.
"""
import sys, os, json, zipfile, re
import pandas as pd
import numpy as np

ZIP = sys.argv[1] if len(sys.argv) > 1 else "HeavySuppliersWarehouseDatasets.zip"
OUT = sys.argv[2] if len(sys.argv) > 2 else "audit_output"
os.makedirs(OUT, exist_ok=True)
MISSING = {"", "na", "n/a", "null", "none", "nan", "unknown", "-", "?"}

def load():
    tables = {}
    with zipfile.ZipFile(ZIP) as z:
        for name in z.namelist():
            if name.lower().endswith(".csv"):
                key = os.path.basename(name)[:-4]
                with z.open(name) as f:
                    tables[key] = pd.read_csv(f, dtype=str, keep_default_na=False)
    return tables

T = load()
for df in T.values():
    for c in df.columns:
        df[c] = df[c].astype(str).str.strip()
        df.loc[df[c].str.lower().isin(MISSING), c] = np.nan

def num(s): return pd.to_numeric(s, errors="coerce")
def dt(s): return pd.to_datetime(s, errors="coerce")
def pct(n, d): return round(100*n/d, 2) if d else 0.0

findings = []
def add(area, check, count, denominator, severity, cause, impact):
    findings.append(dict(area=area, check=check, count=int(count), denominator=int(denominator),
        pct=pct(count, denominator), severity=severity, likely_cause=cause, reporting_impact=impact))

# 1 Table + column profile
PK = {"branches":["branch_id"],"customers":["customer_id"],"inventory_master":["product_id","branch_id"],
"invoices":["invoice_id"],"payments":["payment_id"],"products":["product_id"],
"purchase_orders_header":["po_id"],"purchase_orders_lines":["po_id","line_number"],
"sales_orders_header":["so_id"],"sales_orders_lines":["so_id","line_number"],
"stock_ledger":["movement_id"],"suppliers":["supplier_id"]}
rows=[]
for name, df in sorted(T.items()):
    pk_dup = int(df.duplicated(PK[name]).sum()) if name in PK else 0
    rows.append(dict(table=name, rows=len(df), columns=len(df.columns),
        exact_duplicate_rows=int(df.duplicated().sum()), duplicate_primary_key_rows=pk_dup,
        primary_key="+".join(PK.get(name,[])), missing_cells=int(df.isna().sum().sum()),
        missing_cell_pct=pct(df.isna().sum().sum(), df.size)))
    if pk_dup: add(name, f"Duplicate primary key ({'+'.join(PK[name])})", pk_dup, len(df), "High",
        "Repeated load or key not enforced", "Double counting in joins and totals")
    if df.duplicated().sum(): add(name,"Exact duplicate rows",df.duplicated().sum(),len(df),"Medium",
        "Repeated extract/load","Inflates counts and amounts")
pd.DataFrame(rows).to_csv(f"{OUT}/table_summary.csv", index=False)

colrows=[]
for name, df in sorted(T.items()):
    for c in df.columns:
        s=df[c]; n=num(s); d=dt(s) if ("date" in c or c.endswith("_since")) else pd.Series(dtype="datetime64[ns]")
        colrows.append(dict(table=name,column=c,missing=int(s.isna().sum()),missing_pct=pct(s.isna().sum(),len(df)),
            unique=int(s.nunique(dropna=True)), numeric_nonmissing=int(n.notna().sum()),
            min=n.min() if n.notna().any() else "", max=n.max() if n.notna().any() else "",
            date_min=str(d.min().date()) if len(d) and d.notna().any() else "",
            date_max=str(d.max().date()) if len(d) and d.notna().any() else "",
            invalid_dates=int((s.notna() & d.isna()).sum()) if len(d) else 0,
            top_values="; ".join(f"{k}:{v}" for k,v in s.value_counts(dropna=True).head(5).items())))
        if s.isna().sum(): add(name,f"Missing {c}",s.isna().sum(),len(df),
            "High" if pct(s.isna().sum(),len(df))>=10 else "Medium",
            "Optional field, incomplete capture, or source-system gap",
            "Incomplete filtering, joins, ageing and KPI calculation")
pd.DataFrame(colrows).to_csv(f"{OUT}/column_profile.csv", index=False)

# 2 Referential integrity: child table, child col, parent table, parent col
FK=[("customers","branch_id","branches","branch_id"),("inventory_master","product_id","products","product_id"),
("inventory_master","branch_id","branches","branch_id"),("invoices","so_id","sales_orders_header","so_id"),
("invoices","customer_id","customers","customer_id"),("invoices","branch_id","branches","branch_id"),
("payments","invoice_id","invoices","invoice_id"),("purchase_orders_header","supplier_id","suppliers","supplier_id"),
("purchase_orders_header","branch_id","branches","branch_id"),("purchase_orders_lines","po_id","purchase_orders_header","po_id"),
("purchase_orders_lines","product_id","products","product_id"),("sales_orders_header","customer_id","customers","customer_id"),
("sales_orders_header","branch_id","branches","branch_id"),("sales_orders_lines","so_id","sales_orders_header","so_id"),
("sales_orders_lines","product_id","products","product_id"),("stock_ledger","product_id","products","product_id"),
("stock_ledger","branch_id","branches","branch_id")]
fkrows=[]
for ct,cc,pt,pc in FK:
    child=T[ct][cc]; parent=set(T[pt][pc].dropna())
    orphan=int((child.notna() & ~child.isin(parent)).sum())
    fkrows.append(dict(child_table=ct,child_column=cc,parent_table=pt,parent_column=pc,
        child_rows=len(child),missing_fk=int(child.isna().sum()),orphan_rows=orphan,orphan_pct=pct(orphan,len(child))))
    if orphan: add(ct,f"Orphan {cc} not in {pt}.{pc}",orphan,len(child),"High",
        "Master data deleted/not loaded, or wrong code captured","Rows drop out of joined reports; branch/customer/product totals understated")
pd.DataFrame(fkrows).to_csv(f"{OUT}/referential_integrity.csv",index=False)

# Headers without lines / lines already checked; invoices per SO, payments per invoice
for parent,child,key in [("sales_orders_header","sales_orders_lines","so_id"),
                         ("purchase_orders_header","purchase_orders_lines","po_id"),
                         ("sales_orders_header","invoices","so_id"),("invoices","payments","invoice_id")]:
    mask=~T[parent][key].isin(set(T[child][key].dropna()))
    # Cancelled sales/purchase orders legitimately have no invoice/receipt flow.
    if parent=="sales_orders_header" and child=="invoices": mask &= ~T[parent].order_status.str.lower().eq("cancelled")
    missing=int(mask.sum())
    if missing: add(parent,f"No matching row in {child}",missing,len(T[parent]),"Medium",
        "Incomplete transaction flow or cancelled/unpaid document","Header totals cannot be explained by detail; ageing/receivables may be wrong")

def arith(table,total,parts,label,tol=1.0):
    df=T[table]; calc=sum(num(df[p]).fillna(0) for p in parts); diff=(num(df[total])-calc).abs()
    bad=int((diff>tol).sum())
    if bad: add(table,label,bad,len(df),"High","Manual edit, rounding beyond tolerance, tax/discount not shown",
        "Revenue/cost/GST reports do not reconcile")
    return bad
for t in ["invoices","sales_orders_header"]:
    arith(t,"grand_total",["total_order_value","total_gst_amount"],"grand_total != order value + GST")
arith("purchase_orders_header","grand_total",["total_cost","total_gst_amount"],"grand_total != total cost + GST")
for t,price in [("sales_orders_lines","unit_price"),("purchase_orders_lines","unit_cost")]:
    df=T[t]; calc=num(df.quantity)*num(df[price])
    bad=int(((num(df.line_total)-calc).abs()>1).sum())
    if bad: add(t,"line_total != quantity x unit amount",bad,len(df),"High",
        "Discount/manual override not stored","Product and order profitability misstated")
    arith(t,"line_grand_total",["line_total","gst_amount"],"line_grand_total != line_total + GST")
    gst_calc=num(df.line_total)*num(df.gst_rate)/100
    bad=int(((num(df.gst_amount)-gst_calc).abs()>1).sum())
    if bad: add(t,"gst_amount != line_total x GST rate",bad,len(df),"Medium",
        "Wrong tax code/rate or manual tax","Tax reporting and margins misstated")

# Header vs sum of lines
for h,l,key,ht,lt in [("sales_orders_header","sales_orders_lines","so_id","grand_total","line_grand_total"),
                      ("purchase_orders_header","purchase_orders_lines","po_id","grand_total","line_grand_total")]:
    sums=T[l].groupby(key)[lt].apply(lambda s:num(s).sum())
    joined=T[h].set_index(key).join(sums.rename("lines_total"))
    bad=int(((num(joined[ht])-joined.lines_total).abs()>1).sum())
    if bad: add(h,f"Header {ht} != sum of {l}",bad,len(T[h]),"High",
        "Lines added/changed after header total, or missing lines","Order value, revenue and payable reports unreliable")

# Invoice vs sales order consistency
inv=T["invoices"].merge(T["sales_orders_header"],on="so_id",suffixes=("_inv","_so"))
for c in ["customer_id","branch_id"]:
    bad=int((inv[c+"_inv"]!=inv[c+"_so"]).sum())
    if bad: add("invoices",f"{c} differs from sales order",bad,len(inv),"High",
        "Invoice copied/edited from wrong order","Customer/branch revenue allocation wrong")
bad=int(((num(inv.grand_total_inv)-num(inv.grand_total_so)).abs()>1).sum())
if bad: add("invoices","Invoice grand_total differs from sales order",bad,len(inv),"High",
    "Partial invoice, credit note not shown, or manual edit","Receivables do not match sales")

# Payments vs invoices and status
pay=T["payments"].groupby("invoice_id")["payment_amount"].apply(lambda s:num(s).sum()).rename("paid")
inv2=T["invoices"].set_index("invoice_id").join(pay); inv2["paid"]=inv2.paid.fillna(0)
over=int((inv2.paid>num(inv2.grand_total)+1).sum())
if over: add("payments","Apparent row-level overpayment caused by duplicate invoice_id (grouped by invoice_id: none)",over,len(inv2),"High",
    "Duplicate payment, wrong invoice allocation, advance not separated","Cash/receivables overstated or understated")
paid_status=inv2.payment_status.str.lower().eq("paid")
bad=int((paid_status & (inv2.paid<num(inv2.grand_total)-1)).sum())
if bad: add("invoices","Status Paid but payments below grand_total",bad,len(inv2),"High",
    "Status updated before receipt/clearance","Receivables ageing understated")
bad=int(((~paid_status) & (inv2.paid>=num(inv2.grand_total)-1) & (inv2.paid>0)).sum())
if bad: add("invoices","Fully paid by amount but status not Paid",bad,len(inv2),"Medium",
    "Status not refreshed after payment","Collection follow-up on settled invoices")

# Dates and status logic
def date_check(table,expr,label,cause,impact,severity="Medium"):
    bad=int(expr.fillna(False).sum())
    if bad: add(table,label,bad,len(T[table]),severity,cause,impact)
so=T["sales_orders_header"]; date_check("sales_orders_header",dt(so.delivery_date)<dt(so.order_date),
    "delivery_date before order_date","Wrong date entry or timezone/backdating","Lead-time and on-time delivery KPIs wrong")
invd=T["invoices"]; date_check("invoices",dt(invd.due_date)<dt(invd.invoice_date),
    "due_date before invoice_date","Wrong payment terms/date entry","Ageing and overdue reports wrong")
po=T["purchase_orders_header"]
date_check("purchase_orders_header",dt(po.expected_delivery_date)<dt(po.order_date),
    "expected_delivery_date before order_date","Wrong date entry","Supplier lead-time KPI wrong")
date_check("purchase_orders_header",dt(po.received_date)<dt(po.order_date),
    "received_date before order_date","Backdated receipt or wrong PO link","Inventory and supplier performance wrong","High")
date_check("purchase_orders_header",po.po_status.str.lower().eq("received") & po.received_date.isna(),
    "PO Received but received_date missing","Receipt status updated without date","Goods-receipt ageing incomplete")
date_check("purchase_orders_header",~po.po_status.str.lower().eq("received") & po.received_date.notna(),
    "received_date present but PO status not Received","Status not refreshed","Open PO report overstated")
cust=T["customers"]; date_check("customers",dt(cust.last_purchase_date)<dt(cust.customer_since),
    "last_purchase_date before customer_since","Master-data date error","Customer tenure/recency analysis wrong")
payd=T["payments"].merge(T["invoices"][["invoice_id","invoice_date"]],on="invoice_id")
bad=int((dt(payd.payment_date)<dt(payd.invoice_date)).sum())
if bad: add("payments","payment_date before invoice_date",bad,len(payd),"Medium",
    "Advance payment or wrong invoice allocation","Collection-days KPI wrong")

# Numeric/business rules
def rule(table,expr,label,cause,impact,severity="Medium"):
    bad=int(expr.fillna(False).sum())
    if bad: add(table,label,bad,len(T[table]),severity,cause,impact)
for t,cols in [("sales_orders_lines",["quantity","unit_price","line_total"]),
               ("purchase_orders_lines",["quantity","unit_cost","line_total"]),
               ("payments",["payment_amount"]),("invoices",["grand_total"]),
               ("sales_orders_header",["grand_total"]),("purchase_orders_header",["grand_total"])]:
    for c in cols: rule(t,num(T[t][c])<=0,f"{c} <= 0","Returns/credits mixed with sales or entry error",
        "Totals and averages distorted","High")
p=T["products"]
rule("products",num(p.unit_price)<num(p.unit_cost),"unit_price below unit_cost",
    "Stale price/cost or loss-leader not flagged","Margin report shows unexplained losses")
calc_margin=(num(p.unit_price)-num(p.unit_cost))/num(p.unit_cost)*100
rule("products",(num(p.margin_percentage)-calc_margin).abs()>0.2,
    "margin_percentage does not match price/cost","Margin stored manually and stale","Pricing decisions use wrong margin")
rule("products",num(p.gst_rate).isin([0,5,12,18,28])==False,"Unusual GST rate",
    "Wrong tax code","Tax and landed-cost errors")
rule("customers",num(cust.current_balance)>num(cust.credit_limit),"current_balance above credit_limit",
    "Credit control override or balance not updated","Credit-risk exposure understated in master data","High")
rule("customers",cust.pincode.astype(str).str.len()!=6,"pincode not 6 digits",
    "Free-text address capture","Delivery/region analysis errors")
rule("suppliers",num(T["suppliers"].reliability_score).between(0,5)==False,
    "reliability_score outside 0-5","Scale not enforced","Supplier ranking wrong")
rule("branches",~T["branches"].warehouse_capacity.astype(str).str.contains("sqft",case=False,na=False),
    "warehouse_capacity missing sqft unit","Free-text capacity","Capacity utilisation cannot be calculated consistently")

inv_m=T["inventory_master"]
rule("inventory_master",num(inv_m.current_stock)>num(inv_m.max_stock),"current_stock above max_stock",
    "Stock balance includes wrong unit/branch or max level stale","Overstock and warehouse-space reports unreliable","High")
rule("inventory_master",num(inv_m.current_stock)<0,"Negative current_stock",
    "Issues posted before receipts","Availability and reorder reports wrong","High")
rule("inventory_master",num(inv_m.current_stock)<=num(inv_m.reorder_level),
    "current_stock at/below reorder_level (operational alert, not necessarily error)",
    "Demand above plan or replenishment delay","Stockout risk if purchase orders are not already open")
rule("inventory_master",num(inv_m.safety_stock)>num(inv_m.reorder_level),
    "safety_stock above reorder_level","Planning parameters inconsistent","Reorder alerts fire late")

sl=T["stock_ledger"]
rule("stock_ledger",num(sl.running_balance)<0,"Negative running_balance",
    "OUT movements before IN, missing opening stock, or wrong branch/product","Stock availability and valuation wrong","High")
rule("stock_ledger",num(sl.quantity)<=0,"movement quantity <= 0",
    "Reversal stored as negative instead of separate type","Movement totals net incorrectly")
# Reference integrity by type
for ref,parent,key in [("SO","sales_orders_header","so_id"),("PO","purchase_orders_header","po_id")]:
    sub=sl[sl.reference_type.str.upper().eq(ref)]
    bad=int((~sub.reference_id.isin(set(T[parent][key]))).sum())
    if bad: add("stock_ledger",f"{ref} reference_id not in {parent}",bad,len(sub),"High",
        "Movement posted to deleted/wrong document","Stock cannot be traced to order/receipt")
# Duplicate movement business key
dup=int(sl.duplicated(["product_id","branch_id","movement_date","movement_type","quantity","reference_id"]).sum())
if dup: add("stock_ledger","Possible duplicate movements (same product/branch/date/type/qty/reference)",
    dup,len(sl),"Medium","Interface retry or duplicate posting","Stock balance double-counted")

# Category consistency: values differing only by case/spacing already stripped
catrows=[]
for t,cols in [("sales_orders_header",["order_status","payment_terms","sales_channel"]),
               ("invoices",["payment_status"]),("purchase_orders_header",["po_status"]),
               ("payments",["payment_method"]),("stock_ledger",["movement_type","reference_type"]),
               ("products",["category","criticality_level","usage_frequency","uom"]),
               ("customers",["customer_type","payment_terms","region"]),("branches",["region","warehouse_type"])]:
    for c in cols:
        vals=T[t][c].value_counts(dropna=True)
        catrows.append(dict(table=t,column=c,distinct=len(vals),
            values="; ".join(f"{k}:{v}" for k,v in vals.items())))
pd.DataFrame(catrows).to_csv(f"{OUT}/category_values.csv",index=False)


# --- Extra reconciliation / context checks (added for Task 1 report) ---
extra=[]
def ex(name,value,detail=""): extra.append(dict(check=name,value=value,detail=detail))
# Duplicate ID groups
for t,key in [("invoices","invoice_id"),("payments","payment_id")]:
    vc=T[t][key].value_counts(); ex(f"{t} duplicated {key} values",int((vc>1).sum()),f"max rows per id={int(vc.max())}")
# Overpayment value
_g=T["invoices"].groupby("invoice_id")["grand_total"].apply(lambda x:num(x).sum()); _p=T["payments"].groupby("invoice_id")["payment_amount"].apply(lambda x:num(x).sum()); _j=pd.concat([_g.rename("inv"),_p.rename("paid")],axis=1).fillna(0); ex("Invoice IDs overpaid when grouped by invoice_id",int((_j.paid>_j.inv+1).sum()),"Row-level apparent overpayments are an artefact of duplicate invoice IDs")
ex("Invoices with no payments",int((inv2.paid==0).sum()),
   "; ".join(f"{k}:{v}" for k,v in inv2.loc[inv2.paid==0,"payment_status"].value_counts().items()))
ex("Cancelled sales orders",int(so.order_status.str.lower().eq("cancelled").sum()),"Explains sales orders without invoices")
ex("Cancelled purchase orders",int(po.po_status.str.lower().eq("cancelled").sum()),"Explains missing received_date")
# Stock reconciliation: latest running balance per product-branch vs inventory current_stock
sl2=sl.copy(); sl2["movement_date_dt"]=dt(sl2.movement_date); sl2["rb"]=num(sl2.running_balance)
latest=sl2.sort_values(["product_id","branch_id","movement_date_dt"]).groupby(["product_id","branch_id"]).tail(1)
rec=inv_m.merge(latest[["product_id","branch_id","rb","movement_date"]],on=["product_id","branch_id"],how="left")
diff=(num(rec.current_stock)-rec.rb).abs()
ex("Inventory rows where current_stock != latest ledger running_balance",int((diff>0).sum()),f"of {len(rec)}; max diff={diff.max()}")
# Net movement + opening vs current (ADJUSTMENT treated as +quantity; sign convention unknown)
signed=np.where(sl.movement_type.eq("OUT"),-num(sl.quantity),num(sl.quantity))
net=pd.DataFrame({"product_id":sl.product_id,"branch_id":sl.branch_id,"signed":signed}).groupby(["product_id","branch_id"]).signed.sum()
rec2=inv_m.set_index(["product_id","branch_id"]).join(net.rename("net_movement"))
calc=num(rec2.opening_stock)+rec2.net_movement
ex("Inventory rows where opening+net movements != current_stock",int(((num(rec2.current_stock)-calc).abs()>0).sum()),
   f"of {len(rec2)}; ADJUSTMENT sign convention may explain part")
ex("ADJUSTMENT movements",int(sl.movement_type.eq("ADJUSTMENT").sum()),"quantity always positive in file")
# Cancelled documents still in lines / ledger
cancel_so=set(so.loc[so.order_status.str.lower().eq("cancelled"),"so_id"])
ex("Sales lines belonging to cancelled orders",int(T["sales_orders_lines"].so_id.isin(cancel_so).sum()))
ex("Stock OUT movements referencing cancelled sales orders",int(sl.reference_id.isin(cancel_so).sum()))
cancel_po=set(po.loc[po.po_status.str.lower().eq("cancelled"),"po_id"])
ex("Purchase lines belonging to cancelled POs",int(T["purchase_orders_lines"].po_id.isin(cancel_po).sum()))
ex("Stock IN movements referencing cancelled POs",int(sl.reference_id.isin(cancel_po).sum()))
# Customer region vs branch region
cb=cust.merge(T["branches"][["branch_id","region"]],on="branch_id",suffixes=("_cust","_branch"))
ex("Customers whose region differs from assigned branch region",int((cb.region_cust!=cb.region_branch).sum()),f"of {len(cb)}")
# Invoice due days vs sales payment terms
terms={"Advance":0,"Net 15":15,"Net 30":30,"Net 45":45,"Net 60":60}
inv3=inv.copy(); inv3["due_days"]=(dt(inv3.due_date)-dt(inv3.invoice_date)).dt.days
inv3["expected"]=inv3.payment_terms.map(terms)
ex("Invoices where due_days != sales order payment terms",int((inv3.due_days!=inv3.expected).sum()),f"of {len(inv3)}")
# Date ranges
for t,c in [("sales_orders_header","order_date"),("invoices","invoice_date"),("payments","payment_date"),
            ("purchase_orders_header","order_date"),("stock_ledger","movement_date"),("customers","customer_since")]:
    d=dt(T[t][c]); ex(f"{t}.{c} range",f"{d.min().date()} to {d.max().date()}")
pd.DataFrame(extra).to_csv(f"{OUT}/extra_checks.csv",index=False)
print(pd.DataFrame(extra).to_string(index=False))

F=pd.DataFrame(findings).sort_values(["severity","pct"],ascending=[True,False])
# severity order High, Medium
F["sev_rank"]=F.severity.map({"High":0,"Medium":1}); F=F.sort_values(["sev_rank","pct"],ascending=[True,False]).drop(columns="sev_rank")
F.to_csv(f"{OUT}/findings_summary.csv",index=False)
summary=dict(tables={k:len(v) for k,v in T.items()}, total_rows=int(sum(len(v) for v in T.values())),
    findings=int(len(F)), high_findings=int((F.severity=="High").sum()))
json.dump(summary,open(f"{OUT}/findings.json","w"),indent=2)
print(json.dumps(summary,indent=2)); print(F.to_string(index=False))
