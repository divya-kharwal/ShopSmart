import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="ShopSmart Dashboard", layout="wide")

def load_data():
    conn = sqlite3.connect('data/ecommerce.db')
    query = "SELECT * FROM orders"
    df = pd.read_sql_query(query, conn)
    conn.close()
    df['order_date'] = pd.to_datetime(df['order_date'])
    df['revenue'] = df['price'] * df['quantity'] * (1 - df['discount'])
    return df

def load_sql_results():
    conn = sqlite3.connect('data/ecommerce.db')
    
    queries = {
        'monthly': "SELECT strftime('%Y-%m', order_date) as month, ROUND(SUM(price * quantity * (1 - discount)), 2) as revenue, COUNT(DISTINCT order_id) as orders FROM orders GROUP BY month ORDER BY month",
        'categories': "SELECT product_category, ROUND(SUM(price * quantity * (1 - discount)), 2) as revenue, COUNT(*) as orders, ROUND(AVG(return_status)*100, 2) as return_rate FROM orders GROUP BY product_category ORDER BY revenue DESC",
        'top_products': "SELECT product_id, product_category, ROUND(SUM(price * quantity * (1 - discount)), 2) as revenue FROM orders GROUP BY product_id, product_category ORDER BY revenue DESC LIMIT 10",
        'customers': "SELECT customer_id, COUNT(*) as orders, ROUND(SUM(price * quantity * (1 - discount)), 2) as total_spent FROM orders GROUP BY customer_id ORDER BY total_spent DESC LIMIT 10"
    }
    
    results = {}
    for name, query in queries.items():
        results[name] = pd.read_sql_query(query, conn)
    
    conn.close()
    return results

df = load_data()
sql_results = load_sql_results()

# Get min and max dates from data
MIN_DATE = df['order_date'].min().date()
MAX_DATE = df['order_date'].max().date()

st.title("🛍️ ShopSmart: E-Commerce Analytics Dashboard")

st.sidebar.header("📊 Filters")

# Professional Date Range Picker with validation
st.sidebar.markdown(f"**Data Available:** {MIN_DATE.strftime('%d %b %Y')} to {MAX_DATE.strftime('%d %b %Y')}")

date_range = st.sidebar.date_input(
    "Select Date Range",
    [MIN_DATE, MAX_DATE],
    min_value=MIN_DATE,
    max_value=MAX_DATE
)

# Validate date range
if len(date_range) == 2:
    start_date, end_date = date_range
    
    # Check if dates are within valid range
    if start_date < MIN_DATE or end_date > MAX_DATE:
        st.sidebar.error(f"⚠️ Please select dates between {MIN_DATE.strftime('%d %b %Y')} and {MAX_DATE.strftime('%d %b %Y')}")
        start_date = MIN_DATE
        end_date = MAX_DATE
    elif start_date > end_date:
        st.sidebar.error("⚠️ Start date must be before end date")
        start_date = MIN_DATE
        end_date = MAX_DATE
else:
    start_date = MIN_DATE
    end_date = MAX_DATE

categories = st.sidebar.multiselect(
    "Categories",
    df['product_category'].unique(),
    default=df['product_category'].unique()
)

city_filter = st.sidebar.multiselect(
    "City",
    df['city'].unique(),
    default=df['city'].unique()
)

# Apply filters
filtered_df = df[
    (df['order_date'] >= pd.to_datetime(start_date)) &
    (df['order_date'] <= pd.to_datetime(end_date)) &
    (df['product_category'].isin(categories)) &
    (df['city'].isin(city_filter))
]

# Check if filtered data is empty
if len(filtered_df) == 0:
    st.warning("⚠️ No data available for the selected filters. Please adjust your date range or filters.")
    st.info(f"💡 Try selecting dates between {MIN_DATE.strftime('%d %b %Y')} and {MAX_DATE.strftime('%d %b %Y')}")
    st.stop()

# Helper function to format Indian currency
def format_indian_currency(value):
    if value >= 10000000:
        return f"₹{value/10000000:,.2f} Cr"
    elif value >= 100000:
        return f"₹{value/100000:,.2f} L"
    else:
        return f"₹{value:,.2f}"

# Display KPI Cards
col1, col2, col3, col4 = st.columns(4)

with col1:
    total_revenue = filtered_df['revenue'].sum()
    st.metric("💰 Total Revenue", format_indian_currency(total_revenue))

with col2:
    total_orders = len(filtered_df)
    st.metric("📦 Total Orders", f"{total_orders:,}")

with col3:
    avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
    st.metric("💳 Avg Order Value", f"₹{avg_order_value:,.2f}")

with col4:
    return_rate = (filtered_df['return_status'].sum() / len(filtered_df)) * 100 if len(filtered_df) > 0 else 0
    st.metric("🔄 Return Rate", f"{return_rate:.1f}%")

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["📈 Sales Overview", "📊 Product Analytics", "👥 Customer Analytics", "📉 Returns Analysis"])

with tab1:
    col1, col2 = st.columns(2)
    
    with col1:
        monthly_sales = filtered_df.groupby(filtered_df['order_date'].dt.to_period('M'))['revenue'].sum().reset_index()
        monthly_sales['month'] = monthly_sales['order_date'].astype(str)
        
        if len(monthly_sales) > 0:
            fig = px.line(monthly_sales, x='month', y='revenue', title='Monthly Revenue Trend (₹)')
            fig.update_layout(
                yaxis_title="Revenue (₹)",
                xaxis_title="Month",
                hovermode='x unified'
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📊 No monthly data available for selected filters")
    
    with col2:
        daily_sales = filtered_df.groupby(filtered_df['order_date'].dt.date)['revenue'].sum().reset_index()
        if len(daily_sales) > 0:
            fig = px.bar(daily_sales, x='order_date', y='revenue', title='Daily Revenue (₹)')
            fig.update_layout(
                yaxis_title="Revenue (₹)",
                xaxis_title="Date"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📊 No daily data available for selected filters")
    
    col3, col4 = st.columns(2)
    
    with col3:
        city_sales = filtered_df.groupby('city')['revenue'].sum().reset_index()
        if len(city_sales) > 0:
            fig = px.pie(city_sales, values='revenue', names='city', title='Revenue by City (₹)')
            fig.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📊 No city data available")
    
    with col4:
        payment_metrics = filtered_df.groupby('payment_method')['revenue'].sum().reset_index()
        if len(payment_metrics) > 0:
            fig = px.bar(payment_metrics, x='payment_method', y='revenue', title='Revenue by Payment Method (₹)')
            fig.update_layout(
                yaxis_title="Revenue (₹)",
                xaxis_title="Payment Method"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📊 No payment data available")

with tab2:
    col1, col2 = st.columns(2)
    
    with col1:
        cat_perf = sql_results['categories']
        if len(cat_perf) > 0:
            fig = px.bar(cat_perf, x='product_category', y='revenue', title='Revenue by Category (₹)')
            fig.update_layout(
                yaxis_title="Revenue (₹)",
                xaxis_title="Category"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📊 No category data available")
    
    with col2:
        top_products = sql_results['top_products']
        if len(top_products) > 0:
            fig = px.bar(top_products, x='product_id', y='revenue', color='product_category', title='Top 10 Products (₹)')
            fig.update_layout(
                yaxis_title="Revenue (₹)",
                xaxis_title="Product ID"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📊 No product data available")
    
    col3, col4 = st.columns(2)
    
    with col3:
        avg_price = filtered_df.groupby('product_category')['price'].mean().reset_index()
        if len(avg_price) > 0:
            fig = px.bar(avg_price, x='product_category', y='price', title='Average Price by Category (₹)')
            fig.update_layout(
                yaxis_title="Price (₹)",
                xaxis_title="Category"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📊 No price data available")
    
    with col4:
        quantity_dist = filtered_df['quantity'].value_counts().reset_index()
        quantity_dist.columns = ['quantity', 'count']
        if len(quantity_dist) > 0:
            fig = px.bar(quantity_dist, x='quantity', y='count', title='Order Quantity Distribution')
            fig.update_layout(
                yaxis_title="Number of Orders",
                xaxis_title="Quantity"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📊 No quantity data available")

with tab3:
    col1, col2 = st.columns(2)
    
    with col1:
        top_customers = sql_results['customers']
        if len(top_customers) > 0:
            fig = px.bar(top_customers, x='customer_id', y='total_spent', title='Top 10 Customers by Spend (₹)')
            fig.update_layout(
                yaxis_title="Total Spent (₹)",
                xaxis_title="Customer ID"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📊 No customer data available")
    
    with col2:
        customer_orders = filtered_df.groupby('customer_id')['order_id'].count().reset_index()
        if len(customer_orders) > 0:
            fig = px.histogram(customer_orders, x='order_id', title='Customer Order Frequency Distribution')
            fig.update_layout(
                yaxis_title="Number of Customers",
                xaxis_title="Number of Orders"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📊 No customer order data available")
    
    col3, col4 = st.columns(2)
    
    with col3:
        first_purchase = filtered_df.groupby('customer_id')['order_date'].min().reset_index()
        if len(first_purchase) > 0:
            fig = px.histogram(first_purchase, x='order_date', title='New Customer Acquisition Over Time')
            fig.update_layout(
                yaxis_title="New Customers",
                xaxis_title="Date"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📊 No acquisition data available")
    
    with col4:
        top_city_customers = filtered_df.groupby('city')['customer_id'].nunique().reset_index()
        if len(top_city_customers) > 0:
            fig = px.bar(top_city_customers, x='city', y='customer_id', title='Customers by City')
            fig.update_layout(
                yaxis_title="Number of Customers",
                xaxis_title="City"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📊 No city customer data available")

with tab4:
    col1, col2 = st.columns(2)
    
    with col1:
        return_by_cat = filtered_df.groupby('product_category')['return_status'].mean().reset_index()
        return_by_cat['return_rate'] = return_by_cat['return_status'] * 100
        if len(return_by_cat) > 0:
            fig = px.bar(return_by_cat, x='product_category', y='return_rate', title='Return Rate by Category (%)')
            fig.update_layout(
                yaxis_title="Return Rate (%)",
                xaxis_title="Category"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📊 No return data available")
    
    with col2:
        return_delivery = filtered_df.groupby('delivery_time')['return_status'].mean().reset_index()
        return_delivery['return_rate'] = return_delivery['return_status'] * 100
        if len(return_delivery) > 0:
            fig = px.bar(return_delivery, x='delivery_time', y='return_rate', title='Return Rate by Delivery Time (%)')
            fig.update_layout(
                yaxis_title="Return Rate (%)",
                xaxis_title="Delivery Time (days)"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📊 No delivery return data available")
    
    col3, col4 = st.columns(2)
    
    with col3:
        high_return = filtered_df[filtered_df['return_status'] == 1].groupby('product_id')['return_status'].count().reset_index()
        high_return = high_return.sort_values('return_status', ascending=False).head(10)
        if len(high_return) > 0:
            fig = px.bar(high_return, x='product_id', y='return_status', title='Top 10 High-Return Products')
            fig.update_layout(
                yaxis_title="Number of Returns",
                xaxis_title="Product ID"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📊 No high-return product data available")
    
    with col4:
        return_payment = filtered_df.groupby('payment_method')['return_status'].mean().reset_index()
        return_payment['return_rate'] = return_payment['return_status'] * 100
        if len(return_payment) > 0:
            fig = px.bar(return_payment, x='payment_method', y='return_rate', title='Return Rate by Payment Method (%)')
            fig.update_layout(
                yaxis_title="Return Rate (%)",
                xaxis_title="Payment Method"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📊 No payment return data available")

# Sidebar - Quick Stats
st.sidebar.markdown("---")
st.sidebar.markdown("### 📊 Quick Stats")
st.sidebar.markdown(f"**Total Customers:** {filtered_df['customer_id'].nunique():,}")
st.sidebar.markdown(f"**Unique Products Sold:** {filtered_df['product_id'].nunique():,}")
st.sidebar.markdown(f"**Avg Delivery Time:** {filtered_df['delivery_time'].mean():.1f} days")
if len(filtered_df) > 0:
    st.sidebar.markdown(f"**Most Popular Category:** {filtered_df['product_category'].mode().iloc[0]}")
    st.sidebar.markdown(f"**Most Active City:** {filtered_df['city'].mode().iloc[0]}")
else:
    st.sidebar.markdown("**Most Popular Category:** N/A")
    st.sidebar.markdown("**Most Active City:** N/A")

st.sidebar.markdown("---")
st.sidebar.markdown("### 🔍 Data Quality")
st.sidebar.markdown(f"**Total Records:** {len(filtered_df):,}")
st.sidebar.markdown(f"**Missing Values:** {filtered_df.isnull().sum().sum()}")
st.sidebar.markdown(f"**Date Range:** {start_date.strftime('%d %b %Y')} to {end_date.strftime('%d %b %Y')}")

st.sidebar.markdown("---")
st.sidebar.markdown("### 📈 Key Insights")
if len(filtered_df) > 0:
    st.sidebar.info(f"""
    **Top Insights:**
    1. Category with highest revenue: {filtered_df.groupby('product_category')['revenue'].sum().idxmax()}
    2. Average order value: ₹{avg_order_value:,.2f}
    3. Overall return rate: {return_rate:.1f}%
    4. Most popular payment: {filtered_df['payment_method'].mode().iloc[0]}
    """)
else:
    st.sidebar.info("No data available for insights")

st.sidebar.markdown("---")
st.sidebar.markdown("### 🏷️ Currency")
st.sidebar.markdown("**All values are in Indian Rupees (₹)**")
# KPI cards with revenue metrics.

# Sidebar filters for date, category, and city.

# Indian Rupee formatting helper.

# Supports real Indian e-commerce data.

# Additional comments for the dashboard logic.
