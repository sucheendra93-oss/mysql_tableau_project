-- =============================================================================
-- Retail Sales and Profitability Analysis
-- Course  : SQL and Tableau for Data Visualization
-- Dataset : Superstore Retail Sales (2021–2024)
-- Database: MySQL 8.0+
-- =============================================================================

-- ─────────────────────────────────────────────────────────────────────────────
-- SECTION 0 : SCHEMA SETUP
-- ─────────────────────────────────────────────────────────────────────────────

CREATE DATABASE IF NOT EXISTS superstore;
USE superstore;

-- Drop tables in dependency order
DROP TABLE IF EXISTS fact_order_items;
DROP TABLE IF EXISTS fact_orders;
DROP TABLE IF EXISTS dim_products;
DROP TABLE IF EXISTS dim_customers;

-- Customer dimension
CREATE TABLE dim_customers (
    customer_id   VARCHAR(10)  PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    segment       ENUM('Consumer','Corporate','Home Office') NOT NULL,
    city          VARCHAR(60),
    state         VARCHAR(60),
    postal_code   CHAR(5),
    country       VARCHAR(50)  DEFAULT 'United States',
    region        ENUM('East','West','Central','South') NOT NULL
);

-- Product dimension
CREATE TABLE dim_products (
    product_id   VARCHAR(10)  PRIMARY KEY,
    category     ENUM('Furniture','Office Supplies','Technology') NOT NULL,
    sub_category VARCHAR(50)  NOT NULL,
    product_name VARCHAR(200) NOT NULL
);

-- Order header
CREATE TABLE fact_orders (
    order_id    VARCHAR(12)  PRIMARY KEY,
    order_date  DATE         NOT NULL,
    ship_date   DATE         NOT NULL,
    ship_mode   ENUM('Standard Class','Second Class','First Class','Same Day') NOT NULL,
    customer_id VARCHAR(10)  NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES dim_customers(customer_id)
);

-- Order line items
CREATE TABLE fact_order_items (
    order_item_id VARCHAR(12)    PRIMARY KEY,
    order_id      VARCHAR(12)    NOT NULL,
    product_id    VARCHAR(10)    NOT NULL,
    quantity      INT            NOT NULL,
    unit_price    DECIMAL(10,2)  NOT NULL,
    discount      DECIMAL(4,2)   DEFAULT 0.00,
    sales         DECIMAL(12,2)  NOT NULL,
    profit        DECIMAL(12,2)  NOT NULL,
    FOREIGN KEY (order_id)    REFERENCES fact_orders(order_id),
    FOREIGN KEY (product_id)  REFERENCES dim_products(product_id)
);

-- ─────────────────────────────────────────────────────────────────────────────
-- DATA LOADING
-- Recommended: use the Python loader (simpler, no LOAD DATA permissions needed):
--   pip3 install mysql-connector-python --break-system-packages
--   python3 scripts/load_to_mysql.py
--
-- Alternative: LOAD DATA INFILE (requires MySQL FILE privilege + local-infile ON)
--   Update the paths below to your absolute data directory, then run.
-- ─────────────────────────────────────────────────────────────────────────────

-- UPDATE THESE PATHS before using LOAD DATA:
SET @data_dir = '/Users/sucheendra/Personal/PESIT/SQL_Tableau_Project/data';

SET GLOBAL local_infile = 1;

LOAD DATA LOCAL INFILE '/Users/sucheendra/Personal/PESIT/SQL_Tableau_Project/data/dim_customers.csv'
    INTO TABLE dim_customers
    FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
    LINES TERMINATED BY '\r\n'
    IGNORE 1 ROWS
    (customer_id, customer_name, segment, city, state, postal_code, country, region);

LOAD DATA LOCAL INFILE '/Users/sucheendra/Personal/PESIT/SQL_Tableau_Project/data/dim_products.csv'
    INTO TABLE dim_products
    FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
    LINES TERMINATED BY '\r\n'
    IGNORE 1 ROWS
    (product_id, category, sub_category, product_name, @lo, @hi, @margin);

LOAD DATA LOCAL INFILE '/Users/sucheendra/Personal/PESIT/SQL_Tableau_Project/data/fact_orders.csv'
    INTO TABLE fact_orders
    FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
    LINES TERMINATED BY '\r\n'
    IGNORE 1 ROWS
    (order_id, order_date, ship_date, ship_mode, customer_id);

LOAD DATA LOCAL INFILE '/Users/sucheendra/Personal/PESIT/SQL_Tableau_Project/data/fact_order_items.csv'
    INTO TABLE fact_order_items
    FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
    LINES TERMINATED BY '\r\n'
    IGNORE 1 ROWS
    (order_item_id, order_id, product_id, quantity, unit_price, discount, sales, profit);


-- ─────────────────────────────────────────────────────────────────────────────
-- SECTION 1 : BASIC SELECT QUERIES
-- ─────────────────────────────────────────────────────────────────────────────

-- Q1.1  All customers in the East region
SELECT customer_id, customer_name, segment, city, state
FROM   dim_customers
WHERE  region = 'East'
ORDER BY customer_name;

-- Q1.2  All Technology products
SELECT product_id, category, sub_category, product_name
FROM   dim_products
WHERE  category = 'Technology'
ORDER BY sub_category, product_name;

-- Q1.3  Orders placed in 2023
SELECT order_id, order_date, ship_date, ship_mode
FROM   fact_orders
WHERE  YEAR(order_date) = 2023
ORDER BY order_date DESC;

-- Q1.4  High-value order line items (sales > $1000)
SELECT order_item_id, order_id, product_id, quantity, sales, profit
FROM   fact_order_items
WHERE  sales > 1000
ORDER BY sales DESC;

-- Q1.5  Orders with any discount applied
SELECT order_item_id, order_id, product_id, discount, sales, profit
FROM   fact_order_items
WHERE  discount > 0
ORDER BY discount DESC;

-- Q1.6  Orders that shipped on the same day they were placed
SELECT order_id, order_date, ship_date, ship_mode
FROM   fact_orders
WHERE  ship_date = order_date;


-- ─────────────────────────────────────────────────────────────────────────────
-- SECTION 2 : AGGREGATION – GROUP BY AND HAVING
-- ─────────────────────────────────────────────────────────────────────────────

-- Q2.1  Total sales and profit by category
SELECT   p.category,
         COUNT(DISTINCT o.order_id)     AS total_orders,
         SUM(oi.quantity)               AS total_units_sold,
         ROUND(SUM(oi.sales),   2)      AS total_sales,
         ROUND(SUM(oi.profit),  2)      AS total_profit,
         ROUND(SUM(oi.profit) / NULLIF(SUM(oi.sales),0) * 100, 2) AS profit_margin_pct
FROM     fact_order_items  oi
JOIN     dim_products      p  ON oi.product_id = p.product_id
JOIN     fact_orders       o  ON oi.order_id   = o.order_id
GROUP BY p.category
ORDER BY total_sales DESC;

-- Q2.2  Sales and profit by region and segment
SELECT   c.region,
         c.segment,
         ROUND(SUM(oi.sales),  2) AS total_sales,
         ROUND(SUM(oi.profit), 2) AS total_profit
FROM     fact_order_items  oi
JOIN     fact_orders       o  ON oi.order_id   = o.order_id
JOIN     dim_customers     c  ON o.customer_id = c.customer_id
GROUP BY c.region, c.segment
ORDER BY c.region, total_sales DESC;

-- Q2.3  Monthly sales trend (year-month)
SELECT   YEAR(o.order_date)              AS order_year,
         MONTH(o.order_date)             AS order_month,
         DATE_FORMAT(o.order_date,'%Y-%m') AS month_label,
         ROUND(SUM(oi.sales),  2)        AS monthly_sales,
         ROUND(SUM(oi.profit), 2)        AS monthly_profit
FROM     fact_order_items oi
JOIN     fact_orders      o ON oi.order_id = o.order_id
GROUP BY YEAR(o.order_date), MONTH(o.order_date), DATE_FORMAT(o.order_date,'%Y-%m')
ORDER BY order_year, order_month;

-- Q2.4  Sub-categories with average discount > 20% (HAVING clause)
SELECT   p.sub_category,
         COUNT(*)                            AS line_items,
         ROUND(AVG(oi.discount) * 100, 1)   AS avg_discount_pct,
         ROUND(SUM(oi.sales),  2)            AS total_sales,
         ROUND(SUM(oi.profit), 2)            AS total_profit
FROM     fact_order_items oi
JOIN     dim_products     p ON oi.product_id = p.product_id
GROUP BY p.sub_category
HAVING   AVG(oi.discount) > 0.20
ORDER BY avg_discount_pct DESC;

-- Q2.5  States with total sales exceeding $50,000
SELECT   c.state,
         c.region,
         ROUND(SUM(oi.sales),  2) AS total_sales,
         ROUND(SUM(oi.profit), 2) AS total_profit
FROM     fact_order_items  oi
JOIN     fact_orders       o  ON oi.order_id   = o.order_id
JOIN     dim_customers     c  ON o.customer_id = c.customer_id
GROUP BY c.state, c.region
HAVING   SUM(oi.sales) > 50000
ORDER BY total_sales DESC;

-- Q2.6  Customers who placed more than 5 orders
SELECT   c.customer_id,
         c.customer_name,
         c.segment,
         COUNT(DISTINCT o.order_id) AS total_orders,
         ROUND(SUM(oi.sales),  2)   AS lifetime_sales,
         ROUND(SUM(oi.profit), 2)   AS lifetime_profit
FROM     dim_customers     c
JOIN     fact_orders       o  ON c.customer_id = o.customer_id
JOIN     fact_order_items  oi ON o.order_id    = oi.order_id
GROUP BY c.customer_id, c.customer_name, c.segment
HAVING   COUNT(DISTINCT o.order_id) > 5
ORDER BY total_orders DESC;


-- ─────────────────────────────────────────────────────────────────────────────
-- SECTION 3 : JOIN OPERATIONS
-- ─────────────────────────────────────────────────────────────────────────────

-- Q3.1  INNER JOIN – Full order details (order + customer + product)
SELECT   o.order_id,
         o.order_date,
         o.ship_mode,
         c.customer_name,
         c.segment,
         c.region,
         p.category,
         p.sub_category,
         p.product_name,
         oi.quantity,
         oi.discount,
         ROUND(oi.sales,  2) AS sales,
         ROUND(oi.profit, 2) AS profit
FROM     fact_order_items  oi
INNER JOIN fact_orders     o  ON oi.order_id   = o.order_id
INNER JOIN dim_customers   c  ON o.customer_id = c.customer_id
INNER JOIN dim_products    p  ON oi.product_id = p.product_id
ORDER BY o.order_date DESC
LIMIT 100;

-- Q3.2  LEFT JOIN – Customers who have never placed an order
SELECT   c.customer_id,
         c.customer_name,
         c.segment,
         c.region
FROM     dim_customers  c
LEFT JOIN fact_orders   o ON c.customer_id = o.customer_id
WHERE    o.order_id IS NULL;

-- Q3.3  INNER JOIN – Technology products with their total revenue
SELECT   p.product_id,
         p.product_name,
         p.sub_category,
         COUNT(oi.order_item_id)      AS times_ordered,
         SUM(oi.quantity)             AS units_sold,
         ROUND(SUM(oi.sales),  2)     AS total_sales,
         ROUND(SUM(oi.profit), 2)     AS total_profit
FROM     dim_products     p
INNER JOIN fact_order_items oi ON p.product_id = oi.product_id
WHERE    p.category = 'Technology'
GROUP BY p.product_id, p.product_name, p.sub_category
ORDER BY total_sales DESC;

-- Q3.4  Three-way JOIN – Regional performance by ship mode
SELECT   c.region,
         o.ship_mode,
         COUNT(DISTINCT o.order_id)   AS total_orders,
         ROUND(SUM(oi.sales),  2)     AS total_sales,
         ROUND(AVG(DATEDIFF(o.ship_date, o.order_date)), 1) AS avg_ship_days
FROM     fact_orders       o
JOIN     dim_customers     c  ON o.customer_id = c.customer_id
JOIN     fact_order_items  oi ON o.order_id    = oi.order_id
GROUP BY c.region, o.ship_mode
ORDER BY c.region, total_sales DESC;

-- Q3.5  Self-referencing insight – Corporate customers in the West region
SELECT   c.customer_name,
         c.city,
         c.state,
         COUNT(DISTINCT o.order_id)  AS orders,
         ROUND(SUM(oi.sales), 2)     AS revenue
FROM     dim_customers    c
JOIN     fact_orders      o  ON c.customer_id = o.customer_id
JOIN     fact_order_items oi ON o.order_id    = oi.order_id
WHERE    c.segment = 'Corporate'
  AND    c.region  = 'West'
GROUP BY c.customer_id, c.customer_name, c.city, c.state
ORDER BY revenue DESC;


-- ─────────────────────────────────────────────────────────────────────────────
-- SECTION 4 : SUBQUERIES
-- ─────────────────────────────────────────────────────────────────────────────

-- Q4.1  Subquery in WHERE – Products above average profit margin
SELECT   product_id, product_name, category, sub_category
FROM     dim_products
WHERE    product_id IN (
    SELECT   product_id
    FROM     fact_order_items
    GROUP BY product_id
    HAVING   SUM(profit) / NULLIF(SUM(sales), 0) >
             (SELECT SUM(profit) / NULLIF(SUM(sales), 0) FROM fact_order_items)
);

-- Q4.2  Subquery in FROM (derived table) – Top 10 customers by revenue
SELECT   cust_stats.customer_name,
         cust_stats.segment,
         cust_stats.region,
         cust_stats.total_orders,
         cust_stats.total_sales,
         cust_stats.total_profit
FROM (
    SELECT   c.customer_name,
             c.segment,
             c.region,
             COUNT(DISTINCT o.order_id)   AS total_orders,
             ROUND(SUM(oi.sales),  2)     AS total_sales,
             ROUND(SUM(oi.profit), 2)     AS total_profit
    FROM     dim_customers     c
    JOIN     fact_orders       o  ON c.customer_id = o.customer_id
    JOIN     fact_order_items  oi ON o.order_id    = oi.order_id
    GROUP BY c.customer_id, c.customer_name, c.segment, c.region
) AS cust_stats
ORDER BY cust_stats.total_sales DESC
LIMIT 10;

-- Q4.3  Correlated subquery – Customers whose spending > regional average
SELECT   c.customer_name, c.segment, c.region,
         ROUND(SUM(oi.sales), 2) AS customer_sales
FROM     dim_customers     c
JOIN     fact_orders       o  ON c.customer_id = o.customer_id
JOIN     fact_order_items  oi ON o.order_id    = oi.order_id
GROUP BY c.customer_id, c.customer_name, c.segment, c.region
HAVING   SUM(oi.sales) > (
    SELECT AVG(regional_sales)
    FROM (
        SELECT   c2.region,
                 SUM(oi2.sales) AS regional_sales
        FROM     dim_customers     c2
        JOIN     fact_orders       o2  ON c2.customer_id = o2.customer_id
        JOIN     fact_order_items  oi2 ON o2.order_id    = oi2.order_id
        WHERE    c2.region = c.region
        GROUP BY c2.customer_id
    ) AS region_avg
)
ORDER BY customer_sales DESC;

-- Q4.4  Subquery in SELECT – Compare each category sales to overall average
SELECT   category,
         ROUND(category_sales, 2)                                  AS category_sales,
         ROUND((SELECT AVG(cat_s) FROM
                    (SELECT SUM(oi.sales) AS cat_s FROM fact_order_items oi
                     JOIN dim_products p ON oi.product_id = p.product_id
                     GROUP BY p.category) sub), 2)                 AS avg_category_sales,
         ROUND(category_sales -
               (SELECT AVG(cat_s) FROM
                    (SELECT SUM(oi.sales) AS cat_s FROM fact_order_items oi
                     JOIN dim_products p ON oi.product_id = p.product_id
                     GROUP BY p.category) sub), 2)                 AS diff_from_avg
FROM (
    SELECT   p.category,
             SUM(oi.sales) AS category_sales
    FROM     fact_order_items oi
    JOIN     dim_products     p ON oi.product_id = p.product_id
    GROUP BY p.category
) AS cat_totals
ORDER BY category_sales DESC;

-- Q4.5  Subquery – Orders with above-average number of line items
SELECT   o.order_id,
         o.order_date,
         c.customer_name,
         c.segment,
         item_counts.num_items,
         ROUND(item_counts.order_sales, 2) AS order_sales
FROM     fact_orders   o
JOIN     dim_customers c ON o.customer_id = c.customer_id
JOIN (
    SELECT   order_id,
             COUNT(*)        AS num_items,
             SUM(sales)      AS order_sales
    FROM     fact_order_items
    GROUP BY order_id
    HAVING   COUNT(*) > (SELECT AVG(cnt) FROM (
                             SELECT COUNT(*) AS cnt
                             FROM   fact_order_items
                             GROUP BY order_id) t)
) AS item_counts ON o.order_id = item_counts.order_id
ORDER BY item_counts.num_items DESC;


-- ─────────────────────────────────────────────────────────────────────────────
-- SECTION 5 : WINDOW FUNCTIONS
-- ─────────────────────────────────────────────────────────────────────────────

-- Q5.1  RANK() – Products ranked by total sales within each category
SELECT   p.category,
         p.sub_category,
         p.product_name,
         ROUND(SUM(oi.sales),  2)  AS total_sales,
         ROUND(SUM(oi.profit), 2)  AS total_profit,
         RANK() OVER (
             PARTITION BY p.category
             ORDER BY SUM(oi.sales) DESC
         )                          AS sales_rank
FROM     fact_order_items  oi
JOIN     dim_products      p ON oi.product_id = p.product_id
GROUP BY p.category, p.sub_category, p.product_name
ORDER BY p.category, sales_rank;

-- Q5.2  DENSE_RANK() – Customers ranked by revenue within each segment
SELECT   c.segment,
         c.customer_name,
         c.region,
         ROUND(SUM(oi.sales), 2)  AS total_sales,
         DENSE_RANK() OVER (
             PARTITION BY c.segment
             ORDER BY SUM(oi.sales) DESC
         )                         AS revenue_rank
FROM     dim_customers     c
JOIN     fact_orders       o  ON c.customer_id = o.customer_id
JOIN     fact_order_items  oi ON o.order_id    = oi.order_id
GROUP BY c.segment, c.customer_id, c.customer_name, c.region
ORDER BY c.segment, revenue_rank;

-- Q5.3  ROW_NUMBER() – Unique sequential row number per region
SELECT   c.region,
         c.customer_name,
         c.segment,
         ROUND(SUM(oi.sales), 2)  AS total_sales,
         ROW_NUMBER() OVER (
             PARTITION BY c.region
             ORDER BY SUM(oi.sales) DESC
         )                         AS row_num
FROM     dim_customers     c
JOIN     fact_orders       o  ON c.customer_id = o.customer_id
JOIN     fact_order_items  oi ON o.order_id    = oi.order_id
GROUP BY c.region, c.customer_id, c.customer_name, c.segment
ORDER BY c.region, row_num;

-- Q5.4  Running Total (cumulative sales) by month using SUM() OVER
SELECT   month_label,
         monthly_sales,
         ROUND(SUM(monthly_sales) OVER (
             ORDER BY month_label
             ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
         ), 2)                                     AS running_total_sales,
         ROUND(AVG(monthly_sales) OVER (
             ORDER BY month_label
             ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
         ), 2)                                     AS rolling_3m_avg_sales
FROM (
    SELECT   DATE_FORMAT(o.order_date, '%Y-%m') AS month_label,
             ROUND(SUM(oi.sales), 2)             AS monthly_sales
    FROM     fact_order_items oi
    JOIN     fact_orders      o ON oi.order_id = o.order_id
    GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
) monthly
ORDER BY month_label;

-- Q5.5  LAG() / LEAD() – Month-over-month sales change
SELECT   month_label,
         monthly_sales,
         LAG(monthly_sales)  OVER (ORDER BY month_label) AS prev_month_sales,
         ROUND(monthly_sales -
               LAG(monthly_sales) OVER (ORDER BY month_label), 2)        AS mom_change,
         ROUND((monthly_sales -
                LAG(monthly_sales) OVER (ORDER BY month_label)) /
                NULLIF(LAG(monthly_sales) OVER (ORDER BY month_label), 0) * 100,
               1)                                                        AS mom_pct_change
FROM (
    SELECT   DATE_FORMAT(o.order_date, '%Y-%m') AS month_label,
             ROUND(SUM(oi.sales), 2)             AS monthly_sales
    FROM     fact_order_items oi
    JOIN     fact_orders      o ON oi.order_id = o.order_id
    GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
) monthly
ORDER BY month_label;

-- Q5.6  NTILE(4) – Quartile segmentation of customers by sales
SELECT   customer_name,
         segment,
         ROUND(total_sales, 2) AS total_sales,
         NTILE(4) OVER (ORDER BY total_sales DESC) AS quartile,
         CASE NTILE(4) OVER (ORDER BY total_sales DESC)
             WHEN 1 THEN 'Top 25%'
             WHEN 2 THEN 'Upper Middle'
             WHEN 3 THEN 'Lower Middle'
             WHEN 4 THEN 'Bottom 25%'
         END                   AS value_tier
FROM (
    SELECT   c.customer_id,
             c.customer_name,
             c.segment,
             SUM(oi.sales) AS total_sales
    FROM     dim_customers     c
    JOIN     fact_orders       o  ON c.customer_id = o.customer_id
    JOIN     fact_order_items  oi ON o.order_id    = oi.order_id
    GROUP BY c.customer_id, c.customer_name, c.segment
) cust_sales
ORDER BY total_sales DESC;


-- ─────────────────────────────────────────────────────────────────────────────
-- SECTION 6 : BUSINESS ANALYTICS – RFM ANALYSIS
-- ─────────────────────────────────────────────────────────────────────────────

-- Q6.1  RFM Base Scores
WITH rfm_base AS (
    SELECT   c.customer_id,
             c.customer_name,
             c.segment,
             c.region,
             DATEDIFF('2025-01-01', MAX(o.order_date)) AS recency_days,
             COUNT(DISTINCT o.order_id)                AS frequency,
             ROUND(SUM(oi.sales), 2)                   AS monetary
    FROM     dim_customers     c
    JOIN     fact_orders       o  ON c.customer_id = o.customer_id
    JOIN     fact_order_items  oi ON o.order_id    = oi.order_id
    GROUP BY c.customer_id, c.customer_name, c.segment, c.region
),
rfm_scored AS (
    SELECT *,
           NTILE(5) OVER (ORDER BY recency_days ASC)  AS r_score,
           NTILE(5) OVER (ORDER BY frequency    DESC) AS f_score,
           NTILE(5) OVER (ORDER BY monetary     DESC) AS m_score
    FROM rfm_base
),
rfm_segments AS (
    SELECT *,
           CONCAT(r_score, f_score, m_score)          AS rfm_cell,
           (r_score + f_score + m_score)               AS rfm_total,
           CASE
               WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
               WHEN r_score >= 4 AND f_score >= 3                   THEN 'Loyal Customers'
               WHEN r_score >= 4 AND f_score < 3                    THEN 'Recent Customers'
               WHEN r_score BETWEEN 2 AND 3 AND f_score >= 3        THEN 'At Risk'
               WHEN r_score BETWEEN 2 AND 3 AND f_score < 3         THEN 'Potential Churners'
               WHEN r_score < 2 AND f_score >= 3                    THEN 'Cant Lose Them'
               ELSE                                                       'Lost Customers'
           END                                         AS rfm_segment
    FROM rfm_scored
)
SELECT   rfm_segment,
         COUNT(*)                              AS customer_count,
         ROUND(AVG(recency_days), 0)           AS avg_recency_days,
         ROUND(AVG(frequency),    1)           AS avg_frequency,
         ROUND(AVG(monetary),     2)           AS avg_monetary,
         ROUND(SUM(monetary),     2)           AS total_revenue
FROM     rfm_segments
GROUP BY rfm_segment
ORDER BY total_revenue DESC;


-- ─────────────────────────────────────────────────────────────────────────────
-- SECTION 7 : BUSINESS ANALYTICS – PARETO (80/20) ANALYSIS
-- ─────────────────────────────────────────────────────────────────────────────

-- Q7.1  Pareto – sub-categories contributing to 80% of revenue
WITH sub_cat_sales AS (
    SELECT   p.sub_category,
             ROUND(SUM(oi.sales), 2) AS total_sales
    FROM     fact_order_items  oi
    JOIN     dim_products      p ON oi.product_id = p.product_id
    GROUP BY p.sub_category
),
ranked AS (
    SELECT *,
           SUM(total_sales) OVER ()                                          AS grand_total,
           SUM(total_sales) OVER (ORDER BY total_sales DESC
                                  ROWS BETWEEN UNBOUNDED PRECEDING
                                  AND CURRENT ROW)                           AS cumulative_sales,
           RANK() OVER (ORDER BY total_sales DESC)                           AS rnk
    FROM sub_cat_sales
)
SELECT   sub_category,
         total_sales,
         ROUND(total_sales / grand_total * 100, 2)          AS pct_of_total,
         ROUND(cumulative_sales / grand_total * 100, 2)     AS cumulative_pct,
         CASE WHEN cumulative_sales / grand_total <= 0.80
              THEN 'Top 80% Revenue'
              ELSE 'Remaining 20%' END                      AS pareto_group
FROM     ranked
ORDER BY rnk;

-- Q7.2  Pareto – customers contributing to 80% of revenue
WITH cust_revenue AS (
    SELECT   c.customer_id,
             c.customer_name,
             c.segment,
             ROUND(SUM(oi.sales), 2) AS total_sales
    FROM     dim_customers     c
    JOIN     fact_orders       o  ON c.customer_id = o.customer_id
    JOIN     fact_order_items  oi ON o.order_id    = oi.order_id
    GROUP BY c.customer_id, c.customer_name, c.segment
),
ranked AS (
    SELECT *,
           SUM(total_sales) OVER ()                           AS grand_total,
           SUM(total_sales) OVER (ORDER BY total_sales DESC
                                  ROWS BETWEEN UNBOUNDED PRECEDING
                                  AND CURRENT ROW)            AS cumulative_sales
    FROM cust_revenue
)
SELECT   customer_name,
         segment,
         total_sales,
         ROUND(cumulative_sales / grand_total * 100, 2) AS cumulative_pct,
         CASE WHEN cumulative_sales / grand_total <= 0.80
              THEN 'Vital Few'
              ELSE 'Trivial Many' END                    AS pareto_group
FROM     ranked
ORDER BY total_sales DESC
LIMIT 50;


-- ─────────────────────────────────────────────────────────────────────────────
-- SECTION 8 : KPI SUMMARY QUERIES
-- ─────────────────────────────────────────────────────────────────────────────

-- Q8.1  Overall business KPIs
SELECT
    COUNT(DISTINCT o.order_id)                           AS total_orders,
    COUNT(DISTINCT o.customer_id)                        AS unique_customers,
    COUNT(oi.order_item_id)                              AS total_line_items,
    ROUND(SUM(oi.sales),  2)                             AS total_revenue,
    ROUND(SUM(oi.profit), 2)                             AS total_profit,
    ROUND(SUM(oi.profit) / SUM(oi.sales) * 100, 2)      AS overall_profit_margin_pct,
    ROUND(SUM(oi.sales)  / COUNT(DISTINCT o.order_id), 2) AS avg_order_value,
    ROUND(AVG(oi.discount) * 100, 2)                    AS avg_discount_pct
FROM   fact_orders      o
JOIN   fact_order_items oi ON o.order_id = oi.order_id;

-- Q8.2  Year-over-year revenue comparison
SELECT   YEAR(o.order_date)              AS year,
         ROUND(SUM(oi.sales),  2)        AS total_sales,
         ROUND(SUM(oi.profit), 2)        AS total_profit,
         COUNT(DISTINCT o.order_id)      AS total_orders,
         ROUND(SUM(oi.sales) -
               LAG(SUM(oi.sales)) OVER (ORDER BY YEAR(o.order_date)), 2) AS yoy_sales_change
FROM     fact_order_items oi
JOIN     fact_orders      o ON oi.order_id = o.order_id
GROUP BY YEAR(o.order_date)
ORDER BY year;

-- Q8.3  Discount impact analysis – profitability by discount bracket
SELECT   CASE
             WHEN oi.discount = 0.00 THEN 'No Discount'
             WHEN oi.discount <= 0.10 THEN '1–10%'
             WHEN oi.discount <= 0.20 THEN '11–20%'
             WHEN oi.discount <= 0.30 THEN '21–30%'
             WHEN oi.discount <= 0.40 THEN '31–40%'
             ELSE '> 40%'
         END                                                 AS discount_band,
         COUNT(*)                                            AS line_items,
         ROUND(SUM(oi.sales),  2)                           AS total_sales,
         ROUND(SUM(oi.profit), 2)                           AS total_profit,
         ROUND(SUM(oi.profit) / NULLIF(SUM(oi.sales),0) * 100, 2) AS profit_margin_pct
FROM     fact_order_items oi
GROUP BY discount_band
ORDER BY MIN(oi.discount);

-- Q8.4  Top 5 and bottom 5 states by profit
(
    SELECT 'Top 5'    AS group_label,
           c.state,
           c.region,
           ROUND(SUM(oi.profit), 2) AS total_profit
    FROM   dim_customers c
    JOIN   fact_orders      o  ON c.customer_id = o.customer_id
    JOIN   fact_order_items oi ON o.order_id    = oi.order_id
    GROUP BY c.state, c.region
    ORDER BY total_profit DESC
    LIMIT 5
)
UNION ALL
(
    SELECT 'Bottom 5' AS group_label,
           c.state,
           c.region,
           ROUND(SUM(oi.profit), 2) AS total_profit
    FROM   dim_customers c
    JOIN   fact_orders      o  ON c.customer_id = o.customer_id
    JOIN   fact_order_items oi ON o.order_id    = oi.order_id
    GROUP BY c.state, c.region
    ORDER BY total_profit ASC
    LIMIT 5
);

-- =============================================================================
-- END OF SCRIPT
-- =============================================================================
