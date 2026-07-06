"""
app.py
------
DAY 3 DELIVERABLE - Interactive Dashboard (Streamlit + Plotly)

Investment Portfolio Performance and Risk-Adjusted Returns Dashboard.

Run from the project root:
    streamlit run dashboard/app.py

Data source:
    database/portfolio.db  (SQLite, built by database/create_db.py)
"""

import sys
import os
import sqlite3
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# Allow running "streamlit run dashboard/app.py" from the project root
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# ---------------------------------------------------------------------
# Page config & theme
# ---------------------------------------------------------------------
st.set_page_config(
    page_title="Investment Portfolio Analytics",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

PRIMARY = "#101935"      # deep navy
ACCENT = "#C9A24B"       # muted gold
ACCENT_2 = "#3E7CB1"     # steel blue
POSITIVE = "#2E9E6D"     # green
NEGATIVE = "#C0392B"     # red
BG_CARD = "#161F3D"

CUSTOM_CSS = f"""
<style>
    .stApp {{
        background-color: #0B1220;
    }}
    section[data-testid="stSidebar"] {{
        background-color: {PRIMARY};
    }}
    div[data-testid="stMetric"] {{
        background-color: {BG_CARD};
        border: 1px solid rgba(201, 162, 75, 0.25);
        border-radius: 12px;
        padding: 14px 16px 10px 16px;
    }}
    div[data-testid="stMetricLabel"] {{
        color: {ACCENT} !important;
        font-weight: 600;
    }}
    h1, h2, h3 {{
        color: #F2EFE9 !important;
        font-family: 'Georgia', serif;
    }}
    .block-container {{
        padding-top: 1.6rem;
    }}
    .insight-box {{
        background-color: {BG_CARD};
        border-left: 4px solid {ACCENT};
        padding: 10px 16px;
        border-radius: 6px;
        margin-bottom: 8px;
        color: #E6E6E6;
    }}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "database", "portfolio.db")


# ---------------------------------------------------------------------
# Data loading (cached)
# ---------------------------------------------------------------------
@st.cache_data(ttl=600)
def load_data():
    if not os.path.exists(DB_PATH):
        return None
    conn = sqlite3.connect(DB_PATH)
    query = """
        SELECT
            f.investment_id, f.investor_segment,
            t.investment_type_name AS investment_type,
            r.region_name AS region,
            fh.fund_house_name AS fund_house,
            f.sector, f.risk_level, f.invested_amount, f.current_value,
            f.profit_loss, f.profit_loss_pct, f.annual_return_pct,
            f.risk_std_dev, f.sharpe_ratio, f.investment_date,
            f.maturity_date, f.holding_period_years
        FROM fact_investments f
        JOIN dim_investment_type t ON f.investment_type_id = t.investment_type_id
        JOIN dim_region r ON f.region_id = r.region_id
        JOIN dim_fund_house fh ON f.fund_house_id = fh.fund_house_id
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    df["investment_date"] = pd.to_datetime(df["investment_date"])
    df["maturity_date"] = pd.to_datetime(df["maturity_date"])
    return df


df_raw = load_data()

if df_raw is None:
    st.error(
        "Database not found. Please run the setup pipeline first:\n\n"
        "```\npython src/generate_data.py\npython src/data_cleaning.py\npython database/create_db.py\n```"
    )
    st.stop()

# ---------------------------------------------------------------------
# Sidebar Filters
# ---------------------------------------------------------------------
st.sidebar.markdown("## 🔎 Filters")
st.sidebar.markdown("Use these filters to slice the portfolio. All charts and KPIs update instantly.")

inv_types = sorted(df_raw["investment_type"].unique())
regions = sorted(df_raw["region"].unique())
risk_levels = sorted(df_raw["risk_level"].unique(), key=lambda x: {"Low": 0, "Medium": 1, "High": 2}.get(x, 3))
segments = sorted(df_raw["investor_segment"].unique())
fund_houses = sorted(df_raw["fund_house"].unique())

sel_types = st.sidebar.multiselect("Investment Type", inv_types, default=inv_types)
sel_regions = st.sidebar.multiselect("Region", regions, default=regions)
sel_risk = st.sidebar.multiselect("Risk Level", risk_levels, default=risk_levels)
sel_segment = st.sidebar.multiselect("Investor Segment", segments, default=segments)
sel_fundhouse = st.sidebar.multiselect("Fund House", fund_houses, default=fund_houses)

min_date = df_raw["investment_date"].min().date()
max_date = df_raw["investment_date"].max().date()
date_range = st.sidebar.date_input("Investment Date Range", value=(min_date, max_date),
                                    min_value=min_date, max_value=max_date)

sort_option = st.sidebar.selectbox(
    "Rank Top Investments By",
    ["Annual Return %", "Sharpe Ratio", "Profit / Loss", "Invested Amount"]
)

st.sidebar.markdown("---")
st.sidebar.caption("Data source: SQLite `portfolio.db` · Built with Streamlit + Plotly")

# Apply filters
mask = (
    df_raw["investment_type"].isin(sel_types)
    & df_raw["region"].isin(sel_regions)
    & df_raw["risk_level"].isin(sel_risk)
    & df_raw["investor_segment"].isin(sel_segment)
    & df_raw["fund_house"].isin(sel_fundhouse)
)
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_d, end_d = date_range
    mask &= (df_raw["investment_date"].dt.date >= start_d) & (df_raw["investment_date"].dt.date <= end_d)

df = df_raw[mask].copy()

# ---------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------
st.title("📊 Investment Portfolio Performance & Risk-Adjusted Returns")
st.markdown(
    "<span style='color:#B8B8B8;'>Interactive analytics dashboard — Level 1 Data Analytics Project</span>",
    unsafe_allow_html=True,
)

if df.empty:
    st.warning("No records match the selected filters. Please broaden your filter selection.")
    st.stop()

# ---------------------------------------------------------------------
# KPI CARDS
# ---------------------------------------------------------------------
total_invested = df["invested_amount"].sum()
total_current = df["current_value"].sum()
total_pl = df["profit_loss"].sum()
overall_return_pct = (total_pl / total_invested * 100) if total_invested else 0
avg_sharpe = df["sharpe_ratio"].mean()
num_investments = len(df)

k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Total Invested (AUM)", f"${total_invested/1e6:,.2f}M")
k2.metric("Current Value", f"${total_current/1e6:,.2f}M")
k3.metric("Total Profit / Loss", f"${total_pl/1e6:,.2f}M",
          delta=f"{overall_return_pct:.2f}%")
k4.metric("Avg. Annual Return", f"{df['annual_return_pct'].mean():.2f}%")
k5.metric("Avg. Sharpe Ratio", f"{avg_sharpe:.2f}")
k6.metric("Number of Investments", f"{num_investments:,}")

st.markdown("<br>", unsafe_allow_html=True)

# Common Plotly layout theme
PLOTLY_LAYOUT = dict(
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#EDEDED", family="Arial"),
    legend=dict(bgcolor="rgba(0,0,0,0)"),
    margin=dict(t=50, l=10, r=10, b=10),
)
COLOR_SEQ = [ACCENT, ACCENT_2, POSITIVE, "#9B59B6", "#E67E22", "#1ABC9C", "#E74C3C", "#95A5A6"]

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["📈 Portfolio Overview", "💰 Return by Type", "⚖️ Risk Distribution",
     "🌍 Region Analysis", "🏆 Top Investments"]
)

# ---------------------------------------------------------------------
# TAB 1: Portfolio Overview
# ---------------------------------------------------------------------
with tab1:
    c1, c2 = st.columns([1.3, 1])

    with c1:
        st.subheader("Portfolio Composition by Investment Type")
        comp = df.groupby("investment_type", as_index=False)["invested_amount"].sum()
        fig = px.pie(comp, names="investment_type", values="invested_amount", hole=0.45,
                     color_discrete_sequence=COLOR_SEQ)
        fig.update_layout(**PLOTLY_LAYOUT)
        fig.update_traces(textinfo="percent+label")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("Investor Segment Split")
        seg = df.groupby("investor_segment", as_index=False)["invested_amount"].sum()
        fig = px.bar(seg, x="investor_segment", y="invested_amount", color="investor_segment",
                     color_discrete_sequence=COLOR_SEQ, text_auto=".2s")
        fig.update_layout(**PLOTLY_LAYOUT, showlegend=False,
                           xaxis_title="", yaxis_title="Invested Amount ($)")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Cumulative Investment Growth Over Time")
    growth = df.sort_values("investment_date").copy()
    growth["cumulative_invested"] = growth["invested_amount"].cumsum()
    growth["cumulative_value"] = growth["current_value"].cumsum()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=growth["investment_date"], y=growth["cumulative_invested"],
                              name="Cumulative Invested", line=dict(color=ACCENT_2, width=2)))
    fig.add_trace(go.Scatter(x=growth["investment_date"], y=growth["cumulative_value"],
                              name="Cumulative Current Value", line=dict(color=ACCENT, width=2)))
    fig.update_layout(**PLOTLY_LAYOUT, xaxis_title="Investment Date", yaxis_title="Amount ($)")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Sector-wise Capital Allocation")
    sector = df.groupby("sector", as_index=False)["invested_amount"].sum().sort_values("invested_amount", ascending=True)
    fig = px.bar(sector, x="invested_amount", y="sector", orientation="h",
                 color="invested_amount", color_continuous_scale=[ACCENT_2, ACCENT])
    fig.update_layout(**PLOTLY_LAYOUT, xaxis_title="Invested Amount ($)", yaxis_title="", coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

# ---------------------------------------------------------------------
# TAB 2: Investment Type vs Return
# ---------------------------------------------------------------------
with tab2:
    st.subheader("Average Annual Return % by Investment Type")
    type_return = df.groupby("investment_type", as_index=False).agg(
        avg_return=("annual_return_pct", "mean"),
        avg_sharpe=("sharpe_ratio", "mean"),
        avg_risk=("risk_std_dev", "mean"),
        total_invested=("invested_amount", "sum"),
        count=("investment_id", "count"),
    ).sort_values("avg_return", ascending=False)

    fig = px.bar(type_return, x="investment_type", y="avg_return", color="avg_return",
                 color_continuous_scale=[NEGATIVE, ACCENT, POSITIVE], text_auto=".1f")
    fig.update_layout(**PLOTLY_LAYOUT, xaxis_title="", yaxis_title="Avg. Annual Return (%)", coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Risk vs Return by Investment Type (bubble = capital invested)")
        fig = px.scatter(type_return, x="avg_risk", y="avg_return", size="total_invested",
                          color="investment_type", text="investment_type",
                          color_discrete_sequence=COLOR_SEQ, size_max=60)
        fig.update_traces(textposition="top center")
        fig.update_layout(**PLOTLY_LAYOUT, xaxis_title="Avg. Risk (Std. Dev %)",
                           yaxis_title="Avg. Annual Return (%)", showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("Risk-Adjusted Return (Sharpe Ratio) by Type")
        fig = px.bar(type_return.sort_values("avg_sharpe", ascending=True),
                     x="avg_sharpe", y="investment_type", orientation="h",
                     color="avg_sharpe", color_continuous_scale=[NEGATIVE, ACCENT, POSITIVE])
        fig.update_layout(**PLOTLY_LAYOUT, xaxis_title="Avg. Sharpe Ratio", yaxis_title="",
                           coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Return Distribution by Investment Type")
    fig = px.box(df, x="investment_type", y="annual_return_pct", color="investment_type",
                 color_discrete_sequence=COLOR_SEQ, points=False)
    fig.update_layout(**PLOTLY_LAYOUT, xaxis_title="", yaxis_title="Annual Return (%)", showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown(
        f"<div class='insight-box'>💡 <b>Insight:</b> "
        f"{type_return.iloc[0]['investment_type']} shows the highest average return "
        f"({type_return.iloc[0]['avg_return']:.2f}%), while "
        f"{type_return.sort_values('avg_sharpe', ascending=False).iloc[0]['investment_type']} "
        f"offers the best risk-adjusted performance (Sharpe Ratio "
        f"{type_return['avg_sharpe'].max():.2f}) — meaning it delivers more return per unit of risk taken.</div>",
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------
# TAB 3: Risk Distribution
# ---------------------------------------------------------------------
with tab3:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Number of Investments by Risk Level")
        risk_count = df["risk_level"].value_counts().reset_index()
        risk_count.columns = ["risk_level", "count"]
        color_map = {"Low": POSITIVE, "Medium": ACCENT, "High": NEGATIVE}
        fig = px.pie(risk_count, names="risk_level", values="count", hole=0.45,
                     color="risk_level", color_discrete_map=color_map)
        fig.update_layout(**PLOTLY_LAYOUT)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("Capital Allocation by Risk Level")
        risk_cap = df.groupby("risk_level", as_index=False)["invested_amount"].sum()
        fig = px.bar(risk_cap, x="risk_level", y="invested_amount", color="risk_level",
                     color_discrete_map=color_map, text_auto=".2s")
        fig.update_layout(**PLOTLY_LAYOUT, xaxis_title="", yaxis_title="Invested Amount ($)", showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Risk (Std. Dev) vs Return Scatter — Individual Investments")
    fig = px.scatter(df, x="risk_std_dev", y="annual_return_pct", color="risk_level",
                      color_discrete_map=color_map, opacity=0.65,
                      hover_data=["investment_id", "investment_type", "region"])
    fig.update_layout(**PLOTLY_LAYOUT, xaxis_title="Risk (Std. Dev %)", yaxis_title="Annual Return (%)")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Sharpe Ratio Distribution by Risk Level")
    fig = px.violin(df, x="risk_level", y="sharpe_ratio", color="risk_level",
                     color_discrete_map=color_map, box=True, points=False)
    fig.update_layout(**PLOTLY_LAYOUT, xaxis_title="", yaxis_title="Sharpe Ratio", showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

# ---------------------------------------------------------------------
# TAB 4: Region Analysis
# ---------------------------------------------------------------------
with tab4:
    region_stats = df.groupby("region", as_index=False).agg(
        total_invested=("invested_amount", "sum"),
        avg_return=("annual_return_pct", "mean"),
        total_pl=("profit_loss", "sum"),
        count=("investment_id", "count"),
    ).sort_values("total_invested", ascending=False)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Total Capital Invested by Region")
        fig = px.bar(region_stats, x="region", y="total_invested", color="total_invested",
                     color_continuous_scale=[ACCENT_2, ACCENT])
        fig.update_layout(**PLOTLY_LAYOUT, xaxis_title="", yaxis_title="Invested Amount ($)", coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("Average Return % by Region")
        fig = px.bar(region_stats.sort_values("avg_return"), x="avg_return", y="region", orientation="h",
                     color="avg_return", color_continuous_scale=[NEGATIVE, ACCENT, POSITIVE])
        fig.update_layout(**PLOTLY_LAYOUT, xaxis_title="Avg. Annual Return (%)", yaxis_title="", coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Region vs Investment Type Heatmap (Total Invested)")
    heat = df.pivot_table(index="region", columns="investment_type", values="invested_amount",
                           aggfunc="sum", fill_value=0)
    fig = px.imshow(heat, color_continuous_scale=[PRIMARY, ACCENT_2, ACCENT],
                     aspect="auto", labels=dict(color="Invested ($)"))
    fig.update_layout(**PLOTLY_LAYOUT)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Region-wise Profit / Loss")
    fig = px.bar(region_stats.sort_values("total_pl"), x="total_pl", y="region", orientation="h",
                 color="total_pl", color_continuous_scale=[NEGATIVE, ACCENT, POSITIVE])
    fig.update_layout(**PLOTLY_LAYOUT, xaxis_title="Total Profit / Loss ($)", yaxis_title="", coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

# ---------------------------------------------------------------------
# TAB 5: Top Investments
# ---------------------------------------------------------------------
with tab5:
    sort_col_map = {
        "Annual Return %": "annual_return_pct",
        "Sharpe Ratio": "sharpe_ratio",
        "Profit / Loss": "profit_loss",
        "Invested Amount": "invested_amount",
    }
    sort_col = sort_col_map[sort_option]

    top_n = st.slider("Number of top investments to display", 5, 30, 10)

    top_df = df.sort_values(sort_col, ascending=False).head(top_n)
    st.subheader(f"Top {top_n} Investments Ranked by {sort_option}")
    fig = px.bar(top_df.sort_values(sort_col), x=sort_col, y="investment_id", orientation="h",
                 color="investment_type", color_discrete_sequence=COLOR_SEQ,
                 hover_data=["region", "risk_level", "invested_amount", "current_value"])
    fig.update_layout(**PLOTLY_LAYOUT, xaxis_title=sort_option, yaxis_title="", height=max(400, top_n * 28))
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Top Investments — Detailed Table")
    display_cols = ["investment_id", "investment_type", "region", "fund_house", "risk_level",
                     "invested_amount", "current_value", "profit_loss", "annual_return_pct", "sharpe_ratio"]
    st.dataframe(
        top_df[display_cols].style.format({
            "invested_amount": "${:,.0f}", "current_value": "${:,.0f}",
            "profit_loss": "${:,.0f}", "annual_return_pct": "{:.2f}%", "sharpe_ratio": "{:.2f}"
        }),
        use_container_width=True, height=400
    )

    st.subheader("Bottom 10 Underperforming Investments")
    bottom_df = df.sort_values("annual_return_pct", ascending=True).head(10)
    st.dataframe(
        bottom_df[display_cols].style.format({
            "invested_amount": "${:,.0f}", "current_value": "${:,.0f}",
            "profit_loss": "${:,.0f}", "annual_return_pct": "{:.2f}%", "sharpe_ratio": "{:.2f}"
        }),
        use_container_width=True, height=350
    )

    csv = top_df.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download Top Investments as CSV", csv, "top_investments.csv", "text/csv")

# ---------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------
st.markdown("---")
st.caption(
    "Investment Portfolio Performance and Risk-Adjusted Returns · Level 1 Data Analytics Project · "
    "Built with Python, Pandas, SQLite, Streamlit & Plotly"
)
