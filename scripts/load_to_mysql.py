"""
Loads all CSV data into the superstore MySQL database.
Run this ONCE after creating the schema with retail_sales_analysis.sql (Section 0 only).

Usage:
    python3 scripts/load_to_mysql.py
    python3 scripts/load_to_mysql.py --host 127.0.0.1 --user root --password yourpw
"""

import csv, os, sys, argparse, getpass

try:
    import mysql.connector
except ImportError:
    print("ERROR: mysql-connector-python not installed.")
    print("       Run: pip3 install mysql-connector-python --break-system-packages")
    sys.exit(1)

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, '..', 'data')

parser = argparse.ArgumentParser()
parser.add_argument('--host',     default='127.0.0.1')
parser.add_argument('--port',     default=3306, type=int)
parser.add_argument('--user',     default='root')
parser.add_argument('--password', default=None)
parser.add_argument('--database', default='superstore')
args = parser.parse_args()

if args.password is None:
    args.password = getpass.getpass(f'MySQL password for {args.user}@{args.host}: ')

print(f'\nConnecting to MySQL {args.host}:{args.port} as {args.user}...')
try:
    conn = mysql.connector.connect(
        host=args.host, port=args.port,
        user=args.user, password=args.password,
        database=args.database,
        charset='utf8mb4',
    )
except mysql.connector.Error as e:
    print(f'ERROR: {e}')
    print('\nMake sure you have run Section 0 of retail_sales_analysis.sql first.')
    sys.exit(1)

cur = conn.cursor()

# ── load helpers ─────────────────────────────────────────────────────────────
def load_csv(table, filepath, transform=None):
    with open(filepath, encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    if not rows:
        print(f'  {table}: no rows found, skipping')
        return
    if transform:
        rows = [transform(r) for r in rows]
    cols   = list(rows[0].keys())
    placeh = ', '.join(['%s'] * len(cols))
    sql    = f"INSERT IGNORE INTO {table} ({', '.join(cols)}) VALUES ({placeh})"
    data   = [tuple(r[c] or None for c in cols) for r in rows]
    cur.executemany(sql, data)
    conn.commit()
    print(f'  {table}: {cur.rowcount} rows inserted')

# dim_customers
load_csv('dim_customers',
    os.path.join(DATA, 'dim_customers.csv'))

# dim_products (strip extra columns not in schema)
load_csv('dim_products',
    os.path.join(DATA, 'dim_products.csv'),
    transform=lambda r: {k: r[k] for k in ['product_id','category','sub_category','product_name']})

# fact_orders
load_csv('fact_orders',
    os.path.join(DATA, 'fact_orders.csv'))

# fact_order_items
load_csv('fact_order_items',
    os.path.join(DATA, 'fact_order_items.csv'))

cur.close()
conn.close()
print('\nAll data loaded. You can now run the queries in retail_sales_analysis.sql.')
