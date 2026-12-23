"""Step 1: clean the raw sales file and save it to a SQLite database.

Input : data/online-retail.csv   (541,909 rows, UCI Online Retail dataset)
Output: data/shop.db             (table: sales)
"""
import os
import sqlite3
import urllib.request

import pandas as pd

DATA_URL = ("https://raw.githubusercontent.com/databricks/Spark-The-Definitive-Guide/"
            "master/data/retail-data/all/online-retail-dataset.csv")


def load_raw(path="data/online-retail.csv"):
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        print("Downloading the dataset (45 MB) ...")
        urllib.request.urlretrieve(DATA_URL, path)
    df = pd.read_csv(path, dtype={"InvoiceNo": str, "StockCode": str})
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], format="%m/%d/%Y %H:%M")
    return df


def clean(raw):
    """Return (clean sales, log of how many rows each step removed)."""
    log = [("Raw rows", len(raw))]

    df = raw.drop_duplicates()
    log.append(("Exact duplicate rows removed", len(raw) - len(df)))

    # Codes like POST, DOT, M and BANK CHARGES are fees, not products.
    # Real products start with five digits.
    before = len(df)
    df = df[df["StockCode"].str.match(r"^\d{5}")]
    log.append(("Fees and manual entries removed", before - len(df)))

    # Invoices starting with C are cancellations. Keep them aside,
    # because we need them to find the sales they cancel.
    is_cancel = df["InvoiceNo"].str.startswith("C")
    cancelled = df[is_cancel]
    sales = df[~is_cancel]
    log.append(("Cancellation rows set aside", int(is_cancel.sum())))

    before = len(sales)
    sales = sales[(sales["Quantity"] > 0) & (sales["UnitPrice"] > 0)].copy()
    log.append(("Zero or negative quantity or price removed", before - len(sales)))

    # Remove a sale when the same customer later cancelled the same product
    # in exactly the same quantity. One cancellation removes one sale.
    keys = ["CustomerID", "StockCode", "Quantity"]
    c = cancelled.dropna(subset=["CustomerID"]).copy()
    c["Quantity"] = -c["Quantity"]
    c = c.sort_values("InvoiceDate").reset_index(drop=True)
    waiting = {}
    for row in c.itertuples():
        waiting.setdefault((row.CustomerID, row.StockCode, row.Quantity), []).append(row.InvoiceDate)

    drop = []
    s = sales[sales["CustomerID"].notna()].sort_values("InvoiceDate", ascending=False)
    for row in s[keys + ["InvoiceDate"]].itertuples():
        dates = waiting.get((row.CustomerID, row.StockCode, row.Quantity))
        if not dates:
            continue
        later = [d for d in dates if d >= row.InvoiceDate]
        if later:
            dates.remove(later[0])
            drop.append(row.Index)
    sales = sales.drop(index=drop)
    log.append(("Sales that were fully cancelled later", len(drop)))

    sales["Revenue"] = sales["Quantity"] * sales["UnitPrice"]
    log.append(("Clean rows", len(sales)))
    return sales, log


def save(sales, path="data/shop.db"):
    out = sales.rename(columns={
        "InvoiceNo": "invoice", "StockCode": "product", "Description": "description",
        "Quantity": "quantity", "InvoiceDate": "date", "UnitPrice": "price",
        "CustomerID": "customer", "Country": "country", "Revenue": "revenue"})
    out["date"] = out["date"].dt.strftime("%Y-%m-%d %H:%M")
    out["customer"] = out["customer"].astype("Int64")
    with sqlite3.connect(path) as db:
        out.to_sql("sales", db, if_exists="replace", index=False)
        db.execute("CREATE INDEX idx_customer ON sales(customer)")


if __name__ == "__main__":
    sales, log = clean(load_raw())
    for step, rows in log:
        print(f"{step:<45}{rows:>10,}")
    save(sales)
    print("\nSaved data/shop.db")
