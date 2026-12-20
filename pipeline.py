"""
Automated KPI reporting & data quality pipeline.
Synthetic data only — no employer or customer data.

Run: python3 pipeline.py
Outputs (output/): kpi_monthly.csv, data_quality_log.csv, report.html
"""
import numpy as np
import pandas as pd
from pathlib import Path

BASE = Path(__file__).parent
rng = np.random.default_rng(42)

# ---------- 1. Generate synthetic transactions (stand-in for a source extract) ----------
n = 20000
dates = pd.date_range("2025-01-01", "2026-11-30", freq="D")
df = pd.DataFrame({
    "order_id": [f"ORD-{i:06d}" for i in range(n)],
    "order_date": rng.choice(dates, n),
    "channel": rng.choice(["Online", "In-store", "Partner"], n, p=[0.55, 0.30, 0.15]),
    "region": rng.choice(["North", "South", "Midlands", "Scotland", "Wales"], n),
    "product_category": rng.choice(["Core", "Premium", "Add-on"], n, p=[0.6, 0.25, 0.15]),
    "quantity": rng.integers(1, 6, n),
    "unit_price": np.round(rng.gamma(4.0, 18.0, n), 2),
    "status": rng.choice(["Completed", "Cancelled", "Refunded"], n, p=[0.90, 0.06, 0.04]),
})
# Inject realistic data-quality problems so validation has something to catch
df.loc[rng.choice(n, 60, replace=False), "unit_price"] = -np.abs(df["unit_price"].sample(60, random_state=1).values)
df.loc[rng.choice(n, 80, replace=False), "region"] = None
df = pd.concat([df, df.sample(50, random_state=2)], ignore_index=True)  # duplicates
df.to_csv(BASE / "data" / "transactions_raw.csv", index=False)

# ---------- 2. Validate ----------
issues = []
def log(check, count, action):
    issues.append({"check": check, "rows_affected": int(count), "action": action})

log("duplicate order_id rows", df.duplicated(subset="order_id").sum(), "dropped, kept first")
df = df.drop_duplicates(subset="order_id", keep="first")
log("negative unit_price", (df["unit_price"] < 0).sum(), "quarantined from revenue KPIs")
log("missing region", df["region"].isna().sum(), "labelled Unknown")
df["region"] = df["region"].fillna("Unknown")
df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
log("unparseable order_date", df["order_date"].isna().sum(), "excluded")
df = df.dropna(subset=["order_date"])
clean = df[df["unit_price"] >= 0].copy()
clean["revenue"] = clean["quantity"] * clean["unit_price"]
clean.to_csv(BASE / "output" / "transactions_clean.csv", index=False)
pd.DataFrame(issues).to_csv(BASE / "output" / "data_quality_log.csv", index=False)

# ---------- 3. KPI layer (mirrors sql/kpi_queries.sql) ----------
completed = clean[clean["status"] == "Completed"].copy()
completed["month"] = completed["order_date"].dt.to_period("M").dt.to_timestamp()
kpi = completed.groupby("month").agg(
    orders=("order_id", "count"),
    revenue=("revenue", "sum"),
    avg_order_value=("revenue", "mean"),
).reset_index()
all_month = clean.assign(month=clean["order_date"].dt.to_period("M").dt.to_timestamp())
cancel = all_month.groupby("month")["status"].apply(lambda s: (s == "Cancelled").mean() * 100)
kpi["cancellation_rate_pct"] = kpi["month"].map(cancel)
kpi["revenue_mom_pct"] = kpi["revenue"].pct_change() * 100
# Anomaly flag: month revenue >2 SD from rolling mean
roll = kpi["revenue"].rolling(6, min_periods=3)
kpi["anomaly_flag"] = np.where(
    (kpi["revenue"] - roll.mean()).abs() > 2 * roll.std(), "Review", ""
)
kpi = kpi.round(2)
kpi.to_csv(BASE / "output" / "kpi_monthly.csv", index=False)

channel = completed.groupby("channel")["revenue"].agg(["sum", "count", "mean"]).round(2)
channel.columns = ["revenue", "orders", "avg_order_value"]

# ---------- 4. HTML report (Power BI-ready CSVs sit alongside) ----------
total_rev = completed["revenue"].sum()
html = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<title>Automated KPI Report — Synthetic Data</title>
<style>body{{font-family:Arial,sans-serif;margin:40px;color:#1a1a2e}}
h1{{color:#0f4c81}}table{{border-collapse:collapse;margin:16px 0}}
td,th{{border:1px solid #ccc;padding:6px 12px;text-align:right}}
th{{background:#0f4c81;color:#fff}}.card{{display:inline-block;background:#eef4fa;
padding:16px 24px;margin:8px;border-radius:8px}}.card b{{font-size:24px;color:#0f4c81}}</style></head>
<body><h1>Automated KPI &amp; Data Quality Report</h1>
<p>Synthetic data pipeline by Rajesh Reddy — Python/pandas validation, KPI layer, anomaly flags.</p>
<div class="card">Completed orders<br><b>{len(completed):,}</b></div>
<div class="card">Revenue<br><b>£{total_rev:,.0f}</b></div>
<div class="card">Avg order value<br><b>£{completed['revenue'].mean():,.2f}</b></div>
<div class="card">DQ issues caught<br><b>{sum(i['rows_affected'] for i in issues):,}</b></div>
<h2>Monthly KPIs</h2>{kpi.to_html(index=False)}
<h2>Channel performance</h2>{channel.to_html()}
<h2>Data quality log</h2>{pd.DataFrame(issues).to_html(index=False)}
<p>Method: raw extract → validation (duplicates, negative prices, missing regions, bad dates)
→ clean layer → monthly KPI aggregation with cancellation rate, month-on-month change and
rolling anomaly flags. Equivalent SQL in sql/kpi_queries.sql; CSV outputs are Power BI-ready.</p>
</body></html>"""
(BASE / "output" / "report.html").write_text(html)
print(f"Clean rows: {len(clean):,} | Completed: {len(completed):,} | Revenue: £{total_rev:,.0f}")
print(pd.DataFrame(issues).to_string(index=False))
print(kpi.tail(3).to_string(index=False))
