import os
import sys
import subprocess
sys.path.append('src')

from load_kaggle_data import load_and_transform_kaggle_data, load_to_database
from sql_queries import *
from analytics import *
from insights import *
from advanced_analytics import AdvancedAnalytics, generate_executive_summary
from report_generator import ReportGenerator
import pandas as pd

def setup_directories():
    dirs = ['data', 'outputs', 'outputs/charts', 'outputs/reports']
    for d in dirs:
        if not os.path.exists(d):
            os.makedirs(d)

def main():
    print("🚀 Starting ShopSmart with REAL Indian E-Commerce Data\n")
    setup_directories()
    
    print("Step 1: Loading Real Data from Kaggle...")
    df = load_and_transform_kaggle_data()
    
    if df is None:
        print("❌ Failed to load real data. Falling back to synthetic data...")
        from data_generator import generate_ecommerce_data, clean_data
        raw = generate_ecommerce_data(100000)
        df = clean_data(raw)
        df.to_csv('data/ecommerce_raw.csv', index=False)
        from database_setup import create_database, load_data_to_db
        create_database()
        load_data_to_db(df)
    else:
        load_to_database(df)
        df.to_csv('data/ecommerce_real_processed.csv', index=False)
    
    print("\nStep 2: Running SQL Analytics...")
    revenue = get_total_revenue()
    print(f"Total Revenue: ₹{revenue['total_revenue'].iloc[0]:,.2f}")
    
    monthly = get_monthly_sales_trend()
    print(f"\nMonthly Sales (Last 3 months):")
    print(monthly.tail(3).to_string(index=False))
    
    categories = get_category_performance()
    print(f"\nCategory Performance:")
    print(categories.to_string(index=False))
    
    print("\nStep 3: Running Advanced Analytics...")
    
    df_analytics = pd.read_csv('data/ecommerce_real_processed.csv')
    df_analytics['order_date'] = pd.to_datetime(df_analytics['order_date'])
    df_analytics['revenue'] = df_analytics['price'] * df_analytics['quantity'] * (1 - df_analytics['discount'])
    
    adv = AdvancedAnalytics(df_analytics)
    
    print("   - RFM Analysis...")
    rfm = adv.rfm_analysis()
    
    print("   - Sales Forecasting...")
    model, forecast = adv.forecast_sales(periods=90)
    
    print("   - Churn Prediction...")
    churn_data, report, auc, feature_importance = adv.churn_prediction()
    
    print("   - Customer Clustering...")
    cluster_data, cluster_summary = adv.customer_clustering()
    
    print("   - Anomaly Detection...")
    daily_metrics, anomalies = adv.anomaly_detection()
    
    print("\nStep 4: Generating Executive Summary...")
    adv_data = {
        'rfm': rfm,
        'churn_data': churn_data,
        'churn_report': report,
        'churn_auc': auc,
        'feature_importance': feature_importance,
        'forecast': forecast,
        'forecast_model': model,
        'cluster_data': cluster_data,
        'cluster_summary': cluster_summary,
        'daily_metrics': daily_metrics,
        'anomalies': anomalies
    }
    
    summary = generate_executive_summary(df_analytics, rfm, churn_data, cluster_summary, forecast)
    
    print("\nStep 5: Generating Reports...")
    report_gen = ReportGenerator(df_analytics, adv_data)
    report_gen.generate_pdf_report()
    report_gen.generate_excel_report()
    
    print("\n✅ Real Data Analytics Complete!")
    print("\n📊 Generated Reports:")
    print("   - outputs/reports/executive_report.pdf")
    print("   - outputs/reports/executive_report.xlsx")
    print("   - outputs/reports/executive_summary.txt")
    print("\n📈 Generated Charts:")
    print("   - outputs/charts/sales_forecast.png")
    print("   - outputs/charts/forecast_components.png")
    print("   - outputs/charts/anomaly_detection.png")
    print("   - outputs/charts/customer_clusters.png")
    
    print("\n🚀 Launching Web Dashboard...")
    subprocess.run(["streamlit", "run", "src/web_dashboard.py"])

if __name__ == "__main__":
    main()