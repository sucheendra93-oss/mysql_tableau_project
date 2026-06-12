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

## Overview

This project applies SQL data preparation and Tableau-based visual analytics to a retail sales dataset in order to uncover insights on sales performance, profitability, customer behaviour, and regional trends [cite:1]. The report shows how structured querying, relational modelling, KPI analysis, and dashboard design can support better retail decision-making [cite:1].

## Problem Statement

Retail businesses generate large volumes of transactional data, but managers often lack clear visibility into which products, customers, and regions actually drive profit [cite:1]. The main business issues identified in this project are profitability blindspots, discount abuse, customer churn risk, and regional underperformance [cite:1].

The project objective is to use SQL querying and Tableau visualization to transform raw transactional records into actionable business intelligence [cite:1]. This includes identifying profitable categories, understanding discount impact, segmenting customers by value, and highlighting geographic trends [cite:1].

## Dataset and Schema

The project is based on the Superstore Retail Sales dataset, using a synthetic replica with the same structure as the public source dataset [cite:1]. It contains 3,331 line items across 1,500 orders, 500 customers, and 40 products, covering the period from 1 January 2021 to 31 December 2024 [cite:1].

The dataset is normalized into four relational tables: `dim_customers`, `dim_products`, `fact_orders`, and `fact_order_items` [cite:1]. These tables support standard analytical relationships, including one-to-many links from customers to orders, orders to order items, and products to order items [cite:1].

| Metric | Value |
|---|---|
| Total Transactions | 3,331 line items [cite:1] |
| Unique Orders | 1,500 [cite:1] |
| Unique Customers | 500 [cite:1] |
| Unique Products | 40 [cite:1] |
| Date Range | 01 Jan 2021 – 31 Dec 2024 [cite:1] |
| Geography | United States, 4 regions and 26+ states [cite:1] |

### Derived Measures

The analysis uses several derived measures to improve business interpretation, including Profit Margin %, Average Order Value, Days to Ship, and Customer Lifetime Value [cite:1]. These measures connect operational activity with financial and customer-level performance indicators [cite:1].

## SQL Analysis

The SQL component is organized into eight sections that cover schema creation, filtering, aggregation, joins, subqueries, window functions, RFM segmentation, and Pareto analysis [cite:1]. This structure demonstrates both foundational and advanced SQL techniques in a business analytics setting [cite:1].

| Section | Focus | Examples |
|---|---|---|
| 1 | SELECT and WHERE | Region filters, product filters, high-value items [cite:1] |
| 2 | GROUP BY and HAVING | Category profitability, monthly trends, high-discount sub-categories [cite:1] |
| 3 | JOINs | Multi-table order, customer, and product analysis [cite:1] |
| 4 | Subqueries | Above-average margin products and top customers [cite:1] |
| 5 | Window Functions | Ranking, rolling averages, month-over-month change [cite:1] |
| 6 | RFM Analysis | Customer segmentation by recency, frequency, and monetary value [cite:1] |
| 7 | Pareto Analysis | Revenue concentration by sub-category and customer base [cite:1] |

### RFM Segmentation

RFM analysis classifies customers using NTILE-based scoring for recency, frequency, and monetary value [cite:1]. The report identifies Champions, Loyal Customers, At Risk, Potential Churners, and Lost Customers as the major behavioural segments [cite:1].

| Segment | Definition | Count | Revenue Level |
|---|---|---|---|
| Champions | R≥4, F≥4, M≥4 | ~63 [cite:1] | High [cite:1] |
| Loyal Customers | R≥4, F≥3 | ~87 [cite:1] | High [cite:1] |
| At Risk | R 2–3, F≥3 | ~95 [cite:1] | Medium [cite:1] |
| Potential Churners | R 2–3, F<3 | ~112 [cite:1] | Low-Medium [cite:1] |
| Lost Customers | R<2, F<3 | ~48 [cite:1] | Low [cite:1] |

### Pareto Analysis

The analysis shows that only 4 out of 17 sub-categories generate about 62% of total revenue, and the top 20% of customers contribute around 72% of total sales [cite:1]. This confirms strong revenue concentration and supports targeted business prioritization [cite:1].

## Tableau Dashboard

The Tableau workbook includes 8 worksheets, 1 main dashboard, and 1 five-scene story for narrative analysis [cite:1]. The visual design combines trend analysis, geographic views, profitability comparisons, KPI summaries, and customer value segmentation [cite:1].

| Visualization | Type | Purpose |
|---|---|---|
| Monthly Sales Trend | Line with forecast | Identify seasonality and trend shifts [cite:1] |
| Sales by Category | Bar chart | Compare revenue and profit across sub-categories [cite:1] |
| Regional Sales Map | Geographic map | Show state-wise and regional performance [cite:1] |
| Discount vs Profit | Scatter/Bubble | Examine the effect of discounting on profitability [cite:1] |
| Sub-Category Profit | Sorted bar | Highlight top and bottom profit contributors [cite:1] |
| KPI Summary | Text table | Present segment-level KPIs [cite:1] |
| YoY Growth | Dual-axis chart | Compare yearly sales and profit growth [cite:1] |
| RFM Heatmap | Colour-encoded grid | Display customer value and retention priorities [cite:1] |

Dashboard interactivity is implemented using cascading filters, worksheet-wide filter actions, and contextual tooltips [cite:1]. This allows users to move from a high-level overview to focused investigation without leaving the dashboard [cite:1].

## KPI Findings

The project reports approximately $2.3 million in total revenue and about $310,000 in total profit, producing an overall profit margin near 13.5% [cite:1]. It also records 1,500 total orders, 500 unique customers, an average order value of roughly $460, and an average discount of about 18.3% [cite:1].

| KPI | Value |
|---|---|
| Total Revenue | Approx. $2.3M [cite:1] |
| Total Profit | Approx. $310K [cite:1] |
| Overall Profit Margin | ~13.5% [cite:1] |
| Total Orders | 1,500 [cite:1] |
| Unique Customers | 500 [cite:1] |
| Average Order Value | ~$460 [cite:1] |
| Average Discount | ~18.3% [cite:1] |

### Category Performance

Technology is the strongest-performing category, contributing around 42% of revenue at an estimated 17% margin, while Furniture contributes around 26% of revenue at only about 7% margin [cite:1]. Office Supplies sits between the two, with approximately 32% revenue share and about 14% margin [cite:1].

| Category | Revenue Share | Margin |
|---|---|---|
| Technology | ~42% [cite:1] | ~17% [cite:1] |
| Office Supplies | ~32% [cite:1] | ~14% [cite:1] |
| Furniture | ~26% [cite:1] | ~7% [cite:1] |

### Discount Impact

The analysis shows a steady decline in average margin as discount levels rise, with margins turning negative beyond the 30% discount band [cite:1]. The project concludes that discounts above 20% consistently damage profitability below acceptable levels [cite:1].

| Discount Band | Avg Margin |
|---|---|
| No Discount | ~19% [cite:1] |
| 1–10% | ~16% [cite:1] |
| 11–20% | ~11% [cite:1] |
| 21–30% | ~4% [cite:1] |
| 31–40% | ~−3% [cite:1] |
| > 40% | ~−8% [cite:1] |

### Regional Performance

The East region contributes the largest share of revenue at roughly 34%, while the Central region shows the highest growth rate at about 18% year over year from 2022 to 2024 [cite:1]. The South region contributes the smallest revenue share and appears to lag the other regions in growth [cite:1].

| Region | Revenue Share | Growth (2022–2024) |
|---|---|---|
| West | ~28% [cite:1] | Moderate [cite:1] |
| East | ~34% [cite:1] | Stable [cite:1] |
| Central | ~22% [cite:1] | Highest (~18% YoY) [cite:1] |
| South | ~16% [cite:1] | Lowest [cite:1] |

## Business Insights

The first major insight is that discount abuse is destroying margins, with around 23% of order line items discounted above 20% and collectively showing negative profitability [cite:1]. The report estimates that capping discounts at 20% could preserve $40,000 to $60,000 in annual profit [cite:1].

The second insight is that Technology drives revenue more than volume, generating about 42% of revenue while representing only 23% of SKUs [cite:1]. This makes Technology the category with the strongest combination of concentration and profitability [cite:1].

The third insight is that Champion customers form a small but important group, with only about 63 customers accounting for roughly 28% of lifetime revenue [cite:1]. The absence of a retention program for this segment creates a clear strategic risk [cite:1].

The fourth insight is that the Central region offers the best growth opportunity, even though East and West currently dominate revenue [cite:1]. Its stronger year-over-year growth suggests that added commercial focus there may produce the highest marginal return [cite:1].

The fifth insight is that premium shipping is being overused for low-value orders, especially in the Central and South regions [cite:1]. The report states that 35% of low-value orders in these regions use First Class or Same Day shipping, which raises avoidable logistics costs [cite:1].

## Recommendations

The report proposes six strategic recommendations based on the analysis [cite:1]. These recommendations link directly to the measurable patterns observed in pricing, customer concentration, category performance, regional growth, and shipping behaviour [cite:1].

| # | Recommendation | Expected Impact |
|---|---|---|
| 1 | Cap all discounts at ≤20% | +$40–60K annual profit [cite:1] |
| 2 | Launch loyalty programme for Champion customers | Reduce churn in top-28% revenue segment [cite:1] |
| 3 | Increase Technology product SKU range | Leverage highest-margin category [cite:1] |
| 4 | Invest in Central region sales expansion | Capitalise on 18% YoY growth trend [cite:1] |
| 5 | Enforce Standard Class shipping for orders below $200 | Reduce logistics cost by 6–8% [cite:1] |
| 6 | Re-activate At Risk and Potential Churner segments | Recover about $120K in dormant revenue [cite:1] |

## Deliverables

The project deliverables include a SQL script, Tableau workbook, PowerPoint presentation, and multiple CSV data files used for loading and visualization [cite:1]. Together, these files document the full analytical workflow from raw data preparation to dashboard storytelling [cite:1].

| File | Location | Description |
|---|---|---|
| `retail_sales_analysis.sql` | `sql/` | Complete SQL script with 8 sections and 30+ queries [cite:1] |
| `Retail_Sales_Dashboard.twb` | `tableau/` | Tableau workbook with 8 sheets, 1 dashboard, and 1 story [cite:1] |
| `Project_Presentation.pptx` | `presentation/` | 7-slide presentation [cite:1] |
| `superstore_orders.csv` | `data/` | Flat denormalised Tableau source file [cite:1] |
| `dim_customers.csv` | `data/` | Customer dimension table [cite:1] |
| `dim_products.csv` | `data/` | Product dimension table [cite:1] |
| `fact_orders.csv` | `data/` | Order fact table [cite:1] |
| `fact_order_items.csv` | `data/` | Order item fact table [cite:1] |

## Conclusion

This project demonstrates how SQL and Tableau can be combined to convert retail transaction data into business intelligence that supports pricing, customer retention, regional planning, and operational efficiency [cite:1]. Its strongest contribution lies in connecting advanced SQL analysis with an interactive dashboard that makes the findings actionable for decision-makers [cite:1].
