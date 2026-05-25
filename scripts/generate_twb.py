"""
Generates Retail_Sales_Dashboard.twb  (Tableau Workbook XML).
Requires Tableau Desktop 2021.1+ to open.
Connects to  ../data/superstore_orders.csv  (relative to the twb file location).
"""

import os

BASE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.join(BASE, '..', 'tableau', 'Retail_Sales_Dashboard.twb')

DS  = 'superstore.orders'          # datasource name used in shelf references
CSV = '../data/superstore_orders.csv'

# ─── helpers ──────────────────────────────────────────────────────────────────
def shelf(agg, field, kind):
    """Build a Tableau shelf field reference:  [ds].[agg:field:kind]"""
    return f'[{DS}].[{agg}:{field}:{kind}]'

# Shorthand shelf tokens
def dim(f):    return shelf('none', f, 'nk')   # string dimension
def date_yr(f):return shelf('yr',  f, 'ok')    # YEAR(date)
def date_mn(f):return shelf('mn',  f, 'ok')    # MONTH(date)
def meas(f):   return shelf('sum', f, 'qk')    # SUM(measure)
def mavg(f):   return shelf('avg', f, 'qk')    # AVG(measure)
def mcnt(f):   return shelf('cntd',f, 'qk')    # COUNTD(measure)

def worksheet(name, rows, cols, mark_class, color=None, size=None, text_enc=None,
              dep_cols=None, tooltip=None):
    """
    Generate a <worksheet> block.
    dep_cols = list of (datatype, name, role, type) tuples used in the view.
    """
    deps = ''
    if dep_cols:
        for dt, nm, role, tp in dep_cols:
            deps += f"\n            <column datatype='{dt}' name='{nm}' role='{role}' type='{tp}' />"

    encodings = ''
    if color:   encodings += f'\n              <color   column="{color}" />'
    if size:    encodings += f'\n              <size    column="{size}" />'
    if text_enc:encodings += f'\n              <text    column="{text_enc}" />'
    if tooltip: encodings += f'\n              <tooltip column="{tooltip}" />'

    enc_block = f'<encodings>{encodings}\n            </encodings>' if encodings else ''

    return f"""
    <worksheet name='{name}'>
      <table>
        <view>
          <datasources>
            <datasource caption='Superstore Orders' name='{DS}' />
          </datasources>
          <datasource-dependencies datasource='{DS}'>{deps}
          </datasource-dependencies>
          <aggregation value='true' />
        </view>
        <style />
        <panes>
          <pane>
            <mark class='{mark_class}' />
            {enc_block}
          </pane>
        </panes>
        <rows>{rows}</rows>
        <cols>{cols}</cols>
      </table>
    </worksheet>"""


def dashboard_zone(sheet_name, zone_id, x, y, w, h):
    return (f"          <zone h='{h}' id='{zone_id}' name='{sheet_name}' "
            f"type='worksheet' w='{w}' x='{x}' y='{y}' />")


# ─── datasource ───────────────────────────────────────────────────────────────
datasource = f"""
  <datasources>
    <datasource caption='Superstore Orders' inline='true'
                name='{DS}' version='18.1'>

      <connection class='textscan'
                  filename='{CSV}'
                  locale='en_US'
                  separator=','
                  server=''
                  validate='no' />

      <aliases enabled='yes' />

      <column datatype='integer' name='[row_id]'        role='dimension' type='ordinal' />
      <column datatype='string'  name='[order_id]'      role='dimension' type='nominal' />
      <column datatype='date'    name='[order_date]'    role='dimension' type='ordinal' />
      <column datatype='date'    name='[ship_date]'     role='dimension' type='ordinal' />
      <column datatype='string'  name='[ship_mode]'     role='dimension' type='nominal' />
      <column datatype='string'  name='[customer_id]'   role='dimension' type='nominal' />
      <column datatype='string'  name='[customer_name]' role='dimension' type='nominal' />
      <column datatype='string'  name='[segment]'       role='dimension' type='nominal' />
      <column datatype='string'  name='[city]'          role='dimension' type='nominal' />
      <column datatype='string'  name='[state]'         role='dimension' type='nominal' />
      <column datatype='string'  name='[postal_code]'   role='dimension' type='nominal' />
      <column datatype='string'  name='[country]'       role='dimension' type='nominal' />
      <column datatype='string'  name='[region]'        role='dimension' type='nominal' />
      <column datatype='string'  name='[product_id]'    role='dimension' type='nominal' />
      <column datatype='string'  name='[category]'      role='dimension' type='nominal' />
      <column datatype='string'  name='[sub_category]'  role='dimension' type='nominal' />
      <column datatype='string'  name='[product_name]'  role='dimension' type='nominal' />
      <column datatype='real'    name='[sales]'         role='measure'   type='quantitative'
              default-format='$#,##0.00' />
      <column datatype='integer' name='[quantity]'      role='measure'   type='quantitative' />
      <column datatype='real'    name='[discount]'      role='measure'   type='quantitative'
              default-format='0%' />
      <column datatype='real'    name='[profit]'        role='measure'   type='quantitative'
              default-format='$#,##0.00' />

      <!-- Calculated Fields -->
      <column caption='Profit Margin %' datatype='real'
              name='[Calc_ProfitMargin]' role='measure' type='quantitative'
              default-format='0.0%'>
        <calculation class='tableau' formula='SUM([profit]) / SUM([sales])' />
      </column>

      <column caption='Avg Order Value' datatype='real'
              name='[Calc_AOV]' role='measure' type='quantitative'
              default-format='$#,##0.00'>
        <calculation class='tableau' formula='SUM([sales]) / COUNTD([order_id])' />
      </column>

      <column caption='Days to Ship' datatype='integer'
              name='[Calc_DaysToShip]' role='measure' type='quantitative'>
        <calculation class='tableau'
          formula='DATEDIFF(&apos;day&apos;,[order_date],[ship_date])' />
      </column>

      <column caption='Profit or Loss' datatype='string'
              name='[Calc_ProfitFlag]' role='dimension' type='nominal'>
        <calculation class='tableau'
          formula='IF [profit] &gt; 0 THEN &quot;Profit&quot; ELSE &quot;Loss&quot; END' />
      </column>

      <column caption='Customer LTV (LOD)' datatype='real'
              name='[Calc_LTV]' role='measure' type='quantitative'
              default-format='$#,##0.00'>
        <calculation class='tableau'
          formula='{{FIXED [customer_id] : SUM([sales])}}' />
      </column>

      <column caption='Cumulative Sales %' datatype='real'
              name='[Calc_CumPct]' role='measure' type='quantitative'
              default-format='0.0%'>
        <calculation class='tableau'
          formula='RUNNING_SUM(SUM([sales])) / TOTAL(SUM([sales]))' />
      </column>

    </datasource>
  </datasources>"""

# ─── worksheets ───────────────────────────────────────────────────────────────
sheets = []

# 1. Monthly Sales Trend – Line
sheets.append(worksheet(
    'Monthly Sales Trend',
    rows = meas('sales'),
    cols = date_mn('order_date'),
    mark_class = 'Line',
    color = dim('category'),
    dep_cols = [
        ('date',   '[order_date]', 'dimension', 'ordinal'),
        ('real',   '[sales]',      'measure',   'quantitative'),
        ('string', '[category]',   'dimension', 'nominal'),
    ]
))

# 2. Sales by Sub-Category – Horizontal Bar
sheets.append(worksheet(
    'Sales by Sub-Category',
    rows = dim('sub_category'),
    cols = meas('sales'),
    mark_class = 'Bar',
    color = dim('category'),
    dep_cols = [
        ('string', '[sub_category]', 'dimension', 'nominal'),
        ('string', '[category]',     'dimension', 'nominal'),
        ('real',   '[sales]',        'measure',   'quantitative'),
    ]
))

# 3. Regional Performance – Horizontal Bar (stand-in for geographic map)
sheets.append(worksheet(
    'Sales by Region',
    rows = dim('region'),
    cols = meas('sales'),
    mark_class = 'Bar',
    color = dim('segment'),
    dep_cols = [
        ('string', '[region]',  'dimension', 'nominal'),
        ('string', '[segment]', 'dimension', 'nominal'),
        ('real',   '[sales]',   'measure',   'quantitative'),
        ('real',   '[profit]',  'measure',   'quantitative'),
    ]
))

# 4. Discount vs Profit – Scatter / Bubble
sheets.append(worksheet(
    'Discount vs Profit',
    rows = meas('profit'),
    cols = mavg('discount'),
    mark_class = 'Circle',
    color = dim('category'),
    size  = meas('sales'),
    dep_cols = [
        ('real',   '[discount]',    'measure',   'quantitative'),
        ('real',   '[profit]',      'measure',   'quantitative'),
        ('real',   '[sales]',       'measure',   'quantitative'),
        ('string', '[category]',    'dimension', 'nominal'),
        ('string', '[sub_category]','dimension', 'nominal'),
    ]
))

# 5. Sub-Category Profitability – Bar coloured by Profit/Loss
sheets.append(worksheet(
    'Sub-Category Profitability',
    rows = dim('sub_category'),
    cols = meas('profit'),
    mark_class = 'Bar',
    color = shelf('none', 'Calc_ProfitFlag', 'nk'),
    dep_cols = [
        ('string', '[sub_category]',   'dimension', 'nominal'),
        ('string', '[category]',       'dimension', 'nominal'),
        ('real',   '[profit]',         'measure',   'quantitative'),
        ('real',   '[sales]',          'measure',   'quantitative'),
    ]
))

# 6. KPI Summary – Text / Cross-tab
sheets.append(worksheet(
    'KPI Summary',
    rows = dim('segment'),
    cols = date_yr('order_date'),
    mark_class = 'Text',
    text_enc = meas('sales'),
    dep_cols = [
        ('string', '[segment]',    'dimension', 'nominal'),
        ('date',   '[order_date]', 'dimension', 'ordinal'),
        ('real',   '[sales]',      'measure',   'quantitative'),
        ('real',   '[profit]',     'measure',   'quantitative'),
        ('string', '[order_id]',   'dimension', 'nominal'),
    ]
))

# 7. Year-over-Year Growth – Bar
sheets.append(worksheet(
    'YoY Revenue',
    rows = meas('sales'),
    cols = date_yr('order_date'),
    mark_class = 'Bar',
    color = dim('category'),
    dep_cols = [
        ('date', '[order_date]', 'dimension', 'ordinal'),
        ('real', '[sales]',     'measure',   'quantitative'),
        ('real', '[profit]',    'measure',   'quantitative'),
        ('string','[category]', 'dimension', 'nominal'),
    ]
))

# 8. Pareto Chart – Bar sorted by sales (add cumulative % line manually in Tableau)
sheets.append(worksheet(
    'Pareto Chart',
    rows = meas('sales'),
    cols = dim('sub_category'),
    mark_class = 'Bar',
    color = dim('category'),
    dep_cols = [
        ('string', '[sub_category]', 'dimension', 'nominal'),
        ('string', '[category]',     'dimension', 'nominal'),
        ('real',   '[sales]',        'measure',   'quantitative'),
    ]
))

# 9. RFM / Customer Value Heatmap – Square (colour = Customer LTV)
sheets.append(worksheet(
    'Customer Value Heatmap',
    rows = dim('segment'),
    cols = dim('region'),
    mark_class = 'Square',
    color = shelf('sum', 'Calc_LTV', 'qk'),
    size  = mcnt('customer_id'),
    dep_cols = [
        ('string', '[segment]',    'dimension', 'nominal'),
        ('string', '[region]',     'dimension', 'nominal'),
        ('string', '[customer_id]','dimension', 'nominal'),
        ('real',   '[sales]',      'measure',   'quantitative'),
    ]
))

worksheets_xml = '\n  <worksheets>' + ''.join(sheets) + '\n  </worksheets>'

# ─── dashboard ────────────────────────────────────────────────────────────────
# 3-row grid layout (100000 units = full width/height)
zone_defs = [
    # (sheet_name,                 id, x,     y,     w,     h)
    ('Monthly Sales Trend',         2,  0,     0,  60000, 45000),
    ('Discount vs Profit',          3,  60000, 0,  40000, 45000),
    ('Sales by Region',             4,  0,     45000, 50000, 32000),
    ('Sub-Category Profitability',  5,  50000, 45000, 50000, 32000),
    ('KPI Summary',                 6,  0,     77000, 33000, 23000),
    ('YoY Revenue',                 7,  33000, 77000, 34000, 23000),
    ('Pareto Chart',                8,  67000, 77000, 33000, 23000),
]

zone_xml = '\n'.join(dashboard_zone(*z) for z in zone_defs)

dashboard_xml = f"""
  <dashboards>
    <dashboard name='Retail Sales Dashboard'>
      <style />
      <size maxheight='1080' maxwidth='1920' minheight='630' minwidth='800' />
      <datasources />
      <zones>
        <zone h='100000' id='1' type='layout-flow' w='100000' x='0' y='0'>
{zone_xml}
        </zone>
      </zones>
      <devicelayouts>
        <devicelayout name='Phone'>
          <size maxheight='700' minheight='400' sizing-mode='automatic' />
          <zones>
            <zone h='100000' id='99' type='layout-flow' w='100000' x='0' y='0' />
          </zones>
        </devicelayout>
      </devicelayouts>
    </dashboard>
  </dashboards>"""

# ─── windows (required by workbook schema) ────────────────────────────────────
windows_xml = """
  <windows source-height='900' source-width='1440'>
    <window class='workbook' maximized='true' name='Retail Sales Dashboard'>
      <active sheet='Monthly Sales Trend' />
    </window>
  </windows>"""

# ─── assemble workbook ────────────────────────────────────────────────────────
twb = f"""<?xml version='1.0' encoding='utf-8' ?>

<!-- =====================================================================
     Retail Sales and Profitability Dashboard
     Course : SQL and Tableau for Data Visualization
     Data   : {CSV}
     Open in Tableau Desktop 2021.1+
     ===================================================================== -->

<workbook source-build='2023.1.0' source-platform='mac' version='18.1'
          xmlns:user='http://www.tableausoftware.com/xml/user'>

  <preferences>
    <preference name='ui.encoding.shelf.height' value='24' />
    <preference name='ui.shelf.height' value='26' />
  </preferences>

  <style />

{datasource}

{worksheets_xml}

{dashboard_xml}

{windows_xml}

</workbook>
"""

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', encoding='utf-8') as f:
    f.write(twb)

print(f'Tableau workbook written: {OUT}')
print(f'  Worksheets : {len(sheets)}')
print(f'  Dashboard  : Retail Sales Dashboard (7 zones)')
