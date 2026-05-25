# Retail Sales & Profitability Dashboard

A full end-to-end data analytics project built for the **SQL and Tableau for Data Visualization** course at PESIT. The project covers the complete analytics workflow — from raw data to SQL analysis to an interactive visual dashboard.

### What's included

**SQL Analysis (MySQL)**
- Star-schema database with 4 tables: `dim_customers`, `dim_products`, `fact_orders`, `fact_order_items`
- 35 queries across 8 sections covering SELECT/WHERE, GROUP BY/HAVING, JOINs, Subqueries, Window Functions (RANK, LAG, running totals), RFM Customer Segmentation, Pareto (80/20) Analysis, and KPI summaries

**Tableau Dashboard (Tableau Public)**
- 9 interactive worksheets: Monthly Sales Trend, Sales by Sub-Category, Sales by Region, Discount vs Profit scatter, Sub-Category Profitability, KPI Summary, YoY Revenue, Pareto Chart, Customer Value Heatmap
- Calculated fields: Profit/Loss flag, Customer LTV (LOD expression), Profit Margin %, Average Order Value, Days to Ship

**Dataset**
- Synthetic US retail orders dataset — 3,331 order line items, 500 customers, 40 products
- Modelled after the classic Superstore dataset

### Tech Stack
`MySQL` · `Tableau Public` · `Python 3` · `pandas` · `pantab`

---

**SQL and Tableau for Data Visualization – Mini Project**

---

## Quick Setup (3 steps)

### Step 1 — Run SQL schema in MySQL

Open **MySQL Workbench** (or any MySQL client) and run **only Section 0** of the SQL file to create the tables:

1. Open MySQL Workbench → connect to your local server (usually `root @ 127.0.0.1:3306`)
2. Open `sql/retail_sales_analysis.sql`
3. Select **only the lines from `CREATE DATABASE` down to the last `CREATE TABLE` block** (lines 12–63)
4. Click **Execute** (lightning bolt icon)

> You only need to run Section 0 once to create the schema. The data loading is done in Step 2.

---

### Step 2 — Load data into MySQL (Python loader — easiest)

Open a terminal in the project root (`SQL_Tableau_Project/`) and run:

```bash
# Install the MySQL connector (one-time)
pip3 install mysql-connector-python --break-system-packages

# Load all 4 tables
python3 scripts/load_to_mysql.py
```

It will prompt for your MySQL password, then insert all rows automatically.

**Expected output:**
```
Connecting to MySQL 127.0.0.1:3306 as root...
  dim_customers: 500 rows inserted
  dim_products: 40 rows inserted
  fact_orders: 1500 rows inserted
  fact_order_items: 3331 rows inserted

All data loaded. You can now run the queries in retail_sales_analysis.sql.
```

> **Alternate loader flags** (if root/127.0.0.1 don't match your setup):
> ```bash
> python3 scripts/load_to_mysql.py --host localhost --user root --port 3306
> ```

---

### Step 3 — Open Tableau workbook

1. Open **Tableau Desktop** (2021.1 or later)
2. Go to **File → Open**
3. Select `tableau/Retail_Sales_Dashboard.twb`
4. Tableau will ask you to locate the data file — navigate to `data/superstore_orders.csv`
5. Click **Open** — all 8 worksheets, the dashboard, and the storyboard will load

> **If Tableau prompts "Cannot find file"**: Click *Browse* and point it to `data/superstore_orders.csv` manually. This is a one-time fix.

---

## Running SQL Queries

After loading data (Step 2), go back to MySQL Workbench:

1. Open `sql/retail_sales_analysis.sql`
2. Run **Section 1 onward** — you can run individual queries or the whole file
3. Each section is clearly labelled (Section 1–8)

| Section | What it covers |
|---|---|
| Section 1 | Basic SELECT + WHERE |
| Section 2 | GROUP BY + HAVING |
| Section 3 | JOIN operations (INNER, LEFT, multi-table) |
| Section 4 | Subqueries (WHERE / FROM / SELECT / correlated) |
| Section 5 | Window Functions (RANK, DENSE_RANK, ROW_NUMBER, running total, LAG) |
| Section 6 | RFM Customer Analysis |
| Section 7 | Pareto (80/20) Analysis |
| Section 8 | KPI Summary Queries |

---

## Project Structure

```
SQL_Tableau_Project/
├── data/
│   ├── superstore_orders.csv       ← flat file for Tableau (3,331 rows)
│   ├── dim_customers.csv           ← 500 customers
│   ├── dim_products.csv            ← 40 products
│   ├── fact_orders.csv             ← 1,500 orders
│   └── fact_order_items.csv        ← 3,331 line items
├── sql/
│   └── retail_sales_analysis.sql   ← all SQL queries (35 queries, 9 sections)
├── tableau/
│   └── Retail_Sales_Dashboard.twb  ← Tableau workbook (open in Tableau Desktop)
├── presentation/
│   └── Project_Presentation.pptx  ← 7-slide PPT
├── report/
│   └── Project_Report.md           ← full project documentation
└── scripts/
    ├── generate_data.py            ← regenerates CSV data if needed
    ├── generate_ppt.py             ← regenerates PPT
    ├── generate_twb.py             ← regenerates Tableau workbook XML
    └── load_to_mysql.py            ← loads CSV data into MySQL
```

---

## Configs / Things to Fill In

| What | Where | What to change |
|---|---|---|
| Team member names & USNs | `presentation/Project_Presentation.pptx` Slide 1 | Replace `Member 1 – [Name] – [USN]` etc. |
| Team member names & USNs | `report/Project_Report.md` header table | Same |
| Group number | PPT Slide 7 footer | Replace `Group [N]` |
| MySQL password | prompted at runtime | No config file needed |
| MySQL host/port | default `127.0.0.1:3306` | Pass `--host` / `--port` flags to loader if different |

---

## Troubleshooting

**"Access denied for user root"**
Your MySQL root password may differ. Run:
```bash
mysql -u root -p
```
Enter your password. Then use `--password yourpassword` in the loader.

**"Table doesn't exist" when running queries**
Section 0 of the SQL file was not run. Go to Step 1 and create the schema first.

**Tableau shows "Data Source Error"**
The workbook uses a relative path (`../data/superstore_orders.csv` from the `tableau/` folder). If you moved the files, re-point Tableau to `data/superstore_orders.csv` via Edit Data Source.

**"No module named mysql.connector"**
```bash
pip3 install mysql-connector-python --break-system-packages
```

**Regenerate data / PPT / TWB from scratch**
```bash
python3 scripts/generate_data.py   # re-creates all CSVs
python3 scripts/generate_ppt.py    # re-creates PPTX
python3 scripts/generate_twb.py    # re-creates TWB
```
