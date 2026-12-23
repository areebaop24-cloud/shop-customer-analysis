# Shop customer analysis: which customers keep the shop running?

An analysis of 541,909 real sales rows from a UK online gift shop, with SQL, Python and an interactive dashboard.

**[Open the live demo](https://areebaop24-cloud.github.io/shop-customer-analysis/)**

![Screenshot](cover.png)

## What I found

- **10% of customers bring in 60% of the revenue** (433 of 4,324 customers).
- **139 regular customers have gone quiet.** They ordered about 5 times each and spent £233,000 in the year, then stopped for 90 days or more.
- **Only 14% of new customers order again within 30 days.** Half are back by day 122.
- **September to November bring in 36% of the year's revenue.**

## What the shop should do

1. Look after the top 433 customers.
2. Contact the 139 quiet regulars. The list is saved as `data/win_back_list.csv`.
3. Test a second-order offer in the first month, on half of the new customers.

## A cleaning problem worth knowing

The biggest sale in the raw file (£168,470) was cancelled 12 minutes later. `clean.py` finds 2,818 sales like this and removes them.

## Built with

Python, pandas, SQL (SQLite, window functions), Matplotlib, HTML, CSS, JavaScript.

## Run it

```
pip install -r requirements.txt
python clean.py
python build_dashboard.py
```

`clean.py` downloads the data (45 MB) the first time. The full analysis is in `analysis.ipynb`, the queries are in `queries.sql`, and the dashboard is `index.html`.

## Data

[UCI Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail) by Daqing Chen, CC BY 4.0. It covers 1 December 2010 to 9 December 2011.

## Limits

15% of the revenue has no customer number. The data covers one year only, and shows who stopped buying, not why.
