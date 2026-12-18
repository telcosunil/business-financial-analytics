import plotly.express as px
import streamlit as st
from src.financial_engine import compute_mba_ratios, load_and_clean_data, run_sql_analytics

st.set_page_config(page_title="Enterprise Financial Analytics", layout="wide")
st.title("Enterprise FinTech Financial & Ratio Analytics")

raw_df = load_and_clean_data("data/financials_raw.csv")
sql_df = run_sql_analytics(raw_df)
df = compute_mba_ratios(sql_df)

latest = df.iloc[-1]
prev = df.iloc[-2]

col1, col2, col3, col4 = st.columns(4)
col1.metric("Latest Revenue", f"${latest['revenue']:,.0f}", f"{latest['qoq_revenue_growth_pct']}% QoQ")
col2.metric("Net Profit Margin", f"{latest['net_margin_pct']}%", f"{round(latest['net_margin_pct'] - prev['net_margin_pct'], 2)}%")
col3.metric("Return on Equity (ROE)", f"{latest['roe_pct']}%", f"{round(latest['roe_pct'] - prev['roe_pct'], 2)}%")
col4.metric("Current Ratio", f"{latest['current_ratio']}x", f"D/E: {latest['debt_to_equity']}x")

fig = px.line(
    df,
    x="quarter",
    y=["revenue", "opex", "net_income"],
    markers=True,
    title="Quarterly Revenue, Operating Expenses & Net Income Trend",
)
st.plotly_chart(fig, use_container_width=True)

# Automated Financial Anomaly Alert
opex_spike = df[df["qoq_opex_growth_pct"] > df["qoq_revenue_growth_pct"]]
if not opex_spike.empty:
    quarters = ", ".join(opex_spike["quarter"].tolist())
    st.warning(f"Margin Compression Alert: OpEx growth outpaced Revenue growth in {quarters}.")

st.subheader("SQL & Ratio Audit Table")
st.dataframe(df, use_container_width=True)
