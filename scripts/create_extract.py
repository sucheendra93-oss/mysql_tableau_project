import pandas as pd
import pantab

csv_path = '/Users/sucheendra/Personal/PESIT/SQL_Tableau_Project/data/superstore_orders.csv'
hyper_path = '/Users/sucheendra/Personal/PESIT/SQL_Tableau_Project/data/superstore_orders.hyper'

df = pd.read_csv(csv_path)
df['order_date'] = pd.to_datetime(df['order_date'])
df['ship_date'] = pd.to_datetime(df['ship_date'])
df['postal_code'] = df['postal_code'].astype(str)

pantab.frame_to_hyper(df, hyper_path, table="Extract")
print(f"Extract created: {hyper_path}")
print(f"Rows: {len(df)}, Columns: {list(df.columns)}")
