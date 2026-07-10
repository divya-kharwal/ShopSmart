import pandas as pd
import sqlite3
import os
import numpy as np

def load_and_transform_kaggle_data():
    """Load and transform the Kaggle dataset to match your schema"""
    
    # Check if file exists
    file_path = 'data/ecommerce_data.csv'
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        print("Please make sure the CSV file is in the data/ folder")
        return None
    
    # Load the CSV
    df = pd.read_csv(file_path)
    
    print(f"✅ Loaded {len(df)} rows")
    print(f"📊 Columns: {df.columns.tolist()}")
    
    # Clean column names (remove spaces and special characters)
    df.columns = df.columns.str.strip()
    
    # Map columns to your existing schema - UPDATED TO MATCH YOUR DATA
    column_mapping = {}
    
    for col in df.columns:
        col_lower = col.lower()
        if 'order_id' in col_lower:
            column_mapping[col] = 'order_id'
        elif 'order_date' in col_lower or 'order_dat' in col_lower:
            column_mapping[col] = 'order_date'
        elif 'state' in col_lower:
            column_mapping[col] = 'state'
        elif 'zone' in col_lower:
            column_mapping[col] = 'zone'
        elif 'category' in col_lower:
            column_mapping[col] = 'product_category'
        elif 'brand_type' in col_lower:
            column_mapping[col] = 'brand_type'
        elif 'customer_gender' in col_lower:
            column_mapping[col] = 'customer_gender'
        elif 'customer_age' in col_lower:
            column_mapping[col] = 'customer_age'
        elif 'base_price' in col_lower:
            column_mapping[col] = 'base_price'
        elif 'discount_percent' in col_lower:
            column_mapping[col] = 'discount_percent'
        elif 'final_price' in col_lower:
            column_mapping[col] = 'price'
        elif 'units_sold' in col_lower:
            column_mapping[col] = 'quantity'
        elif 'revenue' in col_lower:
            column_mapping[col] = 'revenue'
        elif 'sales_event' in col_lower:
            column_mapping[col] = 'sales_type'
        elif 'competition_intensity' in col_lower:
            column_mapping[col] = 'competitive_pressure'
        elif 'inventory_pressure' in col_lower:
            column_mapping[col] = 'inventory_pressure'
    
    # Rename columns
    df = df.rename(columns=column_mapping)
    
    print(f"\n📋 Mapped columns: {column_mapping}")
    
    # Clean the data
    if 'order_date' in df.columns:
        df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')
    
    # Convert numeric columns
    numeric_cols = ['price', 'base_price', 'discount_percent', 'revenue', 'quantity']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
    
    # Calculate discount as decimal
    if 'discount_percent' in df.columns:
        df['discount'] = df['discount_percent'] / 100
    else:
        df['discount'] = 0
    
    # Generate customer_id - FIXED: use available columns
    if 'customer_id' not in df.columns:
        # Try to use customer_gender, if not available use state
        try:
            if 'customer_gender' in df.columns:
                df['customer_id'] = df.groupby(['state', 'customer_gender', 'product_category']).ngroup() + 1000
            else:
                df['customer_id'] = df.groupby(['state', 'product_category']).ngroup() + 1000
        except:
            df['customer_id'] = df.groupby(['state']).ngroup() + 1000
    
    if 'product_id' not in df.columns:
        if 'brand_type' in df.columns:
            df['product_id'] = df.groupby(['product_category', 'brand_type']).ngroup() + 100
        else:
            df['product_id'] = df.groupby(['product_category']).ngroup() + 100
    
    # Payment methods based on available data
    if 'payment_method' not in df.columns:
        def assign_payment(row):
            # Use customer_gender if available
            if 'customer_gender' in df.columns and row.get('customer_gender') == 'Female':
                return 'UPI'
            elif 'brand_type' in df.columns and row.get('brand_type') == 'Premium':
                return 'Credit Card'
            else:
                return 'Cash on Delivery'
        df['payment_method'] = df.apply(assign_payment, axis=1)
    
    if 'city' not in df.columns:
        df['city'] = df['state']
    
    if 'delivery_time' not in df.columns:
        # Assign delivery time based on zone
        zone_delivery = {'North': 3, 'South': 4, 'East': 5, 'West': 3, 'Central': 4}
        if 'zone' in df.columns:
            df['delivery_time'] = df['zone'].map(zone_delivery).fillna(4)
        else:
            df['delivery_time'] = np.random.randint(2, 7, len(df))
    
    if 'return_status' not in df.columns:
        np.random.seed(42)
        df['return_status'] = np.random.choice([0, 1], size=len(df), p=[0.92, 0.08])
    
    # Fill any remaining NaN values
    df = df.fillna(0)
    
    # Convert data types
    df['customer_id'] = df['customer_id'].astype(int)
    df['product_id'] = df['product_id'].astype(int)
    df['quantity'] = df['quantity'].astype(int)
    df['return_status'] = df['return_status'].astype(int)
    
    print(f"\n✅ Transformed {len(df)} rows")
    print(f"📊 Revenue Range: ₹{df['revenue'].min():,.2f} - ₹{df['revenue'].max():,.2f}")
    print(f"📅 Date Range: {df['order_date'].min()} to {df['order_date'].max()}")
    print(f"🏷️ Categories: {df['product_category'].unique().tolist()}")
    print(f"📍 States: {df['state'].unique().tolist()}")
    
    return df

def load_to_database(df):
    """Load transformed data to SQLite database"""
    
    if df is None or len(df) == 0:
        print("❌ No data to load")
        return
    
    # Create database connection
    conn = sqlite3.connect('data/ecommerce.db')
    
    # Drop existing table if it exists
    conn.execute('DROP TABLE IF EXISTS orders')
    
    # Load data
    df.to_sql('orders', conn, if_exists='replace', index=False)
    
    # Create indexes for performance
    conn.execute('CREATE INDEX IF NOT EXISTS idx_order_date ON orders(order_date)')
    conn.execute('CREATE INDEX IF NOT EXISTS idx_state ON orders(state)')
    conn.execute('CREATE INDEX IF NOT EXISTS idx_category ON orders(product_category)')
    
    conn.close()
    print("✅ Database loaded successfully!")
    
    # Print summary
    print("\n📊 Database Summary:")
    print(f"   Total Records: {len(df)}")
    print(f"   Unique Customers: {df['customer_id'].nunique()}")
    print(f"   Unique Products: {df['product_id'].nunique()}")
    print(f"   Total Revenue: ₹{df['revenue'].sum():,.2f}")

if __name__ == "__main__":
    df = load_and_transform_kaggle_data()
    if df is not None:
        load_to_database(df)