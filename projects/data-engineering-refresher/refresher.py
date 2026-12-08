# %% [markdown]
# # Data Engineering Refresher
# Self-contained: only needs `pip install pandas matplotlib` (sqlite3 ships with Python).
# Run cell by cell (Shift+Enter). Each section ends with a **Say it** note: what to say out loud.
#
# Topics covered:
# 1. Data analysis process  2. Cleansing + merging  3. SQL  4. Python
# 5. Visualization  6. Pipeline concepts  7. Pipeline storytelling  8. Case-study drill

# %%
import json
import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

pd.set_option("display.width", 140)
pd.set_option("display.max_columns", 30)

# %% [markdown]
# ## 1. The data analysis process (memorize this order)
# 1. **Clarify the question**: what decision does this support? who uses it? what's "done"?
# 2. **Acquire**: sources, formats, volume, refresh frequency, access.
# 3. **Profile**: shape, types, nulls, duplicates, ranges, key uniqueness.
# 4. **Clean**: standardize, dedupe, fix types, handle nulls/outliers (document every rule).
# 5. **Integrate**: join tables, validate keys and row counts.
# 6. **Analyze**: aggregate, segment, compare, trend.
# 7. **Communicate**: chart + one-sentence takeaway + caveats + next step.
#
# **Say it:** "I start with the business question, profile before I transform, and validate row counts after every join."

# %% [markdown]
# ## 2. Messy sample data (4 tables, like the case study)
# Deliberate problems: duplicates, mixed date formats, case/whitespace issues, nulls,
# orphan foreign keys, negative and outlier quantities.

# %%
customers_raw = pd.DataFrame({
    "customer_id": [1, 2, 2, 3, 4, 5],
    "name": ["Ava Stone", " ben Carter", "Ben Carter ", "Chloe Diaz", "dan Wu", None],
    "email": ["ava@x.com", "BEN@x.com", "ben@x.com", "chloe@x.com", None, "eve@x.com"],
    "signup_date": ["2024-01-05", "01/15/2024", "2024-01-15", "2024-02-20", "March 3, 2024", "2024-04-01"],
    "state": ["NC", "nc", "NC", "North Carolina", "VA", None],
})

orders_raw = pd.DataFrame({
    "order_id":    [100, 101, 102, 102, 103, 104, 105, 106],
    "customer_id": [1, 2, 2, 2, 3, 9, 4, 1],          # 9 = orphan customer
    "product_id":  [10, 11, 10, 10, 12, 11, 10, 13],  # 13 = orphan product
    "qty":         [2, 1, 3, 3, 1, 2, -1, 500],       # -1 invalid, 500 outlier
    "unit_price":  [20.0, 35.5, 20.0, 20.0, None, 35.5, 20.0, 12.0],
    "order_date":  ["2024-02-01", "2024-02-03", "2024-02-10", "2024-02-10",
                    "2024-02-11", "2024-02-15", "2024-02-16", "2024-02-20"],
    "status":      ["shipped", "SHIPPED", "Shipped", "Shipped", "cancelled", "shipped", "returned", "shipped"],
})

products = pd.DataFrame({
    "product_id": [10, 11, 12],
    "product_name": ["Widget", "Gadget", "Gizmo"],
    "category": ["Hardware", "Hardware", "Accessories"],
})

regions = pd.DataFrame({"state": ["NC", "VA"], "region": ["Southeast", "Mid-Atlantic"]})

customers_raw

# %% [markdown]
# ## 3. Profiling: always before cleaning

# %%
def profile(df: pd.DataFrame, name: str, key: str | None = None):
    print(f"=== {name}: {df.shape[0]} rows x {df.shape[1]} cols ===")
    print(df.dtypes.to_string())
    print("\nNulls per column:\n", df.isna().sum().to_string())
    print("\nExact duplicate rows:", df.duplicated().sum())
    if key:
        print(f"Duplicate values in key '{key}':", df[key].duplicated().sum())
    print()

profile(customers_raw, "customers", "customer_id")
profile(orders_raw, "orders", "order_id")
orders_raw.describe()

# %% [markdown]
# ## 4. Cleansing (Python / pandas)
# Pattern: **standardize -> fix types -> dedupe -> handle nulls -> flag (don't silently drop) bad values.**

# %%
def clean_customers(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["name"] = out["name"].str.strip().str.title()
    out["email"] = out["email"].str.strip().str.lower()
    out["signup_date"] = pd.to_datetime(out["signup_date"], format="mixed", errors="coerce")
    state_map = {"north carolina": "NC", "nc": "NC", "va": "VA"}
    out["state"] = (out["state"].str.strip().str.lower().map(state_map).fillna(out["state"]))
    # Same customer_id twice: keep the row with the most complete data
    out["_completeness"] = out.notna().sum(axis=1)
    out = (out.sort_values(["customer_id", "_completeness"], ascending=[True, False])
              .drop_duplicates("customer_id", keep="first")
              .drop(columns="_completeness"))
    return out.reset_index(drop=True)


def clean_orders(df: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["status"] = out["status"].str.strip().str.lower()
    out["order_date"] = pd.to_datetime(out["order_date"], errors="coerce")
    out = out.drop_duplicates()  # exact duplicate rows (order 102)

    # Flag, don't delete: invalid and outlier quantities
    out["qty_invalid"] = out["qty"] <= 0
    q1, q3 = out["qty"].quantile([0.25, 0.75])
    iqr = q3 - q1
    out["qty_outlier"] = out["qty"] > q3 + 1.5 * iqr

    # Impute missing price with the product's median price (document this rule!)
    med = out.groupby("product_id")["unit_price"].transform("median")
    out["price_imputed"] = out["unit_price"].isna()
    out["unit_price"] = out["unit_price"].fillna(med)
    out["revenue"] = out["qty"] * out["unit_price"]
    return out


customers = clean_customers(customers_raw)
orders = clean_orders(orders_raw, products)
display(customers) if "display" in globals() else print(customers)
orders

# %% [markdown]
# **Say it:** "I document each cleaning rule, flag questionable rows instead of silently deleting them,
# and I keep the raw layer untouched so the pipeline is reproducible."
#
# ## 5. Merging: join types and validation

# %%
# Orders -> customers (many orders per customer = many_to_one)
merged = orders.merge(customers, on="customer_id", how="left",
                      validate="many_to_one", indicator="cust_match")
merged = merged.merge(products, on="product_id", how="left",
                      validate="many_to_one", indicator="prod_match")
merged = merged.merge(regions, on="state", how="left")

print("Row count before/after joins:", len(orders), "->", len(merged))  # must be equal for left joins on unique keys
print("\nOrphan customers:\n", merged.loc[merged.cust_match == "left_only", ["order_id", "customer_id"]])
print("\nOrphan products:\n", merged.loc[merged.prod_match == "left_only", ["order_id", "product_id"]])

# %% [markdown]
# **Join cheat sheet**
# - `inner`: only matches. `left`: keep all left rows (default for enrichment). `outer`: keep everything.
# - Anti-join (rows with no match): left join + `indicator`, filter `left_only`.
# - **Biggest pitfall:** joining on a non-unique key silently multiplies rows (fan-out). Use `validate=` and compare row counts.
#
# ## 6. Data quality checks (reusable)

# %%
def run_dq_checks(df: pd.DataFrame, checks: dict) -> pd.DataFrame:
    """checks = {name: boolean Series where True means PASS for each row}"""
    rows = []
    for name, passed in checks.items():
        rows.append({"check": name, "failed_rows": int((~passed).sum()), "total": len(passed)})
    res = pd.DataFrame(rows)
    res["status"] = np.where(res.failed_rows == 0, "PASS", "FAIL")
    return res

run_dq_checks(merged, {
    "order_id unique":          ~merged["order_id"].duplicated(),
    "qty > 0":                  merged["qty"] > 0,
    "price not null":           merged["unit_price"].notna(),
    "customer exists":          merged["cust_match"] == "both",
    "product exists":           merged["prod_match"] == "both",
    "order_date parsed":        merged["order_date"].notna(),
})

# %% [markdown]
# Data quality dimensions to name: **completeness, uniqueness, validity, consistency, accuracy, timeliness**.
#
# ## 7. SQL practice (runs on in-memory SQLite)

# %%
con = sqlite3.connect(":memory:")
customers.to_sql("customers", con, index=False)
orders.drop(columns=["qty_invalid", "qty_outlier", "price_imputed"]).to_sql("orders", con, index=False)
products.to_sql("products", con, index=False)
regions.to_sql("regions", con, index=False)

def q(sql: str) -> pd.DataFrame:
    return pd.read_sql(sql, con)

# A. Joins + aggregation: revenue by category (valid, shipped orders only)
q("""
SELECT p.category, COUNT(*) AS orders, ROUND(SUM(o.qty * o.unit_price), 2) AS revenue
FROM orders o
JOIN products p ON p.product_id = o.product_id
WHERE o.status = 'shipped' AND o.qty > 0
GROUP BY p.category
ORDER BY revenue DESC
""")

# %%
# B. Anti-join: orders whose customer doesn't exist (orphans)
q("""
SELECT o.order_id, o.customer_id
FROM orders o
LEFT JOIN customers c ON c.customer_id = o.customer_id
WHERE c.customer_id IS NULL
""")

# %%
# C. Window functions: rank orders per customer, running total
q("""
SELECT customer_id, order_id, order_date,
       qty * unit_price AS revenue,
       ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date) AS order_num,
       SUM(qty * unit_price) OVER (PARTITION BY customer_id ORDER BY order_date) AS running_revenue
FROM orders
""")

# %%
# D. CTE + dedupe pattern (keep latest row per key) + HAVING
q("""
WITH ranked AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY order_date DESC) AS rn
  FROM orders
)
SELECT customer_id, COUNT(*) AS n_orders, ROUND(SUM(qty * unit_price), 2) AS revenue
FROM ranked
WHERE rn = 1
GROUP BY customer_id
HAVING COUNT(*) >= 1
ORDER BY revenue DESC
""")

# %%
# E. Conditional aggregation + CASE (return rate by status)
q("""
SELECT
  COUNT(*) AS total_orders,
  SUM(CASE WHEN status = 'returned'  THEN 1 ELSE 0 END) AS returned,
  SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled,
  ROUND(100.0 * SUM(CASE WHEN status = 'returned' THEN 1 ELSE 0 END) / COUNT(*), 1) AS return_pct
FROM orders
""")

# %% [markdown]
# **SQL must-knows:** `WHERE` filters rows, `HAVING` filters groups; `COUNT(*)` vs `COUNT(col)` (nulls);
# `INNER/LEFT` joins; `GROUP BY`; window functions (`ROW_NUMBER`, `RANK`, `LAG`, `SUM() OVER`); CTEs; `NULL` logic (`IS NULL`, not `= NULL`).
#
# ## 8. Visualization: chart + takeaway

# %%
valid = merged[(merged.qty > 0) & (~merged.qty_outlier) & (merged.status == "shipped")]
rev_by_cat = valid.groupby("category", dropna=False)["revenue"].sum().sort_values()

ax = rev_by_cat.plot(kind="barh", figsize=(6, 3), title="Shipped revenue by category (valid orders only)")
ax.set_xlabel("Revenue ($)")
plt.tight_layout()
plt.show()

top = rev_by_cat.idxmax()
print(f"Takeaway: '{top}' drives most shipped revenue. Caveat: {int(merged.qty_outlier.sum())} outlier and "
      f"{int(merged.qty_invalid.sum())} invalid-quantity orders were excluded pending review.")

# %% [markdown]
# **Say it:** "Every chart gets one sentence of takeaway plus the caveats and exclusions, so stakeholders know what they're looking at."
#
# ## 9. Pipeline concepts (ETL, idempotency, incremental loads)
# - **ETL**: transform before loading. **ELT**: load raw first, transform in the warehouse (common with cloud warehouses).
# - **Layers**: raw/bronze (untouched) -> cleaned/silver -> business-ready/gold.
# - **Idempotent**: running the pipeline twice yields the same result (use upserts, not blind inserts).
# - **Incremental load**: process only new/changed rows via a watermark (e.g., `updated_at`) instead of full reloads.
# - **Orchestration/monitoring**: schedules, retries, alerting, row-count and freshness checks.

# %%
con.execute("CREATE TABLE IF NOT EXISTS dim_customer (customer_id INTEGER PRIMARY KEY, name TEXT, email TEXT, state TEXT)")

def upsert_customers(df: pd.DataFrame):
    rows = df[["customer_id", "name", "email", "state"]].where(df.notna(), None).values.tolist()
    con.executemany("""
        INSERT INTO dim_customer (customer_id, name, email, state) VALUES (?, ?, ?, ?)
        ON CONFLICT(customer_id) DO UPDATE SET
          name = excluded.name, email = excluded.email, state = excluded.state
    """, rows)
    con.commit()

upsert_customers(customers)
upsert_customers(customers)  # run twice on purpose
print("Rows after running twice (should equal", len(customers), "):",
      q("SELECT COUNT(*) AS n FROM dim_customer").iloc[0, 0])

# %% [markdown]
# ## 10. Your MCM story: classify fields from an OpenAPI spec
# Your note: *analyzed an OpenAPI file to classify the fields of each object in the company's Salesforce.*
# This mini-version shows the technique: parse the schema -> flatten to a table -> classify with rules -> review.

# %%
openapi = {
    "components": {"schemas": {
        "Account": {"properties": {
            "Id": {"type": "string"},
            "Name": {"type": "string"},
            "Email__c": {"type": "string", "format": "email"},
            "AnnualRevenue": {"type": "number", "format": "currency"},
            "CreatedDate": {"type": "string", "format": "date-time"},
            "IsActive": {"type": "boolean"},
            "OwnerId": {"type": "string", "description": "Reference to User"},
        }},
        "Opportunity": {"properties": {
            "Id": {"type": "string"},
            "Amount": {"type": "number"},
            "CloseDate": {"type": "string", "format": "date"},
            "StageName": {"type": "string", "enum": ["Prospecting", "Closed Won", "Closed Lost"]},
            "AccountId": {"type": "string", "description": "Reference to Account"},
        }},
    }}
}

def flatten_schema(spec: dict) -> pd.DataFrame:
    rows = []
    for obj, body in spec["components"]["schemas"].items():
        for field, meta in body.get("properties", {}).items():
            rows.append({"object": obj, "field": field, "type": meta.get("type"),
                         "format": meta.get("format"), "enum": meta.get("enum"),
                         "description": meta.get("description", "")})
    return pd.DataFrame(rows)

def classify_field(r) -> str:
    name = r["field"].lower()
    if name == "id":                                    return "primary_key"
    if name.endswith("id") or "reference to" in r["description"].lower(): return "foreign_key"
    if r["format"] in ("date", "date-time"):            return "temporal"
    if r["format"] == "email":                          return "pii_contact"
    if r["type"] == "number":                           return "measure"
    if r["type"] == "boolean":                          return "flag"
    if isinstance(r["enum"], list):                     return "categorical"
    return "descriptive"

fields = flatten_schema(openapi)
fields["category"] = fields.apply(classify_field, axis=1)
fields

# %% [markdown]
# **Say it (STAR sketch):**
# - **S/T:** MCM needed one queryable source of truth across ERP, CRM, HRIS, and the product platform; I had to understand what Salesforce actually contains.
# - **A:** Parsed the OpenAPI spec programmatically, flattened every object/field into a table, classified fields (keys, measures, dates, categorical, PII) with rules, and manually reviewed edge cases.
# - **R:** *(fill in your real result: fields classified, time saved, how it shaped the Postgres schema and the AI agents.)*
#
# ## 11. Case-study drill (45 min round: ~4 tables + a business problem)
# **Framework to say out loud:**
# 1. Restate the problem and the metric. Ask clarifying questions (time range, definition of "revenue," what's excluded).
# 2. Describe each table: grain (one row = what?), keys, how they join.
# 3. Profile and clean (nulls, dupes, orphans), stating assumptions.
# 4. Join, then validate row counts.
# 5. Analyze: aggregate, segment, compare periods.
# 6. Recommend + caveats + what you'd check next.

# %%
# Drill: answer these on `merged` (pandas) AND in SQL, without peeking above.
# 1) Revenue by region for shipped orders. Which region leads?
# 2) Which customers have returned orders? What share of their orders is that?
# 3) Month-over-month revenue change (use LAG in SQL or .pct_change() in pandas).
# 4) Which orders can't be attributed to a region, and why? What would you ask the data owner?
# Your code here:


# %% [markdown]
# ## 12. Self-quiz (answer out loud, then check)
# 1. ETL vs ELT? When would you choose each?
# 2. What does idempotent mean for a pipeline, and how do you achieve it?
# 3. How do you detect and prevent join fan-out?
# 4. `WHERE` vs `HAVING`? `COUNT(*)` vs `COUNT(col)`?
# 5. Three ways to handle missing values, and when each is wrong?
# 6. How would you validate a pipeline's output before stakeholders see it?
# 7. Full vs incremental load tradeoffs?
# 8. How do you prepare data for an ML/AI model? (cleaning, consistent types, encoding, leakage, train/test split)
# 9. Name your biggest cleaning or merging challenge and how you verified the result.
# 10. Where have you used Python to extract/manipulate data, and what would you improve?
