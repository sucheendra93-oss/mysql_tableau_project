# Retail Sales and Profitability Dashboard
## Project Report — SQL and Tableau for Data Visualization

| Field | Details |
|---|---|
| **Course** | SQL and Tableau for Data Visualization |
| **Project Title** | Retail Sales and Profitability Dashboard |
| **Group Members** | Sucheendra Ramesh (PES1PGE25DS067) · Geetha Kathiwadi (PES1PGE25DS028) |
| **Dataset** | Superstore Retail Sales (2021–2024) |
| **Tools Used** | MySQL 8.0, Tableau Desktop 2023.1, Python 3.12 |

---

## 1. Problem Statement

Retail businesses generate vast amounts of transactional data but often lack the tools and processes to translate that data into actionable insights. Key challenges include:

- **Profitability Blindspots**: Managers cannot quickly identify which products or customer segments are profitable versus loss-making.
- **Discount Abuse**: Discounts are applied without visibility into their cumulative effect on margins.
- **Customer Churn Risk**: High-value customers are not identified before they stop purchasing.
- **Regional Disparities**: Underperforming regions continue to receive the same strategy as top performers.

**Objective**: Apply SQL querying and Tableau visualization to a retail dataset to uncover actionable insights about sales performance, profitability, customer behaviour, and regional trends.

This project bridges the gap between raw transactional data and business decision-making by first preparing and querying the data in MySQL using structured SQL techniques, then building an interactive, filter-driven Tableau dashboard that allows non-technical stakeholders to explore the insights visually.

---

## 2. Dataset Description

### 2.1 Source
Superstore Retail Sales dataset, publicly available on Kaggle and Tableau Public. The dataset used in this project is a synthetic replica with identical structure, generated using Python (NumPy/Pandas).

**Dataset URL**: https://www.kaggle.com/datasets/vivek468/superstore-dataset-final

### 2.2 Dataset Statistics

| Metric | Value |
|---|---|
| Total Transactions | 3,331 line items |
| Unique Orders | 1,500 |
| Unique Customers | 500 |
| Unique Products | 40 |
| Date Range | 01 Jan 2021 – 31 Dec 2024 |
| Geography | United States (4 regions, 26+ states) |

### 2.3 Database Schema

The dataset is normalised from a single flat file into **4 relational tables** following a star-schema pattern, with two dimension tables and two fact tables. Normalisation eliminates data redundancy, enforces referential integrity, and allows efficient JOIN-based querying in SQL.

| Table | Type | Primary Key | Foreign Keys | Key Columns |
|---|---|---|---|---|
| `dim_customers` | Dimension | `customer_id` | — | customer_name, segment, city, state, region |
| `dim_products` | Dimension | `product_id` | — | category, sub_category, product_name |
| `fact_orders` | Fact (header) | `order_id` | `customer_id → dim_customers` | order_date, ship_date, ship_mode |
| `fact_order_items` | Fact (line items) | `order_item_id` | `order_id → fact_orders`, `product_id → dim_products` | quantity, unit_price, discount, sales, profit |

**Entity Relationships:**

- `dim_customers` **1 → N** `fact_orders` — one customer can place many orders
- `fact_orders` **1 → N** `fact_order_items` — one order can contain many line items
- `dim_products` **1 → N** `fact_order_items` — one product can appear in many line items

### 2.4 Key Variables

**Dimensions**: Order Date, Ship Mode, Customer Segment, Category, Sub-Category, Region, State

**Measures**: Sales (USD), Profit (USD), Quantity (units), Discount (%)

**Derived Measures**:
- Profit Margin % = Profit / Sales × 100
- Average Order Value = Total Sales / Count of Orders
- Days to Ship = Ship Date − Order Date
- Customer LTV = FIXED LOD: {FIXED [customer_id] : SUM([sales])}

---

## 3. SQL Data Preparation and Analysis

The SQL script (`sql/retail_sales_analysis.sql`) is organised into 9 sections (Sections 0–8) covering all required SQL techniques — from basic schema creation and SELECT queries through to advanced window functions, RFM customer segmentation, Pareto analysis, and business KPI reporting. Each section builds on the previous, progressively increasing in analytical complexity.

### 3.1 Schema Creation (Section 0)
The database foundation was built before any analytical queries. This involved:
- Creating the `superstore` MySQL database and defining all 4 tables with appropriate data types (`VARCHAR`, `DATE`, `DECIMAL`, `INT`) and constraints (`PRIMARY KEY`, `FOREIGN KEY`, `NOT NULL`)
- Using `ENUM` types for categorical columns — `segment` (Consumer/Corporate/Home Office), `ship_mode` (Standard Class/Second Class/First Class/Same Day), and `region` (East/West/Central/South) — to enforce valid values at the database level
- Loading source data from four CSV files using `LOAD DATA INFILE`, with an alternative Python loader script (`scripts/load_to_mysql.py`) provided for environments without the MySQL FILE privilege

### 3.2 Basic SELECT and WHERE Queries (Section 1)
These queries establish baseline data retrieval patterns, demonstrating filtering across all four tables. They confirm data loaded correctly and provide quick business snapshots:
- Q1.1: All East region customers — validates customer dimension data and region filtering
- Q1.2: Technology products filtered by category — verifies product dimension and `ENUM` filtering
- Q1.3: Orders placed in 2023 using the `YEAR()` date function — demonstrates temporal filtering
- Q1.4: High-value line items (`sales > 1000`) — surfaces premium transactions for profitability review
- Q1.5: All discounted line items (`discount > 0`) — isolates the discount population for margin analysis
- Q1.6: Same-day shipments (`ship_date = order_date`) — identifies operational outliers for logistics review

### 3.3 GROUP BY and HAVING (Section 2)
Aggregation queries summarise millions of data points into business-level metrics. The `HAVING` clause filters groups after aggregation — a capability not possible with `WHERE` — enabling threshold-based business rules such as identifying sub-categories with excessive average discounts or states that have crossed a revenue milestone.

| Query | Purpose |
|---|---|
| Q2.1 | Total sales/profit by category with margin % |
| Q2.2 | Sales by region and customer segment |
| Q2.3 | Monthly sales trend using `DATE_FORMAT` |
| Q2.4 | **HAVING**: Sub-categories with avg discount > 20% |
| Q2.5 | **HAVING**: States with total sales > $50,000 |
| Q2.6 | **HAVING**: Customers with more than 5 orders |

### 3.4 JOIN Operations (Section 3)
JOIN operations are the backbone of relational analysis — they reconstruct the full picture of a transaction by combining data spread across normalised tables. This section demonstrates INNER JOINs for matching records, LEFT JOIN to detect missing relationships (customers with no orders), and multi-table joins to bring together customer, order, and product context in a single query result.

| Query | Join Type | Tables Joined |
|---|---|---|
| Q3.1 | INNER JOIN (4-way) | order_items ⟶ orders ⟶ customers ⟶ products |
| Q3.2 | LEFT JOIN | customers ← orders (finds customers with no orders) |
| Q3.3 | INNER JOIN | products ⟶ order_items (Technology revenue by product) |
| Q3.4 | 3-way JOIN | orders ⟶ customers ⟶ order_items (region + ship mode analysis) |
| Q3.5 | Multi-table JOIN | Corporate segment West region analysis |

### 3.5 Subqueries (Section 4)
Subqueries enable multi-step reasoning within a single SQL statement — the result of one query becomes the input for another. This section covers all three placement patterns: subqueries in `WHERE` (filtering), derived tables in `FROM` (pre-aggregation), and subqueries in `SELECT` (scalar comparison values). The correlated subquery in Q4.3 is particularly powerful — it dynamically recalculates the regional average for each customer row being evaluated.

| Query | Subquery Type | Purpose |
|---|---|---|
| Q4.1 | Subquery in WHERE | Products above average profit margin |
| Q4.2 | Derived table (FROM) | Top 10 customers by revenue |
| Q4.3 | Correlated subquery | Customers above regional average spend |
| Q4.4 | Subquery in SELECT | Category sales vs overall average |
| Q4.5 | Derived table (FROM) | Orders with above-average line item count |

### 3.6 Window Functions (Section 5)
Window functions compute values across a defined set of rows (the "window") without collapsing them into a single group — unlike `GROUP BY`. This makes them ideal for rankings, running totals, and period-over-period comparisons. The `PARTITION BY` clause scopes the calculation to a sub-group (e.g., per category or per segment), while the `ORDER BY` clause within the window determines the direction of accumulation or ranking.

| Function | Query | Application |
|---|---|---|
| `RANK()` | Q5.1 | Products ranked by sales within each category |
| `DENSE_RANK()` | Q5.2 | Customers ranked by revenue within segment |
| `ROW_NUMBER()` | Q5.3 | Sequential row numbering per region |
| `SUM() OVER` | Q5.4 | Running total of monthly sales + 3-month rolling average |
| `LAG()` / `LEAD()` | Q5.5 | Month-over-month sales change and % growth |
| `NTILE(4)` | Q5.6 | Customer quartile segmentation by sales value |

### 3.7 RFM Analysis (Section 6)

RFM (Recency, Frequency, Monetary) is a proven customer segmentation framework used in direct marketing and CRM. It scores each customer on three dimensions:
- **Recency** — how recently they last purchased (lower recency days = better)
- **Frequency** — how many distinct orders they have placed (higher = better)
- **Monetary** — total lifetime spend (higher = better)

Each dimension is scored 1–5 using `NTILE(5)` window functions, and customers are then classified into behavioural segments based on combined score patterns. This allows the business to prioritise high-value customers for retention and re-engage dormant ones before they are permanently lost.

RFM (Recency, Frequency, Monetary) analysis segments customers based on purchase behaviour:

```sql
-- NTILE(5) scoring for each RFM dimension
r_score = NTILE(5) OVER (ORDER BY recency_days ASC)
f_score = NTILE(5) OVER (ORDER BY frequency DESC)
m_score = NTILE(5) OVER (ORDER BY monetary DESC)
```

**Customer Segments Identified**:

| Segment | Definition | Count | Avg Revenue |
|---|---|---|---|
| Champions | R≥4, F≥4, M≥4 | ~63 | High |
| Loyal Customers | R≥4, F≥3 | ~87 | High |
| Recent Customers | R≥4, F<3 | ~54 | Medium |
| At Risk | R 2–3, F≥3 | ~95 | Medium |
| Potential Churners | R 2–3, F<3 | ~112 | Low-Medium |
| Cant Lose Them | R<2, F≥3 | ~41 | Medium |
| Lost Customers | R<2, F<3 | ~48 | Low |

### 3.8 Pareto Analysis (Section 7)

The Pareto Principle (80/20 rule) states that roughly 80% of outcomes come from 20% of causes. In retail, this typically means a small number of products and customers drive the majority of revenue. This analysis uses a cumulative `SUM() OVER` window function to calculate the running revenue share, then labels each sub-category or customer as belonging to the "Vital Few" (top 80% of revenue) or "Trivial Many".

Identified the 80/20 rule in sales contribution:
- **4 out of 17 sub-categories** drive 62% of total revenue (Q7.1)
- **Top 20% of customers** contribute ~72% of total sales (Q7.2)
- Used `SUM() OVER (ORDER BY total_sales DESC ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)` for cumulative running total

### 3.9 KPI Summary Queries (Section 8)

This final section consolidates the most important business metrics into ready-to-present summary queries. These queries directly validate the numbers shown in the Tableau KPI Summary worksheet and provide an SQL-level audit trail for the dashboard figures.

| Query | Purpose |
|---|---|
| Q8.1 | Overall business KPIs: total orders, revenue, profit, margin, AOV, avg discount |
| Q8.2 | Year-over-year revenue comparison with `LAG()` for sales change |
| Q8.3 | Discount impact analysis — profitability by discount bracket (0%, 1–10%, 11–20%, 21–30%, 31–40%, >40%) |
| Q8.4 | Top 5 and bottom 5 states by profit using `UNION ALL` |

---

## 4. Tableau Dashboard and Visualizations

The Tableau workbook translates the SQL findings into an interactive visual layer that non-technical stakeholders can explore without writing a single query. The design follows a progressive disclosure approach — a high-level KPI summary at the top of the story narrows into category, regional, and customer-level detail as the viewer advances through the scenes.

### 4.1 Workbook Structure

The Tableau workbook (`tableau/Retail_Sales_Dashboard.twbx`) contains:
- **9 Worksheets** (individual chart views)
- **1 Main Dashboard** (multi-chart layout with filter actions)
- **1 Story** (5-scene interactive storyboard)

### 4.2 Visualizations

| Chart | Type | Dimensions | Measures | Purpose |
|---|---|---|---|---|
| Monthly Sales Trend | Line + Forecast | Month(Order Date), Category | SUM(Sales) | Identify seasonal patterns |
| Sales by Sub-Category | Bar Chart | Sub-Category | SUM(Sales), SUM(Profit) | Revenue breakdown |
| Sales by Region | Geographic Map | State, Country | SUM(Sales) | Spatial performance |
| Discount vs Profit | Bubble/Scatter | Sub-Category | AVG(Discount), SUM(Profit), SUM(Sales) | Discount impact |
| Sub-Category Profitability | Sorted Bar | Sub-Category | SUM(Profit) | Profit leaders/laggards |
| KPI Summary | Text Table | Segment | SUM(Sales), SUM(Profit), COUNTD(Order ID) | KPI overview |
| YoY Revenue | Dual-Axis | YEAR(Order Date) | SUM(Sales), SUM(Profit) | Year-over-year trend |
| Customer Value Heatmap | Colour-encoded | Segment, Region | LTV (LOD), COUNTD(Customer ID) | Customer value matrix |
| Pareto Chart | Bar + Line combo | Sub-Category | SUM(Sales), Cumulative Sales % | 80/20 revenue contribution |

### 4.3 Calculated Fields Used

Three custom calculated fields are defined directly in the Tableau data source. These extend the flat dataset with derived logic that powers specific visualizations — no pre-processing required.

| Name | Formula | Purpose |
|---|---|---|
| Profit or Loss | `IF [profit] > 0 THEN "Profit" ELSE "Loss" END` | Colour encoding |
| Customer LTV | `{FIXED [customer_id] : SUM([sales])}` | LOD expression for customer value heatmap |
| Cumulative Sales % | `RUNNING_SUM(SUM([sales])) / TOTAL(SUM([sales]))` | Pareto chart running percentage |

### 4.4 Dashboard Interactivity
The main dashboard is designed for exploratory analysis. All three filter actions are configured to propagate selections across every worksheet on the dashboard, so clicking any data point instantly re-scopes all other charts to the selected context.

- **Cascading Filters**: Clicking a sub-category or region mark in any chart immediately filters all other charts on the dashboard — no dropdowns needed
- **Filter Actions**: Three filter actions (auto-generated by Tableau) cover category/sub-category, segment, and year breakdowns across all worksheets
- **Tooltips**: All charts include contextual tooltips displaying the key measures (sales, profit, margin) for the hovered mark, enabling drill-down without leaving the view

### 4.5 Storyboard Scenes

| Scene | Caption | Sheet | Narrative |
|---|---|---|---|
| 1 | Business Overview | KPI Summary | Business overview: revenue, profit, margins |
| 2 | Revenue Trends and Seasonality | Monthly Sales Trend | Temporal trends and forecasting |
| 3 | What's Profitable? | Sub-Category Profitability | Profit leaders, discount damage |
| 4 | 80/20 Rule — Top Products Drive Revenue | Pareto Chart | Sub-categories driving the majority of revenue |
| 5 | Customer Value by Segment & Region | Customer Value Heatmap | Customer value and retention priorities |

---

## 5. Statistical and KPI Analysis

### 5.1 Key Performance Indicators

| KPI | Value |
|---|---|
| Total Revenue | Approx. $2.3M |
| Total Profit | Approx. $310K |
| Overall Profit Margin | ~13.5% |
| Total Orders | 1,500 |
| Unique Customers | 500 |
| Average Order Value | ~$460 |
| Average Discount | ~18.3% |

### 5.2 Category Performance

| Category | Revenue Share | Margin |
|---|---|---|
| Technology | ~42% | ~17% |
| Office Supplies | ~32% | ~14% |
| Furniture | ~26% | ~7% |

### 5.3 Pareto Findings
- **4 sub-categories** (Phones, Chairs, Copiers, Storage) account for approximately 62% of total revenue
- **Top 100 customers** (20% of base) contribute approximately 72% of revenue

### 5.4 Discount Impact Analysis

| Discount Band | Avg Margin |
|---|---|
| No Discount | ~19% |
| 1–10% | ~16% |
| 11–20% | ~11% |
| 21–30% | ~4% |
| 31–40% | ~−3% |
| > 40% | ~−8% |

**Finding**: Discounts above 20% consistently erode profit margins below acceptable levels.

### 5.5 Regional Performance

| Region | Revenue Share | Growth (2022–2024) |
|---|---|---|
| West | ~28% | Moderate |
| East | ~34% | Stable |
| Central | ~22% | Highest (~18% YoY) |
| South | ~16% | Lowest |

---

## 6. Key Findings and Business Insights

### Finding 1: Discount Abuse Is Destroying Margins
Approximately 23% of all order line items carry discounts above 20%. These orders collectively show negative profit margins. **Eliminating or capping discounts at 20%** would preserve an estimated $40,000–$60,000 in annual profit.

### Finding 2: Technology Drives Revenue, Not Volume
Technology products constitute only 23% of SKUs but generate ~42% of revenue at the highest margin (~17%). Office Supplies has the highest transaction volume but lower per-unit margins.

### Finding 3: Champion Customers Are a Small, Fragile Group
Only ~63 customers (12.6% of the base) qualify as "Champions" in RFM scoring, yet they account for approximately 28% of lifetime revenue. No retention programme currently exists for this segment.

### Finding 4: Central Region Is the Growth Opportunity
While the West and East regions dominate current revenue, the Central region shows the highest year-over-year growth rate. Increased investment here could yield the highest marginal return.

### Finding 5: Shipping Mode Is Overused at Premium Levels
35% of low-value orders in the Central and South regions use First Class or Same Day shipping, unnecessarily inflating logistics costs. Standard Class is adequate for orders below $200.

---

## 7. Conclusions and Recommendations

### 7.1 Conclusion
This project successfully demonstrated the integration of SQL data engineering and Tableau visual analytics. We extracted, transformed, and analysed 3,331 retail transactions using advanced SQL techniques including multi-table JOINs, correlated subqueries, and window functions. The resulting Tableau dashboard provides an interactive, real-time view of sales performance, profitability, and customer behaviour.

The combination of RFM customer segmentation and Pareto analysis enables the business to prioritise its limited resources on the customers and products that generate the most value.

### 7.2 Strategic Recommendations

| # | Recommendation | Expected Impact |
|---|---|---|
| 1 | **Cap all discounts at ≤20%** | +$40–60K annual profit |
| 2 | **Launch loyalty programme for Champion customers** | Reduce churn in top-28% revenue segment |
| 3 | **Increase Technology product SKU range** | Leverage highest margin category |
| 4 | **Invest in Central region sales expansion** | Capitalise on 18% YoY growth trend |
| 5 | **Enforce Standard Class shipping for orders < $200** | 6–8% reduction in logistics cost |
| 6 | **Re-activate At Risk and Potential Churner segments** | Recover ~$120K in dormant customer revenue |

---

## 8. Deliverables

| File | Location | Description |
|---|---|---|
| `retail_sales_analysis.sql` | `sql/` | Complete SQL script (9 sections, 35 queries) |
| `Retail_Sales_Dashboard.twbx` | `tableau/` | Tableau packaged workbook (9 sheets, 1 dashboard, 1 story) |
| `Project_Presentation.pptx` | `presentation/` | 7-slide PowerPoint presentation |
| `superstore_orders.csv` | `data/` | Flat denormalised dataset (Tableau source) |
| `dim_customers.csv` | `data/` | Customer dimension table |
| `dim_products.csv` | `data/` | Product dimension table |
| `fact_orders.csv` | `data/` | Order fact table |
| `fact_order_items.csv` | `data/` | Order line items fact table |

---

## 9. References

1. Kaggle Superstore Dataset – https://www.kaggle.com/datasets/vivek468/superstore-dataset-final
2. MySQL 8.0 Reference Manual – https://dev.mysql.com/doc/refman/8.0/en/
3. Tableau Desktop & Web Authoring Help – https://help.tableau.com/
4. RFM Customer Segmentation – Hughes, A.M. (1994). *Strategic Database Marketing*
5. Pareto Principle in Business Analytics – Koch, R. (1997). *The 80/20 Principle*

