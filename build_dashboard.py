"""Step 3: put the query results into the dashboard page (index.html)."""
import json
import re
import sqlite3

import pandas as pd

from clean import clean, load_raw, save

sales, log = clean(load_raw())
save(sales)
queries = dict(re.findall(r"-- name: (\w+)\n(.*?)(?=-- name:|\Z)", open("queries.sql").read(), re.S))
db = sqlite3.connect("data/shop.db")
rows = {name: pd.read_sql(sql, db) for name, sql in queries.items()}

customers = rows["customers"]
spend = customers["revenue"].sort_values(ascending=False).cumsum() / customers["revenue"].sum() * 100
second = rows["second_order"]["days_to_second"]

data = {
    "totals": json.loads(rows["totals"].to_json(orient="records"))[0],
    "monthly": json.loads(rows["monthly"].to_json(orient="records")),
    "tenths": json.loads(rows["concentration"].to_json(orient="records")),
    "segments": json.loads(rows["segments"].to_json(orient="records")),
    "again": [round(float((second <= d).mean() * 100), 1) for d in range(161)],
    "pareto": [None] + [{"customers": (n := -(-len(spend) * p // 100)), "share": round(float(spend.iloc[n - 1]), 1)}
                        for p in range(1, 51)],
    "slipping": float(customers[(customers.days_since_last > 90) & (customers.orders >= 4)]["revenue"].sum()),
    "once": round(float((customers["orders"] == 1).mean() * 100)),
    "log": log,
}
page = open("dashboard_template.html", encoding="utf-8").read().replace("/*DATA*/null", json.dumps(data))
open("index.html", "w", encoding="utf-8").write(page)
print("Saved index.html")
