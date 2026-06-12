# Project Preparation Guide
## SQL and Tableau for Data Visualization — Retail Sales and Profitability Dashboard

---

## 1. PROJECT AT A GLANCE

| Field | Details |
|---|---|
| Topic | Retail Sales and Profitability Dashboard |
| Dataset | Superstore Retail Sales (synthetic, Kaggle-style) |
| Date Range | Jan 2021 – Dec 2024 |
| Total Records | 3,331 line items across 1,500 orders |
| Customers | 500 unique customers |
| Products | 40 unique products |
| Geography | United States — 4 regions, 26+ states |
| Tools | MySQL 8.0, Tableau Desktop 2026, Python 3.12 |

**Deliverables submitted:**
- `sql/retail_sales_analysis.sql` — 8 sections, 30+ queries
- `tableau/Retail_Sales_Dashboard.twb` — 9 worksheets
- `presentation/Project_Presentation.pptx` — 7 slides
- `report/Project_Report.md` — full documentation

---

## 2. HOW THE DATA FLOWS (Architecture)

```
Step 1 — Data Generation
  generate_data.py
  └── Creates synthetic CSV files that mirror the Kaggle Superstore dataset

Step 2 — MySQL Loading
  load_to_mysql.py
  └── Reads CSVs → connects to MySQL (localhost:3306, db = superstore)
  └── Inserts into 4 normalized tables using INSERT IGNORE

Step 3 — SQL Analysis
  retail_sales_analysis.sql
  └── All 30+ queries run in MySQL Workbench against the 4 tables

Step 4 — Tableau Extract
  create_extract.py
  └── Reads flat CSV → pandas DataFrame → superstore_orders.hyper
  └── Uses pantab library (Tableau's Hyper API wrapper)

Step 5 — Tableau Visualization
  Retail_Sales_Dashboard.twb
  └── Connects to superstore_orders.hyper
  └── 9 worksheets built on top of the extract
```

**Why two paths (MySQL + Hyper)?**
MySQL is ideal for complex multi-table JOINs and window functions. Tableau works
best with a single flat table for drag-and-drop visualisation. Same underlying data,
two different tools optimised for their respective purposes.

---

## 3. DATABASE SCHEMA

Four tables in a **star schema** (dimension + fact pattern):

```
dim_customers
  customer_id (PK), customer_name, segment, city, state,
  postal_code, country, region

dim_products
  product_id (PK), category, sub_category, product_name

fact_orders
  order_id (PK), order_date, ship_date, ship_mode,
  customer_id (FK → dim_customers)

fact_order_items
  order_item_id (PK), order_id (FK), product_id (FK),
  quantity, unit_price, discount, sales, profit
```

**Relationships:**
- 1 customer → many orders (1:N)
- 1 order → many order items (1:N)
- 1 product → many order items (1:N)

**Why ENUM types?**
Columns like `segment`, `region`, `ship_mode` use ENUM — enforces only valid
values at the database level. Cannot insert "North" when valid values are
East/West/Central/South.

**Why star schema instead of one flat table?**
Eliminates data redundancy. Customer name and address are stored once in
`dim_customers`, not repeated on every order row.

---

## 4. SQL SCRIPT — SECTION BY SECTION

### Section 0 — Schema Setup
Creates the database, drops and recreates tables with proper data types,
foreign keys, and ENUM constraints. Loads data using LOAD DATA INFILE
(or via Python loader script).

---

### Section 1 — Basic SELECT + WHERE (6 queries)

| Query | What it does |
|---|---|
| Q1.1 | All customers in East region |
| Q1.2 | All Technology products |
| Q1.3 | Orders placed in 2023 using `YEAR(order_date)` |
| Q1.4 | High-value line items where `sales > 1000` |
| Q1.5 | Orders where any discount was applied |
| Q1.6 | Orders shipped same day they were placed (`ship_date = order_date`) |

**Key point:** WHERE filters individual rows BEFORE any grouping happens.

---

### Section 2 — GROUP BY + HAVING (6 queries)

| Query | Key SQL | Purpose |
|---|---|---|
| Q2.1 | GROUP BY category | Total sales, profit, margin per category |
| Q2.2 | GROUP BY region, segment | Cross-tab of region vs customer segment |
| Q2.3 | DATE_FORMAT(order_date, '%Y-%m') | Monthly sales trend |
| Q2.4 | HAVING AVG(discount) > 0.20 | Sub-categories with high average discounts |
| Q2.5 | HAVING SUM(sales) > 50000 | States generating over $50K revenue |
| Q2.6 | HAVING COUNT(DISTINCT order_id) > 5 | Frequent buyers (5+ orders) |

**WHERE vs HAVING (most common viva question):**
- WHERE filters rows before aggregation
- HAVING filters groups after aggregation
- You CANNOT write `WHERE AVG(discount) > 0.20` — AVG doesn't exist yet when WHERE runs

---

### Section 3 — JOIN Operations (5 queries)

| Query | Join Type | What it joins |
|---|---|---|
| Q3.1 | 4-way INNER JOIN | order_items + orders + customers + products — full transaction view |
| Q3.2 | LEFT JOIN | Customers with NO matching orders (WHERE order_id IS NULL) |
| Q3.3 | INNER JOIN | Technology products + their total revenue |
| Q3.4 | 3-way JOIN | Region + ship_mode + order metrics |
| Q3.5 | Multi-table JOIN | Corporate customers in West region |

**INNER vs LEFT JOIN:**
- INNER JOIN: only rows where both sides match
- LEFT JOIN: ALL rows from the left table, NULL where no match on right
- Q3.2 uses LEFT JOIN to find customers who never placed an order

---

### Section 4 — Subqueries (5 queries)

| Query | Subquery Type | What it does |
|---|---|---|
| Q4.1 | Subquery in WHERE | Products where product margin > overall average margin |
| Q4.2 | Derived table (FROM) | Top 10 customers — aggregate first, then rank outside |
| Q4.3 | Correlated subquery | Customers whose spend > their own region's average |
| Q4.4 | Subquery in SELECT | Each category's sales compared to cross-category average |
| Q4.5 | Derived table in JOIN | Orders with above-average number of line items |

**Correlated subquery (Q4.3) — most important to explain:**
The inner query references `c.region` from the outer query. It re-executes
for EVERY row in the outer query. This answers: "Is this customer spending
more than the average customer in THEIR OWN region?" — not the global average.
A regular subquery runs once; a correlated subquery runs N times (once per row).

---

### Section 5 — Window Functions (6 queries)

| Function | Query | What it does |
|---|---|---|
| RANK() | Q5.1 | Products ranked by sales within each category — GAPS after ties (1,1,3) |
| DENSE_RANK() | Q5.2 | Customers ranked by revenue within segment — NO gaps (1,1,2) |
| ROW_NUMBER() | Q5.3 | Unique sequential number per region — no ties allowed |
| SUM() OVER | Q5.4 | Running total of monthly sales + 3-month rolling average |
| LAG() | Q5.5 | Month-over-month change (current row vs previous row) |
| NTILE(4) | Q5.6 | Splits customers into 4 equal quartiles by spending |

**Window functions vs GROUP BY (critical concept):**
GROUP BY collapses all rows in a group into ONE result row.
Window functions keep ALL original rows and add an extra calculated column.
The PARTITION BY defines the group boundary; ORDER BY sets the ranking order.

**Running total syntax (Q5.4):**
```sql
SUM(monthly_sales) OVER (
    ORDER BY month_label
    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
)
```
"Sum everything from the very first row up to the current row."

**RANK vs DENSE_RANK — quick example:**
If two products tie at #1:
- RANK gives: 1, 1, 3 (skips 2)
- DENSE_RANK gives: 1, 1, 2 (no gap)

---

### Section 6 — RFM Analysis

RFM = Recency, Frequency, Monetary — standard marketing model to score customers.

| Dimension | SQL | Direction |
|---|---|---|
| Recency | DATEDIFF('2025-01-01', MAX(order_date)) | Lower days = better score |
| Frequency | COUNT(DISTINCT order_id) | Higher count = better score |
| Monetary | SUM(sales) | Higher spend = better score |

Each dimension scored 1–5 using NTILE(5).
Combined scores produce customer segments:

| Segment | Rule | Meaning |
|---|---|---|
| Champions | R≥4, F≥4, M≥4 | Best customers — buy often, recently, spend most |
| Loyal Customers | R≥4, F≥3 | Frequent buyers, still active |
| At Risk | R 2–3, F≥3 | Used to buy often but slowing down |
| Potential Churners | R 2–3, F<3 | Irregular, losing interest |
| Lost Customers | R<2, F<3 | Haven't bought in a long time |

Uses three CTEs (WITH clauses): rfm_base → rfm_scored → rfm_segments

---

### Section 7 — Pareto Analysis

The 80/20 principle: 20% of causes produce 80% of results.
In retail: a few products/customers drive most of the revenue.

**Key SQL technique — cumulative running total as %:**
```sql
SUM(total_sales) OVER (
    ORDER BY total_sales DESC
    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
) / grand_total * 100  AS cumulative_pct
```

**Finding:** Just 4 of 17 sub-categories (Phones, Chairs, Copiers, Storage)
contribute ~62% of total revenue.

---

### Section 8 — KPI Queries

| Query | What it produces |
|---|---|
| Q8.1 | Overall KPIs: total orders, revenue, profit, avg order value, margin % |
| Q8.2 | Year-over-year revenue growth using LAG() |
| Q8.3 | Profit margin at each discount bracket (0%, 1–10%, 11–20%, …, >40%) |
| Q8.4 | Top 5 and Bottom 5 states by profit using UNION ALL |

**Q8.3 is the most business-critical query.** It proves:
- No discount → ~19% margin
- 21–30% discount → ~4% margin
- Above 40% discount → -8% margin (loss-making)
This directly supports Recommendation #1: cap all discounts at 20%.

---

## 5. TABLEAU WORKBOOK — 9 WORKSHEETS

All worksheets connect to `superstore_orders.hyper` (flat denormalised extract).

| Sheet | Chart Type | X-axis / Cols | Y-axis / Rows | Color | Purpose |
|---|---|---|---|---|---|
| Monthly Sales Trend | Line | MONTH(order_date) | SUM(sales) | Category | Seasonal patterns, forecast |
| Sales by Sub-Category | Horizontal Bar | SUM(sales) | Sub-Category | Category | Revenue by product group |
| Sales by Region | Horizontal Bar | SUM(sales) | Region | Segment | Regional + segment breakdown |
| Discount vs Profit | Bubble/Scatter | AVG(discount) | SUM(profit) | Category | Impact of discounts on profit |
| Sub-Category Profitability | Horizontal Bar | SUM(profit) | Sub-Category | Profit/Loss flag | Winners and loss-makers |
| KPI Summary | Text/Crosstab | YEAR(order_date) | Segment | — | KPI table by year and segment |
| YoY Revenue | Bar | YEAR(order_date) | SUM(sales) | Category | Year-over-year trend |
| Pareto Chart | Bar | Sub-Category | SUM(sales) | Category | 80/20 revenue analysis |
| Customer Value Heatmap | Square/Heatmap | Region | Segment | Customer LTV (LOD) | RFM-style customer grid |

---

## 6. CALCULATED FIELDS IN TABLEAU

| Field Name | Formula | Type | Used In |
|---|---|---|---|
| Profit Margin % | `SUM([profit]) / SUM([sales])` | Table calc | KPI Summary |
| Avg Order Value | `SUM([sales]) / COUNTD([order_id])` | Table calc | KPI Summary |
| Days to Ship | `DATEDIFF('day', [order_date], [ship_date])` | Row level | Logistics |
| Profit or Loss | `IF [profit] > 0 THEN "Profit" ELSE "Loss" END` | Row level | Color on Profitability chart |
| Customer LTV | `{FIXED [customer_id] : SUM([sales])}` | LOD expression | Heatmap color |

**LOD Expression explained:**
`{FIXED [customer_id] : SUM([sales])}` — computes each customer's total lifetime
sales regardless of what filters or dimensions are in the current view.
It "fixes" the level of detail at the customer level, not the view level.
This is the key difference from a regular SUM([sales]).

---

## 7. KEY FINDINGS AND BUSINESS INSIGHTS

### Finding 1 — Discount Abuse Destroys Margins
~23% of all line items have discounts above 20%.
These orders collectively run at negative margins.
**Recommendation:** Cap all discounts at 20% → saves ~$40–60K annual profit.

### Finding 2 — Technology Drives Revenue
Technology = 23% of SKUs but 42% of revenue at 17% margin.
Furniture has the worst margin at ~7%.
**Recommendation:** Expand Technology SKU range.

### Finding 3 — Champions Are a Small, Fragile Group
Only ~63 customers (12.6%) are "Champions" yet contribute 28% of lifetime revenue.
No retention programme exists for this group.
**Recommendation:** Launch a loyalty programme targeting Champions and Loyal Customers.

### Finding 4 — Central Region Is the Growth Opportunity
West and East dominate revenue. Central shows highest YoY growth (~18%).
**Recommendation:** Increase sales investment in Central region.

### Finding 5 — Premium Shipping Overused
35% of low-value orders (< $200) in Central and South ship First Class or Same Day.
**Recommendation:** Enforce Standard Class for orders under $200.

---

## 8. KPI NUMBERS (memorise these)

| KPI | Value |
|---|---|
| Total Revenue | ~$2.3M |
| Total Profit | ~$310K |
| Overall Profit Margin | ~13.5% |
| Total Orders | 1,500 |
| Unique Customers | 500 |
| Average Order Value | ~$460 |
| Average Discount | ~18.3% |
| Technology Revenue Share | ~42% |
| Office Supplies Revenue Share | ~32% |
| Furniture Revenue Share | ~26% |
| Top region by revenue | East (~34%) |
| Fastest growing region | Central (~18% YoY) |
| Sub-categories driving 62% revenue | Phones, Chairs, Copiers, Storage |
| Top 20% customers contribute | ~72% of revenue |

---

## 9. VIVA QUICK-FIRE ANSWERS

**Q: What is a star schema?**
A central fact table (transactions) linked to dimension tables (who, what, where).
Reduces redundancy, speeds up aggregation queries.

**Q: Why use ENUM types?**
Enforces valid values at the database level. You can't insert "North" when the
valid values are East/West/Central/South.

**Q: What is the difference between WHERE and HAVING?**
WHERE filters individual rows before grouping.
HAVING filters groups after the GROUP BY runs.
You can't use aggregate functions like AVG() or SUM() in a WHERE clause.

**Q: INNER JOIN vs LEFT JOIN?**
INNER: returns only rows where both sides have a match.
LEFT: returns ALL rows from the left table; NULLs where no match on right.

**Q: What is a correlated subquery?**
A subquery that references a column from the outer query. It re-runs for every
row in the outer query, making it slower but more powerful for row-by-row comparisons.

**Q: RANK vs DENSE_RANK?**
RANK: gaps after ties — 1, 1, 3
DENSE_RANK: no gaps — 1, 1, 2

**Q: What is a window function?**
A function that calculates across a set of rows related to the current row
WITHOUT collapsing them into a single result row. Uses OVER() clause with
optional PARTITION BY and ORDER BY.

**Q: What is RFM?**
Recency (how recently did they buy?), Frequency (how often?), Monetary (how much?).
A customer scoring model used in marketing to prioritise retention effort.

**Q: What is LOD in Tableau?**
Level of Detail expression. FIXED [field] : aggregation computes an aggregate at
a specific granularity regardless of the current view's filters or dimensions.

**Q: Why use a .hyper extract instead of live MySQL in Tableau?**
Extract loads faster, works offline, no live database connection needed.
Same data as MySQL — just pre-computed and stored in Tableau's native format.

**Q: What is the Pareto principle?**
80% of results come from 20% of causes. In this project: 4 of 17 sub-categories
drive 62% of revenue. The SQL uses a running SUM() OVER window function to
calculate the cumulative percentage.

**Q: What does NTILE(5) do?**
Divides all rows into 5 equal-sized buckets based on the ORDER BY column.
Used in RFM to score each dimension from 1 (worst) to 5 (best).

**Q: Why does heavy discounting hurt profit?**
Q8.3 shows: at 0% discount margin is ~19%, at 31–40% discount margin drops
to -3%, above 40% discount it's -8%. The revenue increase from discounting does
not compensate for the margin erosion.

---

## 10. SLIDE-BY-SLIDE PPT SUMMARY

| Slide | Title | Key Content |
|---|---|---|
| 1 | Project Title | Retail Sales Dashboard, team details, tools used |
| 2 | Problem Statement | 4 business problems: discount abuse, churn risk, blind spots, regional gaps |
| 3 | Dataset Description | Schema, 4 tables, 3,331 rows, 2021–2024, Kaggle source |
| 4 | SQL Queries | Overview of 8 sections — show JOIN and window function examples |
| 5 | Tableau Dashboard | Show the worksheets and explain chart types, LOD, calculated fields |
| 6 | Key Findings | 5 findings with numbers (discount impact, Technology margin, Champions) |
| 7 | Conclusion | 6 recommendations with expected impact |

---

## 11. FILES AND THEIR PURPOSE

```
SQL_Tableau_Project/
│
├── data/
│   ├── superstore_orders.csv       ← flat denormalised source (Tableau input)
│   ├── superstore_orders.hyper     ← Tableau extract (built from CSV)
│   ├── dim_customers.csv           ← customer dimension (MySQL input)
│   ├── dim_products.csv            ← product dimension (MySQL input)
│   ├── fact_orders.csv             ← order header fact (MySQL input)
│   └── fact_order_items.csv        ← order line items fact (MySQL input)
│
├── sql/
│   └── retail_sales_analysis.sql  ← ALL SQL queries (8 sections, 30+ queries)
│
├── tableau/
│   └── Retail_Sales_Dashboard.twb ← Tableau workbook (9 worksheets)
│
├── presentation/
│   └── Project_Presentation.pptx  ← 7-slide PPT
│
├── report/
│   └── Project_Report.md          ← full written report
│
└── scripts/
    ├── generate_data.py            ← creates synthetic CSV data
    ├── load_to_mysql.py            ← loads CSVs into MySQL
    ├── create_extract.py           ← converts CSV to .hyper for Tableau
    └── generate_twb.py             ← generates the .twb skeleton
```

---

## 12. HOW TO RUN THE PROJECT (step by step)

### Step 1 — Generate the data
```bash
python3 scripts/generate_data.py
```
Creates all CSV files in the `data/` folder.

### Step 2 — Set up MySQL
Open MySQL Workbench and run ONLY Section 0 of `sql/retail_sales_analysis.sql`.
This creates the `superstore` database and all 4 tables.

### Step 3 — Load data into MySQL
```bash
python3 scripts/load_to_mysql.py
# Enter your MySQL root password when prompted
```

### Step 4 — Run SQL queries
Open `sql/retail_sales_analysis.sql` in MySQL Workbench.
Run each section (Sections 1–8) to see query results.

### Step 5 — Create Tableau extract
```bash
pip3 install pantab pandas
python3 scripts/create_extract.py
```
Creates `data/superstore_orders.hyper`.

### Step 6 — Open Tableau
Open `tableau/Retail_Sales_Dashboard.twb` in Tableau Desktop.
All 9 worksheets load automatically from the `.hyper` file.

---

*Prepared for SQL and Tableau for Data Visualization — Academic Year 2024–25*
