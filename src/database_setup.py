import os
import sqlite3
import pandas as pd

DB_PATH = os.path.join('data', 'ecommerce.db')


def create_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY,
            customer_id TEXT,
            product_id TEXT,
            product_category TEXT,
            order_date TEXT,
            quantity INTEGER,
            price REAL,
            discount REAL,
            delivery_time INTEGER,
            return_status INTEGER,
            city TEXT,
            revenue REAL
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_orders_date ON orders(order_date)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_orders_customer ON orders(customer_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_orders_category ON orders(product_category)')
    conn.commit()
    conn.close()
    return DB_PATH


def load_data_to_db(df):
    create_database()
    conn = sqlite3.connect(DB_PATH)
    work_df = df.copy()
    if 'order_date' in work_df.columns:
        work_df['order_date'] = pd.to_datetime(work_df['order_date']).dt.strftime('%Y-%m-%d')
    if 'revenue' not in work_df.columns:
        work_df['revenue'] = work_df.get('price', 0) * work_df.get('quantity', 0) * (1 - work_df.get('discount', 0))
    work_df.to_sql('orders', conn, if_exists='replace', index=False)
    conn.commit()
    conn.close()
    return DB_PATH
