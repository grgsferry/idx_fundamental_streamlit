import streamlit as st
import os
from load_company_data import load_company_data
from plot_single_metric import plot_single_metric

st.set_page_config(
    page_title="IDX Stocks Financial Metrics",
    layout="wide",
    initial_sidebar_state="expanded"
    )
st.title("📈 IDX Stocks Financial Metrics")
st.markdown("Comparing financial metrics of selected Indonesian stocks in time series charts.")

# ---------------------
# SIDEBAR CONFIGURATION
# ---------------------
st.sidebar.header("⚙️ Filter")

# Ticker Filter
ticker_list = [d for d in os.listdir("data") if os.path.isdir(os.path.join("data", d))]
selected_tickers = st.sidebar.multiselect("Which stocks do you want to analyze?", ticker_list, default=ticker_list[:3] if len(ticker_list) >= 3 else ticker_list)

if not selected_tickers:
    st.warning("Select minimal 1 ticker.")
    st.stop()

# Tahun/Year Filter
df_dict_raw = {}
all_years = set()
for ticker in selected_tickers:
    df_raw = load_company_data(ticker)
    df_dict_raw[ticker] = df_raw
    all_years.update(df_raw["tahun_num"].tolist())

available_years = sorted(list(all_years))
if available_years:
    min_year_selected_default = min(available_years)
    min_year_selected = st.sidebar.slider(
        "Show data from what year?", 
        min_value=min_year_selected_default, 
        max_value=max(available_years), 
        value=2016,
        step=1
    )
else:
    min_year_selected = 0

st.sidebar.markdown("---")
st.sidebar.caption("Demo version - only 7 tickers data and only up to December 2025.")
st.sidebar.caption("⏳ Backlog: to add more tickers, more metrics, and automating data update.")

# ----------------------
# SECTIONS CONFIGURATION
# ----------------------
sections = {
    "💰 Profitability": [
        ("GPM", "Gross Profit Margin", True, False),
        ("OPM", "Operating Profit Margin", True, False),
        ("NPM", "Net Profit Margin", True, False),
        ("ROA", "Return on Assets", True, False),
        ("ROE", "Return on Equity", True, False),
        ("EPS", "Earning per Share (Rp)", False, True),
    ],
    "📈 Valuation": [
        ("P/E Ratio", "P/E Ratio", False, False),
        ("Price to Book Value", "Price to Book Value", False, False),
        ("P/S Ratio", "P/S Ratio", False, False),
    ],
    "📊 Growth": [
        ("Revenue Growth", "Revenue Growth YoY", True, False),
        ("Net Income Growth", "Net Income Growth YoY", True, False),
        ("EPS Growth", "EPS Growth YoY", True, False),
    ],
    "🏦 Financial Health": [
        ("DER", "Debt to Equity Ratio", False, False),
        ("DAR", "Debt to Assets Ratio", True, False),
    ],
    "📄 Per Share Metrics": [
        ("EPS", "Earning per Share", False, True),
        ("Book Value per Share", "Book Value per Share", False, True),
        ("Sales per Share", "Sales per Share", False, True),
    ],
}

# ----------
# LOAD DATA
# ----------
df_dict = {}
for ticker, df in df_dict_raw.items():
    df_filtered = df[df["tahun_num"] >= min_year_selected].sort_values(by='tahun_num')
    df_dict[ticker] = df_filtered

# ----------------------
# POPULATE METRICS CARDS
# ----------------------
# COLOR_PALETTE = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf']
COLOR_PALETTE = ['#3366cc', '#dc3912', '#ff9900', '#109618', '#990099', '#0099c6', '#dd4477', '#66aa00', '#b8292f', '#316395']
ticker_colors = {ticker: COLOR_PALETTE[i % len(COLOR_PALETTE)] for i, ticker in enumerate(selected_tickers)}

for section_title, metrics_list in sections.items():
    with st.expander(section_title, expanded=True):
        for metric_key, y_label, is_percent, is_currency in metrics_list:
            st.markdown(f"#### {y_label}")
            
            cols = st.columns(len(selected_tickers))
            for idx, ticker in enumerate(selected_tickers):
                df = df_dict[ticker]
                with cols[idx]:
                    if metric_key in df.columns:
                        fig = plot_single_metric(df, ticker, metric_key, ticker_colors[ticker], y_label, is_percent, is_currency)
                        st.plotly_chart(fig, width='stretch')
                    else:
                        st.warning(f"{metric_key} data for {ticker} not found.")
            st.markdown("---")

# ---------
# RAW DATA
# ---------
with st.expander("📁 Raw Data", expanded=False):
    st.subheader("Yearly raw data of selected stocks tickers")
    for ticker, df in df_dict.items():
        st.markdown(f"#### Ticker: {ticker}")
        st.dataframe(df.drop(columns=["tahun_num"]), width='stretch')