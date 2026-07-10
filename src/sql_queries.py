import os
import sqlite3
import pandas as pd

DB_PATH = os.path.join('data', 'ecommerce.db')


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_total_revenue():
    conn = get_connection()
    query = "SELECT SUM(revenue) AS total_revenue FROM orders"
    result = pd.read_sql_query(query, conn)
    conn.close()
    return result


def get_monthly_sales_trend():
    conn = get_connection()
    query = """
        SELECT substr(order_date, 1, 7) AS month, SUM(revenue) AS revenue
        FROM orders
        GROUP BY substr(order_date, 1, 7)
        ORDER BY month
    """
    result = pd.read_sql_query(query, conn)
    conn.close()
    return result


def get_category_performance():
    conn = get_connection()
    query = """
        SELECT product_category, SUM(revenue) AS revenue, COUNT(*) AS orders
        FROM orders
        GROUP BY product_category
        ORDER BY revenue DESC
    """
    result = pd.read_sql_query(query, conn)
    conn.close()
    return result
