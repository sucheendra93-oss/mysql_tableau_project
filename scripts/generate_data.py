"""
Generates realistic Superstore-like retail sales data for the
SQL & Tableau Mini Project (Retail Sales and Profitability Dashboard).
Outputs:
  data/superstore_orders.csv      – denormalised flat file for Tableau
  data/dim_customers.csv          – customer dimension
  data/dim_products.csv           – product dimension
  data/fact_orders.csv            – order header
  data/fact_order_items.csv       – order line items
"""

import csv, random, os
from datetime import date, timedelta

random.seed(42)

# ── directories ──────────────────────────────────────────────────────────────
BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, '..', 'data')
os.makedirs(DATA, exist_ok=True)

# ── reference data ───────────────────────────────────────────────────────────
REGIONS = {
    'East':    [('New York','NY'),('Philadelphia','PA'),('Columbus','OH'),
                ('Atlanta','GA'),('Richmond','VA'),('Charlotte','NC'),('Miami','FL')],
    'West':    [('Los Angeles','CA'),('San Francisco','CA'),('Seattle','WA'),
                ('Portland','OR'),('Denver','CO'),('Phoenix','AZ')],
    'Central': [('Chicago','IL'),('Houston','TX'),('Detroit','MI'),
                ('Minneapolis','MN'),('St. Louis','MO'),('Milwaukee','WI')],
    'South':   [('Nashville','TN'),('Birmingham','AL'),('Jackson','MS'),
                ('New Orleans','LA'),('Little Rock','AR'),('Louisville','KY')],
}

SEGMENTS = ['Consumer', 'Corporate', 'Home Office']
SEG_WEIGHTS = [0.52, 0.31, 0.17]

SHIP_MODES = ['Standard Class','Second Class','First Class','Same Day']
SHIP_WEIGHTS = [0.60, 0.20, 0.15, 0.05]

PRODUCTS = [
    # category, sub_category, product_name, unit_price_range, base_margin
    ('Furniture','Chairs','HON 5400 Series Task Chair',150,600,0.08),
    ('Furniture','Chairs','Staples Hyken Technical Mesh Chair',200,800,0.09),
    ('Furniture','Chairs','Global Troy High-Back Leather Chair',250,900,0.07),
    ('Furniture','Tables','Bretford CR4500 Series Rectangular Conf Table',500,2000,0.06),
    ('Furniture','Tables','Bevis Steel Folding Table',80,300,0.07),
    ('Furniture','Tables','Chromcraft Rectangular Conference Tables',400,1800,0.05),
    ('Furniture','Bookcases','Bush Westfield Collection Bookcase',80,350,0.10),
    ('Furniture','Bookcases','Sauder Classic Bookcase',60,200,0.11),
    ('Furniture','Furnishings','Eldon Expressions Desk Accessories',10,50,0.20),
    ('Furniture','Furnishings','Advantus Panel Wall File',15,70,0.18),
    ('Office Supplies','Paper','Hammermill Copy Plus Paper',20,80,0.14),
    ('Office Supplies','Paper','Avery Recycled Notepad',5,25,0.16),
    ('Office Supplies','Binders','Cardinal HON Binder',8,40,0.13),
    ('Office Supplies','Binders','Avery Durable Binder',6,30,0.14),
    ('Office Supplies','Binders','Fellowes Hanging Box Bottom Binder',10,50,0.13),
    ('Office Supplies','Labels','Avery Address Labels Sheet',5,20,0.22),
    ('Office Supplies','Labels','Mead Address Labels',4,18,0.21),
    ('Office Supplies','Envelopes','Staples Kraft Envelopes',5,25,0.19),
    ('Office Supplies','Art','Zebra Sarasa Pens',3,15,0.25),
    ('Office Supplies','Art','BIC Brite Liner Highlighters',2,10,0.27),
    ('Office Supplies','Art','Sanford Uni-Ball Roller Pens',4,18,0.24),
    ('Office Supplies','Fasteners','Advantus Rubber Bands',2,8,0.30),
    ('Office Supplies','Storage','Fellowes Storage Bags',8,35,0.18),
    ('Office Supplies','Storage','Iris Large Binder Bin',10,50,0.16),
    ('Office Supplies','Supplies','Memorex 4GB USB Drive',8,30,0.17),
    ('Office Supplies','Appliances','Hoover Portapower Vacuum',60,200,0.12),
    ('Office Supplies','Appliances','Deli Electric Pencil Sharpener',15,60,0.13),
    ('Technology','Phones','Cisco Unified IP Phone 7965G',100,500,0.18),
    ('Technology','Phones','Samsung Galaxy S8',300,900,0.17),
    ('Technology','Phones','Motorola Moto G6',150,600,0.16),
    ('Technology','Accessories','Belkin USB Cable 3-Pack',8,35,0.22),
    ('Technology','Accessories','Logitech Wireless Combo',25,100,0.20),
    ('Technology','Accessories','Targus Laptop Backpack',40,150,0.18),
    ('Technology','Accessories','Kensington Security Lock',15,60,0.21),
    ('Technology','Copiers','Hewlett Packard LaserJet 1200',200,800,0.16),
    ('Technology','Copiers','Canon imageCLASS MF',350,1400,0.15),
    ('Technology','Machines','Brother Intl DS620 Scanner',80,400,0.14),
    ('Technology','Computers','Dell Inspiron 15 Laptop',400,1500,0.13),
    ('Technology','Computers','Apple MacBook Air 13"',900,1800,0.12),
    ('Technology','Computers','HP EliteBook 840 Laptop',600,1600,0.13),
]

DISCOUNTS = [0.0, 0.0, 0.0, 0.1, 0.1, 0.2, 0.2, 0.3, 0.4, 0.5]

# ── helper ───────────────────────────────────────────────────────────────────
def rand_date(start, end):
    delta = end - start
    return start + timedelta(days=random.randint(0, delta.days))

def ship_date(order_date, mode):
    days = {'Standard Class': random.randint(5,7),
            'Second Class':   random.randint(3,4),
            'First Class':    random.randint(2,3),
            'Same Day':       1}
    return order_date + timedelta(days=days[mode])

def postal_code():
    return f'{random.randint(10000, 99999):05d}'

# ── generate customers ───────────────────────────────────────────────────────
FIRST = ['James','Mary','Robert','Patricia','John','Jennifer','Michael','Linda',
         'William','Barbara','David','Elizabeth','Richard','Susan','Joseph','Jessica',
         'Thomas','Sarah','Charles','Karen','Priya','Rahul','Ananya','Vikram','Divya']
LAST  = ['Smith','Johnson','Williams','Brown','Jones','Garcia','Miller','Davis',
         'Wilson','Taylor','Anderson','Thomas','Jackson','White','Harris','Martin',
         'Kumar','Sharma','Patel','Reddy','Gupta','Singh','Nair','Iyer','Verma']

customers = []
for i in range(1, 501):
    region = random.choice(list(REGIONS.keys()))
    city, state = random.choice(REGIONS[region])
    customers.append({
        'customer_id':   f'CUS-{i:04d}',
        'customer_name': f'{random.choice(FIRST)} {random.choice(LAST)}',
        'segment':       random.choices(SEGMENTS, SEG_WEIGHTS)[0],
        'city':          city,
        'state':         state,
        'postal_code':   postal_code(),
        'country':       'United States',
        'region':        region,
    })

# ── generate products ────────────────────────────────────────────────────────
products = []
for i, (cat, sub, name, lo, hi, margin) in enumerate(PRODUCTS, 1):
    products.append({
        'product_id':    f'PRD-{i:04d}',
        'category':      cat,
        'sub_category':  sub,
        'product_name':  name,
        'unit_price_lo': lo,
        'unit_price_hi': hi,
        'base_margin':   margin,
    })

# ── generate orders & line items ─────────────────────────────────────────────
START = date(2021, 1, 1)
END   = date(2024, 12, 31)

orders      = []
order_items = []
flat_rows   = []

item_id = 1
for i in range(1, 1501):
    order_id   = f'ORD-{i:05d}'
    cust       = random.choice(customers)
    o_date     = rand_date(START, END)
    ship_mode  = random.choices(SHIP_MODES, SHIP_WEIGHTS)[0]
    s_date     = ship_date(o_date, ship_mode)

    orders.append({
        'order_id':    order_id,
        'order_date':  o_date.isoformat(),
        'ship_date':   s_date.isoformat(),
        'ship_mode':   ship_mode,
        'customer_id': cust['customer_id'],
    })

    n_items = random.choices([1,2,3,4,5], [0.35,0.30,0.20,0.10,0.05])[0]
    chosen_prods = random.sample(products, min(n_items, len(products)))

    for p in chosen_prods:
        qty      = random.randint(1, 6)
        unit_p   = round(random.uniform(p['unit_price_lo'], p['unit_price_hi']), 2)
        disc     = random.choice(DISCOUNTS)
        sales    = round(unit_p * qty * (1 - disc), 2)
        margin   = p['base_margin'] - disc * 1.4 + random.uniform(-0.03, 0.03)
        profit   = round(sales * margin, 2)

        order_items.append({
            'order_item_id': f'OI-{item_id:06d}',
            'order_id':      order_id,
            'product_id':    p['product_id'],
            'quantity':      qty,
            'unit_price':    unit_p,
            'discount':      disc,
            'sales':         sales,
            'profit':        profit,
        })

        flat_rows.append({
            'row_id':        item_id,
            'order_id':      order_id,
            'order_date':    o_date.isoformat(),
            'ship_date':     s_date.isoformat(),
            'ship_mode':     ship_mode,
            'customer_id':   cust['customer_id'],
            'customer_name': cust['customer_name'],
            'segment':       cust['segment'],
            'city':          cust['city'],
            'state':         cust['state'],
            'postal_code':   cust['postal_code'],
            'country':       cust['country'],
            'region':        cust['region'],
            'product_id':    p['product_id'],
            'category':      p['category'],
            'sub_category':  p['sub_category'],
            'product_name':  p['product_name'],
            'sales':         sales,
            'quantity':      qty,
            'discount':      disc,
            'profit':        profit,
        })
        item_id += 1

# ── write CSV files ───────────────────────────────────────────────────────────
def write_csv(path, rows, fieldnames):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)
    print(f'  Written: {os.path.basename(path)}  ({len(rows)} rows)')

write_csv(os.path.join(DATA,'dim_customers.csv'), customers,
    ['customer_id','customer_name','segment','city','state','postal_code','country','region'])

write_csv(os.path.join(DATA,'dim_products.csv'), products,
    ['product_id','category','sub_category','product_name','unit_price_lo','unit_price_hi','base_margin'])

write_csv(os.path.join(DATA,'fact_orders.csv'), orders,
    ['order_id','order_date','ship_date','ship_mode','customer_id'])

write_csv(os.path.join(DATA,'fact_order_items.csv'), order_items,
    ['order_item_id','order_id','product_id','quantity','unit_price','discount','sales','profit'])

write_csv(os.path.join(DATA,'superstore_orders.csv'), flat_rows,
    ['row_id','order_id','order_date','ship_date','ship_mode',
     'customer_id','customer_name','segment','city','state','postal_code','country','region',
     'product_id','category','sub_category','product_name',
     'sales','quantity','discount','profit'])

print(f'\nData generation complete.')
print(f'  Orders: {len(orders)}, Line items: {len(order_items)}, Customers: {len(customers)}, Products: {len(products)}')
