import pandas as pd


def calculate_kpis(df):
    if df is None or df.empty:
        return {
            'total_revenue': 0.0,
            'total_orders': 0,
            'total_customers': 0,
            'avg_order_value': 0.0,
            'return_rate': 0.0,
        }

    work_df = df.copy()
    if 'revenue' not in work_df.columns:
        work_df['revenue'] = work_df.get('price', 0) * work_df.get('quantity', 0) * (1 - work_df.get('discount', 0))

    return {
        'total_revenue': float(work_df['revenue'].sum()),
        'total_orders': int(work_df['order_id'].nunique() if 'order_id' in work_df else len(work_df)),
        'total_customers': int(work_df['customer_id'].nunique() if 'customer_id' in work_df else 0),
        'avg_order_value': float(work_df['revenue'].mean()),
        'return_rate': float(work_df.get('return_status', 0).mean() * 100) if 'return_status' in work_df else 0.0,
    }


def get_top_categories(df, n=5):
    if df is None or df.empty:
        return pd.DataFrame(columns=['product_category', 'revenue'])

    if 'product_category' not in df.columns:
        return pd.DataFrame(columns=['product_category', 'revenue'])

    summary = df.groupby('product_category', as_index=False)['revenue'].sum() if 'revenue' in df.columns else df.groupby('product_category').size().reset_index(name='revenue')
    return summary.sort_values('revenue', ascending=False).head(n)
