from analytics import calculate_kpis


def generate_insights(df):
    if df is None or df.empty:
        return ['No data available for analysis.']

    kpis = calculate_kpis(df)
    insights = []
    insights.append(f"Total revenue is ₹{kpis['total_revenue']:,.2f} across {kpis['total_orders']} orders.")
    insights.append(f"The average order value is ₹{kpis['avg_order_value']:,.2f}.")
    insights.append(f"Customer return rate is {kpis['return_rate']:.2f}%.")
    return insights
