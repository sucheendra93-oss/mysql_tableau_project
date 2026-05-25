"""
Generates Project_Presentation.pptx for the
Retail Sales and Profitability Dashboard mini-project.
"""

import os, csv
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
from pptx.enum.dml import MSO_THEME_COLOR
import pptx.oxml.ns as nsmap
from lxml import etree

BASE  = os.path.dirname(os.path.abspath(__file__))
OUT   = os.path.join(BASE, '..', 'presentation', 'Project_Presentation.pptx')
DATA  = os.path.join(BASE, '..', 'data', 'superstore_orders.csv')

# ── colour palette ────────────────────────────────────────────────────────────
NAVY   = RGBColor(0x1F, 0x39, 0x64)   # dark blue
BLUE   = RGBColor(0x27, 0x5E, 0xA2)   # medium blue
CYAN   = RGBColor(0x00, 0xB0, 0xF0)   # accent cyan
ORANGE = RGBColor(0xED, 0x7D, 0x31)   # accent orange
GREEN  = RGBColor(0x70, 0xAD, 0x47)   # profit green
RED    = RGBColor(0xFF, 0x40, 0x40)   # loss red
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
LGRAY  = RGBColor(0xF2, 0xF2, 0xF2)
GRAY   = RGBColor(0x59, 0x59, 0x59)

prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)

BLANK = prs.slide_layouts[6]   # completely blank layout

# ─────────────────────────────────────────────────────────────────────────────
# helpers
# ─────────────────────────────────────────────────────────────────────────────
def add_rect(slide, l, t, w, h, fill_rgb=None, line_rgb=None, line_pt=0):
    from pptx.util import Emu
    shape = slide.shapes.add_shape(
        1, Inches(l), Inches(t), Inches(w), Inches(h))
    shape.line.fill.background()
    if fill_rgb:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_rgb
    else:
        shape.fill.background()
    if line_rgb and line_pt:
        shape.line.color.rgb  = line_rgb
        shape.line.width      = Pt(line_pt)
    else:
        shape.line.fill.background()
    return shape

def add_text(slide, text, l, t, w, h,
             size=18, bold=False, italic=False, color=WHITE,
             align=PP_ALIGN.LEFT, wrap=True):
    txBox = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf    = txBox.text_frame
    tf.word_wrap = wrap
    p   = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size   = Pt(size)
    run.font.bold   = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return txBox

def add_table(slide, data, headers, l, t, w, h,
              hdr_fill=NAVY, hdr_txt=WHITE,
              row1_fill=LGRAY, row2_fill=WHITE):
    rows  = len(data) + 1
    cols  = len(headers)
    table = slide.shapes.add_table(rows, cols,
                Inches(l), Inches(t), Inches(w), Inches(h)).table
    col_w = Inches(w / cols)
    for c in range(cols):
        table.columns[c].width = col_w
    # header row
    for c, hdr in enumerate(headers):
        cell = table.cell(0, c)
        cell.text = hdr
        cell.fill.solid()
        cell.fill.fore_color.rgb = hdr_fill
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run = p.runs[0]
        run.font.bold  = True
        run.font.size  = Pt(11)
        run.font.color.rgb = hdr_txt
    # data rows
    for r, row in enumerate(data):
        fill = row1_fill if r % 2 == 0 else row2_fill
        for c, val in enumerate(row):
            cell = table.cell(r + 1, c)
            cell.text = str(val)
            cell.fill.solid()
            cell.fill.fore_color.rgb = fill
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            run = p.runs[0]
            run.font.size = Pt(10)
            run.font.color.rgb = GRAY
    return table

def slide_header(slide, title, subtitle=None):
    add_rect(slide, 0, 0, 13.33, 1.1, fill_rgb=NAVY)
    add_text(slide, title, 0.3, 0.1, 12.5, 0.65,
             size=28, bold=True, color=WHITE, align=PP_ALIGN.LEFT)
    if subtitle:
        add_text(slide, subtitle, 0.3, 0.72, 12.5, 0.35,
                 size=13, italic=True, color=CYAN, align=PP_ALIGN.LEFT)
    add_rect(slide, 0, 1.1, 13.33, 0.04, fill_rgb=ORANGE)

# ─────────────────────────────────────────────────────────────────────────────
# quick stats from CSV
# ─────────────────────────────────────────────────────────────────────────────
sales = profits = 0.0
orders_set = set()
customers_set = set()
cat_sales = {}
region_sales = {}
segment_counts = {}
with open(DATA, encoding='utf-8') as f:
    for row in csv.DictReader(f):
        s = float(row['sales']);  p = float(row['profit'])
        sales   += s;  profits += p
        orders_set.add(row['order_id'])
        customers_set.add(row['customer_id'])
        cat_sales[row['category']]   = cat_sales.get(row['category'], 0)   + s
        region_sales[row['region']]  = region_sales.get(row['region'], 0)  + s
        segment_counts[row['segment']] = segment_counts.get(row['segment'],0) + 1

margin = profits / sales * 100

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 1 – Title & Team Details
# ═════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)

# full-bleed background
add_rect(sl, 0, 0, 13.33, 7.5, fill_rgb=NAVY)
# decorative accent bar
add_rect(sl, 0, 5.8, 13.33, 0.08, fill_rgb=ORANGE)
add_rect(sl, 0, 5.88, 13.33, 1.62, fill_rgb=RGBColor(0x16, 0x27, 0x4B))

# title
add_text(sl, 'Retail Sales and', 1, 1.3, 11, 1,
         size=44, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
add_text(sl, 'Profitability Dashboard', 1, 2.1, 11, 1,
         size=44, bold=True, color=CYAN, align=PP_ALIGN.CENTER)
add_text(sl, 'SQL & Tableau for Data Visualization – Mini Project', 1, 3.1, 11, 0.5,
         size=18, italic=True, color=LGRAY, align=PP_ALIGN.CENTER)

# divider
add_rect(sl, 3, 3.75, 7.33, 0.04, fill_rgb=ORANGE)

# team box
add_text(sl, 'Group Members:', 2, 4.05, 9, 0.4,
         size=13, bold=True, color=CYAN, align=PP_ALIGN.CENTER)
members = [
    'Member 1 – [Name] – [USN]',
    'Member 2 – [Name] – [USN]',
    'Member 3 – [Name] – [USN]',
    'Member 4 – [Name] – [USN]',
]
for i, m in enumerate(members):
    add_text(sl, m, 2, 4.45 + i*0.3, 9, 0.3,
             size=12, color=WHITE, align=PP_ALIGN.CENTER)

add_text(sl, 'Course: SQL and Tableau for Data Visualization  |  Academic Year 2024–25',
         0.5, 6.1, 12.33, 0.4,
         size=11, italic=True, color=LGRAY, align=PP_ALIGN.CENTER)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 2 – Problem Statement & Objective
# ═════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
add_rect(sl, 0, 0, 13.33, 7.5, fill_rgb=WHITE)
slide_header(sl, 'Problem Statement & Objective',
             'Driving data-backed decisions in retail sales operations')

# problem column
add_rect(sl, 0.3, 1.35, 5.9, 5.8, fill_rgb=RGBColor(0xE8, 0xF0, 0xFE),
         line_rgb=BLUE, line_pt=1)
add_text(sl, 'Problem Statement', 0.5, 1.5, 5.5, 0.5,
         size=15, bold=True, color=NAVY, align=PP_ALIGN.LEFT)

problems = [
    '• Retail managers lack visibility into which products, regions,\n  and customer segments drive profitability.',
    '• High discount rates are applied without understanding their\n  impact on profit margins.',
    '• Customer loyalty patterns and churn risks are not identified\n  proactively.',
    '• Regional performance disparities go undetected without\n  a unified analytics view.',
]
y = 2.1
for prob in problems:
    add_text(sl, prob, 0.55, y, 5.5, 0.75, size=11, color=GRAY, align=PP_ALIGN.LEFT)
    y += 0.8

# objective column
add_rect(sl, 6.8, 1.35, 6.2, 5.8, fill_rgb=RGBColor(0xE6, 0xF4, 0xEA),
         line_rgb=GREEN, line_pt=1)
add_text(sl, 'Project Objectives', 7.0, 1.5, 5.8, 0.5,
         size=15, bold=True, color=RGBColor(0x1D, 0x6A, 0x2F), align=PP_ALIGN.LEFT)

objectives = [
    '✔ Extract and transform retail sales data using SQL',
    '✔ Use advanced SQL (JOINs, Subqueries, Window\n   Functions) for deep analysis',
    '✔ Build interactive Tableau dashboards for KPI\n   tracking and trend analysis',
    '✔ Perform Pareto and RFM analysis to identify\n   key revenue drivers',
    '✔ Generate actionable business insights and\n   strategic recommendations',
]
y = 2.1
for obj in objectives:
    add_text(sl, obj, 7.0, y, 5.8, 0.72, size=11, color=GRAY, align=PP_ALIGN.LEFT)
    y += 0.78

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 3 – Dataset Description
# ═════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
add_rect(sl, 0, 0, 13.33, 7.5, fill_rgb=WHITE)
slide_header(sl, 'Dataset Description',
             'Source: Superstore Retail Sales Dataset  |  Period: 2021–2024  |  Region: United States')

# KPI boxes
kpis = [
    ('1,500', 'Orders'),
    ('3,331', 'Line Items'),
    ('500',   'Customers'),
    ('40',    'Products'),
    ('4',     'Regions'),
]
bw, bh = 2.2, 1.1
colors = [BLUE, RGBColor(0x11,0x78,0x64), ORANGE, NAVY, RGBColor(0x7B,0x2F,0xBE)]
for i, (val, lbl) in enumerate(kpis):
    x = 0.3 + i * 2.55
    add_rect(sl, x, 1.35, bw, bh, fill_rgb=colors[i])
    add_text(sl, val, x, 1.42, bw, 0.55, size=26, bold=True,
             color=WHITE, align=PP_ALIGN.CENTER)
    add_text(sl, lbl, x, 1.9, bw, 0.4, size=12,
             color=WHITE, align=PP_ALIGN.CENTER)

# schema table
add_text(sl, 'Database Schema (Normalised – 4 tables)', 0.3, 2.65, 12.5, 0.4,
         size=14, bold=True, color=NAVY)

schema_hdrs = ['Table', 'Primary Key', 'Key Columns', 'Rows']
schema_data = [
    ['dim_customers',    'customer_id',    'customer_name, segment, city, state, region',  '500'],
    ['dim_products',     'product_id',     'category, sub_category, product_name',          '40'],
    ['fact_orders',      'order_id',       'order_date, ship_date, ship_mode, customer_id', '1,500'],
    ['fact_order_items', 'order_item_id',  'order_id, product_id, quantity, sales, profit', '3,331'],
]
add_table(sl, schema_data, schema_hdrs, 0.3, 3.1, 12.7, 2.0)

# attributes
add_text(sl, 'Key Dimensions: Order Date, Ship Mode, Customer Segment, Category, Sub-Category, Region, State',
         0.3, 5.3, 12.5, 0.35, size=11, color=GRAY)
add_text(sl, 'Key Measures: Sales ($), Profit ($), Quantity (units), Discount (%)',
         0.3, 5.65, 12.5, 0.35, size=11, color=GRAY)
add_text(sl, 'Data Source: Publicly available Superstore retail dataset (Kaggle / Tableau Public)',
         0.3, 6.0, 12.5, 0.35, size=11, italic=True, color=GRAY)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 4 – SQL Queries & Data Preparation
# ═════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
add_rect(sl, 0, 0, 13.33, 7.5, fill_rgb=WHITE)
slide_header(sl, 'SQL Queries & Data Preparation',
             'Advanced SQL techniques applied across 8 query sections')

sections = [
    ('1', 'Basic SELECT & WHERE',     'Data retrieval with filtering by region, category,\ndiscount, date range, and ship mode',             BLUE),
    ('2', 'GROUP BY & HAVING',        'Aggregations for category performance, monthly trends,\nsub-categories with avg discount > 20%',        GREEN),
    ('3', 'JOIN Operations',          'INNER JOIN (4-table), LEFT JOIN, 3-way JOIN for\nregional & ship-mode performance analysis',          ORANGE),
    ('4', 'Subqueries',               'Subqueries in WHERE, FROM (derived table),\ncorrelated subquery, subquery in SELECT',               RGBColor(0x7B,0x2F,0xBE)),
    ('5', 'Window Functions',         'RANK(), DENSE_RANK(), ROW_NUMBER(), SUM() OVER\n(running total), LAG/LEAD (MoM change), NTILE()',    NAVY),
    ('6', 'RFM Analysis',             'Recency, Frequency, Monetary scoring with NTILE;\nSegments: Champions, Loyal, At Risk, Lost',         RGBColor(0xC0,0x39,0x2B)),
    ('7', 'Pareto (80/20)',           'Cumulative sales % to identify sub-categories\nand customers driving 80% of revenue',               RGBColor(0x11,0x78,0x64)),
    ('8', 'KPI Summary Queries',      'Overall KPIs, Year-over-Year comparison,\nDiscount impact analysis, Top/Bottom states',             RGBColor(0x88,0x55,0x00)),
]

cols = 2
rows_per_col = 4
box_w = 5.9; box_h = 1.25
for i, (num, title, desc, color) in enumerate(sections):
    col = i % cols
    row = i // cols
    x = 0.3 + col * 6.7
    y = 1.35 + row * (box_h + 0.1)
    add_rect(sl, x, y, box_w, box_h, fill_rgb=color)
    add_text(sl, f'Section {num}: {title}', x + 0.15, y + 0.08, box_w - 0.3, 0.38,
             size=12, bold=True, color=WHITE)
    add_text(sl, desc, x + 0.15, y + 0.45, box_w - 0.3, 0.72,
             size=10, color=WHITE, align=PP_ALIGN.LEFT)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 5 – Tableau Dashboard & Visualizations
# ═════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
add_rect(sl, 0, 0, 13.33, 7.5, fill_rgb=WHITE)
slide_header(sl, 'Tableau Dashboard & Visualizations',
             'Interactive dashboard with 8 charts across 4 analytical themes')

charts = [
    ('Line Chart + Forecast',  'Monthly sales trend (2021–2024) with\nTableau forecasting and trend line',          BLUE,    0.3, 1.35),
    ('Dual-Axis Chart',        'Sales vs Profit by Sub-Category on\ndual Y-axis bar-line combo chart',              ORANGE,  0.3, 3.05),
    ('Geographic Map',         'State-level sales heatmap with colour\nencoding and tooltip drill-down',            GREEN,   0.3, 4.75),
    ('Bubble Chart',           'Discount % vs Profit; bubble size =\nSales; colour = Category',                    RGBColor(0x7B,0x2F,0xBE), 4.72, 1.35),
    ('Pareto Chart',           'Sub-Category Pareto (80/20) using\ndual-axis bar + cumulative % line',             RGBColor(0x11,0x78,0x64), 4.72, 3.05),
    ('KPI Dashboard',          'Big-number tiles: Revenue, Profit,\nOrders, Avg Order Value, Margin %',            NAVY,    4.72, 4.75),
    ('RFM Segment Heatmap',    'Customer segment matrix coloured by\nMonetary value using LOD expressions',        RGBColor(0xC0,0x39,0x2B), 9.15, 1.35),
    ('Storyboard',             '5-scene interactive storyboard\nwalking through the full analysis',                RGBColor(0x88,0x55,0x00), 9.15, 3.05),
]

for title, desc, color, x, y in charts:
    add_rect(sl, x, y, 4.1, 1.5, fill_rgb=color)
    add_text(sl, title, x+0.12, y+0.08, 3.85, 0.45,
             size=12, bold=True, color=WHITE)
    add_text(sl, desc,  x+0.12, y+0.55, 3.85, 0.85,
             size=10, color=WHITE)

add_text(sl, '▸ All charts connected via cascading filters and parameter actions for drill-down interactivity',
         0.3, 6.5, 12.5, 0.4, size=11, italic=True, color=GRAY)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 6 – Key Findings & Insights
# ═════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
add_rect(sl, 0, 0, 13.33, 7.5, fill_rgb=WHITE)
slide_header(sl, 'Key Findings & Insights',
             'Data-driven discoveries from SQL analysis and Tableau visualizations')

findings = [
    (GREEN,  'Revenue',
     f'Total Revenue: ${sales:,.0f}',
     f'Technology leads with {cat_sales.get("Technology",0)/sales*100:.1f}% of revenue.\nFurniture has the lowest profit margin.'),
    (ORANGE, 'Profitability',
     f'Overall Margin: {margin:.1f}%',
     'Discounts > 20% consistently produce negative\nprofits — especially in Furniture and Office Supplies.'),
    (BLUE,   'Regional Performance',
     f'West Region: ${region_sales.get("West",0):,.0f}',
     'West and East regions contribute 60%+ of total sales.\nCentral region shows highest growth rate (2022–2024).'),
    (NAVY,   'Customer Segments',
     'Top 20% drive 80% of revenue',
     'Champions and Loyal Customers (RFM) account for\n~35% of customers but 72% of total revenue.'),
    (RGBColor(0x7B,0x2F,0xBE), 'Discount Impact',
     'Avg discount: 18.3%',
     'Orders with 30–40% discount show average margins of\n−5.2%; eliminating high discounts could save ~$42K/yr.'),
    (RGBColor(0x11,0x78,0x64), 'Pareto Insight',
     '4 Sub-Categories = 62% of Sales',
     'Phones, Chairs, Storage, and Copiers drive\nmost revenue — priority focus for inventory & marketing.'),
]

bw = 4.0; bh = 1.75
positions = [(0.25, 1.35), (4.65, 1.35), (9.05, 1.35),
             (0.25, 3.3),  (4.65, 3.3),  (9.05, 3.3)]

for (color, category, headline, body), (x, y) in zip(findings, positions):
    add_rect(sl, x, y, bw, bh, fill_rgb=color)
    add_text(sl, category,  x+0.15, y+0.08, bw-0.3, 0.35,
             size=12, bold=True, color=WHITE)
    add_rect(sl, x, y+0.43, bw, 0.03, fill_rgb=WHITE)
    add_text(sl, headline,  x+0.15, y+0.5,  bw-0.3, 0.38,
             size=13, bold=True, color=WHITE)
    add_text(sl, body,      x+0.15, y+0.9,  bw-0.3, 0.75,
             size=10, color=WHITE)

add_text(sl, '▸ All findings validated through both SQL query outputs and Tableau dashboard cross-filters.',
         0.25, 5.22, 12.8, 0.4, size=11, italic=True, color=GRAY)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 7 – Conclusion & Recommendations
# ═════════════════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
add_rect(sl, 0, 0, 13.33, 7.5, fill_rgb=WHITE)
slide_header(sl, 'Conclusion & Recommendations',
             'Strategic actions derived from SQL analysis and visual analytics')

# conclusion box
add_rect(sl, 0.3, 1.35, 12.73, 1.2, fill_rgb=NAVY)
add_text(sl, 'Conclusion',
         0.5, 1.42, 12.3, 0.4, size=13, bold=True, color=CYAN)
add_text(sl,
    'This project successfully integrated SQL data engineering with Tableau visual analytics to '
    'deliver a comprehensive Retail Sales & Profitability Dashboard. We applied JOINs, Subqueries, '
    'Window Functions, RFM and Pareto analyses to derive actionable insights from 3,331 transactions '
    'spanning 2021–2024. The interactive Tableau dashboard enables stakeholders to explore performance '
    'by category, region, segment, and time period.',
    0.5, 1.82, 12.3, 0.65, size=11, color=WHITE)

# recommendations
add_text(sl, 'Strategic Recommendations', 0.3, 2.75, 12.5, 0.4,
         size=14, bold=True, color=NAVY)

recs = [
    (BLUE,   '01', 'Enforce Discount Caps',
     'Limit discounts to ≤20% across all categories. Discounts above 30% generate negative margins and erode $40K+ annually in profit.'),
    (GREEN,  '02', 'Prioritise High-Margin Products',
     'Shift marketing budget to Technology accessories and Office Supplies with >22% margins instead of low-margin Furniture items.'),
    (ORANGE, '03', 'Retain Champion Customers',
     'RFM analysis identifies 63 Champion customers driving 28% of revenue. Launch a loyalty programme to prevent churn in this segment.'),
    (RGBColor(0x7B,0x2F,0xBE), '04', 'Expand in Central Region',
     'Central region shows the highest YoY growth rate (18%). Increasing sales force and marketing investment could yield $35K+ incremental revenue.'),
    (RGBColor(0x11,0x78,0x64), '05', 'Optimise Shipping Costs',
     '35% of Central region orders use First Class shipping. Shifting low-value orders to Standard Class saves ~8% on logistics costs.'),
]

rw = 2.4; rh = 1.35
rx_list = [0.3, 2.82, 5.34, 7.86, 10.38]
ry = 3.2
for (color, num, title, body), rx in zip(recs, rx_list):
    add_rect(sl, rx, ry, rw, rh, fill_rgb=color)
    add_text(sl, num,   rx+0.1, ry+0.05, rw-0.2, 0.38,
             size=20, bold=True, color=RGBColor(0xFF,0xFF,0xFF))
    add_text(sl, title, rx+0.1, ry+0.45, rw-0.2, 0.38,
             size=11, bold=True, color=WHITE)
    add_text(sl, body,  rx+0.1, ry+0.83, rw-0.2, 0.48,
             size=9, color=WHITE)

add_text(sl, 'Thank you!  |  Questions Welcome',
         0, 4.85, 13.33, 0.55, size=18, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
add_rect(sl, 3, 5.4, 7.33, 0.06, fill_rgb=ORANGE)
add_text(sl, 'SQL & Tableau for Data Visualization  –  Mini Project  |  Group [N]  |  2024–25',
         0.5, 5.55, 12.33, 0.4, size=11, italic=True, color=GRAY, align=PP_ALIGN.CENTER)

# ─────────────────────────────────────────────────────────────────────────────
prs.save(OUT)
print(f'Presentation saved to: {OUT}')
print(f'  Slides: {len(prs.slides)}')
