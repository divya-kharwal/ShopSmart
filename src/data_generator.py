import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random

np.random.seed(42)
random.seed(42)


def generate_ecommerce_data(n=100000):
    product_categories = ['Electronics', 'Clothing', 'Books', 'Home', 'Sports', 'Beauty']
    payment_methods = ['Credit Card', 'Debit Card', 'UPI', 'Net Banking', 'Cash on Delivery']
    cities = ['Mumbai', 'Delhi', 'Bangalore', 'Hyderabad', 'Chennai', 'Kolkata', 'Pune', 'Ahmedabad', 'Jaipur', 'Lucknow']

    customers = list(range(1, 15001))
    products = list(range(1, 501))

    data = {
        'order_id': list(range(1, n+1)),
        'customer_id': np.random.choice(customers, n),
        'product_id': np.random.choice(products, n),
        'product_category': np.random.choice(product_categories, n),
        'order_date': [],
        'quantity': np.random.randint(1, 6, n),
        'price': [],
        'discount': np.random.choice([0, 5, 10, 15, 20, 25, 30, 40, 50], n, p=[0.3, 0.2, 0.15, 0.1, 0.08, 0.06, 0.05, 0.04, 0.02]),
        'payment_method': np.random.choice(payment_methods, n),
        'city': np.random.choice(cities, n),
        'delivery_time': np.random.randint(1, 10, n),
        'return_status': []
    }

    start_date = datetime(2023, 1, 1)
    end_date = datetime(2024, 12, 31)

    for _ in range(n):
        days = (end_date - start_date).days
        random_days = np.random.randint(0, days)
        data['order_date'].append(start_date + timedelta(days=random_days))

    for i in range(n):
        cat = data['product_category'][i]
        base_price = {
            'Electronics': np.random.randint(5000, 150000),
            'Clothing': np.random.randint(500, 8000),
            'Books': np.random.randint(200, 3000),
            'Home': np.random.randint(1000, 25000),
            'Sports': np.random.randint(500, 15000),
            'Beauty': np.random.randint(200, 5000)
        }[cat]
        data['price'].append(base_price * (1 + np.random.uniform(-0.2, 0.2)))
        data['return_status'].append(np.random.choice([0, 1], p=[0.92, 0.08]))

    df = pd.DataFrame(data)
    df['price'] = df['price'].round(2)
    df['discount'] = df['discount'] / 100
    return df


def clean_data(df):
    df_clean = df.copy()
    df_clean['order_date'] = pd.to_datetime(df_clean['order_date'])
    df_clean = df_clean.dropna(subset=['customer_id', 'product_id', 'price'])
    df_clean['price'] = df_clean['price'].clip(lower=0)
    return df_clean
