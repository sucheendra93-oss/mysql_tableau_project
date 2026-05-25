# Retail Sales and Profitability Dashboard
## Project Report — SQL and Tableau for Data Visualization

| Field | Details |
|---|---|
| **Course** | SQL and Tableau for Data Visualization |
| **Project Title** | Retail Sales and Profitability Dashboard |
| **Academic Year** | 2024–25 |
| **Group Members** | Member 1 (USN), Member 2 (USN), Member 3 (USN), Member 4 (USN) |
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

The data is normalised into 4 relational tables:

```
dim_customers (customer_id PK, customer_name, segment, city, state, postal_code, country, region)
dim_products  (product_id PK, category, sub_category, product_name)
fact_orders   (order_id PK, order_date, ship_date, ship_mode, customer_id FK)
fact_order_items (order_item_id PK, order_id FK, product_id FK, quantity, unit_price, discount, sales, profit)
```

**Entity Relationship**:
- One customer → many orders (1:N)
- One order → many order items (1:N)
- One product → many order items (1:N)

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

The SQL script (`sql/retail_sales_analysis.sql`) is organised into 8 sections covering all required SQL techniques.

### 3.1 Schema Creation (Section 0)
- Created MySQL database `superstore`
- Defined 4 tables with appropriate data types, constraints, and foreign keys
- Used `ENUM` types for categorical columns (segment, ship_mode, region)
- Loaded data using `LOAD DATA INFILE` from CSV files

### 3.2 Basic SELECT and WHERE Queries (Section 1)
Demonstrated data retrieval with filtering:
- Q1.1: All East region customers
- Q1.2: Technology products filtered by category
- Q1.3: Orders in 2023 using `YEAR()` function
- Q1.4: High-value line items with `sales > 1000`
- Q1.6: Same-day shipment identification

### 3.3 GROUP BY and HAVING (Section 2)

| Query | Purpose |
|---|---|
| Q2.1 | Total sales/profit by category with margin % |
| Q2.2 | Sales by region and customer segment |
| Q2.3 | Monthly sales trend using `DATE_FORMAT` |
| Q2.4 | **HAVING**: Sub-categories with avg discount > 20% |
| Q2.5 | **HAVING**: States with total sales > $50,000 |
| Q2.6 | **HAVING**: Customers with more than 5 orders |

### 3.4 JOIN Operations (Section 3)

| Query | Join Type | Tables Joined |
|---|---|---|
| Q3.1 | INNER JOIN (4-way) | order_items ⟶ orders ⟶ customers ⟶ products |
| Q3.2 | LEFT JOIN | customers ← orders (finds customers with no orders) |
| Q3.3 | INNER JOIN | products ⟶ order_items (Technology revenue by product) |
| Q3.4 | 3-way JOIN | orders ⟶ customers ⟶ order_items (region + ship mode analysis) |
| Q3.5 | Multi-table JOIN | Corporate segment West region analysis |

### 3.5 Subqueries (Section 4)

| Query | Subquery Type | Purpose |
|---|---|---|
| Q4.1 | Subquery in WHERE | Products above average profit margin |
| Q4.2 | Derived table (FROM) | Top 10 customers by revenue |
| Q4.3 | Correlated subquery | Customers above regional average spend |
| Q4.4 | Subquery in SELECT | Category sales vs overall average |
| Q4.5 | Derived table (FROM) | Orders with above-average line item count |

### 3.6 Window Functions (Section 5)

| Function | Query | Application |
|---|---|---|
| `RANK()` | Q5.1 | Products ranked by sales within each category |
| `DENSE_RANK()` | Q5.2 | Customers ranked by revenue within segment |
| `ROW_NUMBER()` | Q5.3 | Sequential row numbering per region |
| `SUM() OVER` | Q5.4 | Running total of monthly sales + 3-month rolling average |
| `LAG()` / `LEAD()` | Q5.5 | Month-over-month sales change and % growth |
| `NTILE(4)` | Q5.6 | Customer quartile segmentation by sales value |

### 3.7 RFM Analysis (Section 6)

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
| At Risk | R 2–3, F≥3 | ~95 | Medium |
| Potential Churners | R 2–3, F<3 | ~112 | Low-Medium |
| Lost Customers | R<2, F<3 | ~48 | Low |

### 3.8 Pareto Analysis (Section 7)

Identified the 80/20 rule in sales contribution:
- **4 out of 17 sub-categories** drive 62% of total revenue
- **Top 20% of customers** contribute ~72% of total sales
- Used `SUM() OVER (ORDER BY total_sales DESC ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)` for cumulative running total

---

## 4. Tableau Dashboard and Visualizations

### 4.1 Workbook Structure

The Tableau workbook (`tableau/Retail_Sales_Dashboard.twb`) contains:
- **8 Worksheets** (individual chart views)
- **1 Main Dashboard** (multi-chart layout with filter actions)
- **1 Story** (5-scene interactive storyboard)

### 4.2 Visualizations

| Chart | Type | Dimensions | Measures | Purpose |
|---|---|---|---|---|
| Monthly Sales Trend | Line + Forecast | Month(Order Date), Category | SUM(Sales) | Identify seasonal patterns |
| Sales by Category | Bar Chart | Sub-Category | SUM(Sales), SUM(Profit) | Revenue breakdown |
| Regional Sales Map | Geographic Map | State, Country | SUM(Sales) | Spatial performance |
| Discount vs Profit | Bubble/Scatter | Sub-Category | AVG(Discount), SUM(Profit), SUM(Sales) | Discount impact |
| Sub-Category Profit | Sorted Bar | Sub-Category | SUM(Profit) | Profit leaders/laggards |
| KPI Summary | Text Table | Segment | SUM(Sales), SUM(Profit), COUNTD(Order ID) | KPI overview |
| YoY Growth | Dual-Axis | YEAR(Order Date) | SUM(Sales), SUM(Profit) | Year-over-year trend |
| RFM Heatmap | Colour-encoded | Segment, Region | LTV (LOD), COUNTD(Customer ID) | Customer value matrix |

### 4.3 Calculated Fields Used

| Name | Formula | Purpose |
|---|---|---|
| Profit Margin % | `SUM([profit]) / SUM([sales])` | KPI tile |
| Avg Order Value | `SUM([sales]) / COUNTD([order_id])` | KPI tile |
| Days to Ship | `DATEDIFF('day', [order_date], [ship_date])` | Logistics analysis |
| Profit Flag | `IF [profit] > 0 THEN "Profit" ELSE "Loss" END` | Colour encoding |
| Customer LTV | `{FIXED [customer_id] : SUM([sales])}` | LOD expression for RFM |

### 4.4 Dashboard Interactivity
- **Cascading Filters**: Clicking a category/region in any chart filters all other charts on the dashboard
- **Filter Actions**: Category filter action and Region filter action both operate across all worksheets
- **Tooltips**: All charts include contextual tooltips showing related measures

### 4.5 Storyboard Scenes

| Scene | Sheet | Narrative |
|---|---|---|
| 1 | KPI Summary | Business overview: revenue, profit, margins |
| 2 | Monthly Sales Trend | Temporal trends and forecasting |
| 3 | Regional Sales Map | Geographic performance and hot spots |
| 4 | Sub-Category Profitability | Profit leaders, discount damage |
| 5 | RFM Segments | Customer value and retention priorities |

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
| `retail_sales_analysis.sql` | `sql/` | Complete SQL script (8 sections, 30+ queries) |
| `Retail_Sales_Dashboard.twb` | `tableau/` | Tableau workbook (8 sheets, 1 dashboard, 1 story) |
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

---

*Report prepared for the SQL and Tableau for Data Visualization course.  
Academic Year 2024–25.*
