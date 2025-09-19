# portfolio_app.py
import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.title("📈 Portfolio Performance Tracker with Benchmark")

# Inputs
tickers = st.text_input("Enter stock tickers (comma separated):", "AAPL, MSFT, GOOGL")
shares = st.text_input("Enter shares (comma separated):", "10, 5, 8")
start_date = st.date_input("Start Date", pd.to_datetime("2020-01-01"))
end_date = st.date_input("End Date", pd.to_datetime("2024-12-31"))
risk_free = st.number_input("Risk-free rate (%)", 0.0, 10.0, 1.0)

benchmark = st.selectbox(
    "Choose a benchmark:",
    ["^GSPC (S&P 500)", "^KLSE (FBMKLCI)", "SPY (ETF)", "None"]
)

if st.button("Run Analysis"):
    tickers = [t.strip() for t in tickers.split(",")]
    shares = [int(s.strip()) for s in shares.split(",")]

    # Download portfolio data
    data = yf.download(tickers, start=start_date, end=end_date)["Close"]
    st.line_chart(data)
    # Normalise portfolio
    normed = data / data.iloc[0]
    alloc = normed * shares
    port_val = alloc.sum(axis=1)

    # Portfolio metrics
    daily_ret = port_val.pct_change().dropna()
    ann_return = np.mean(daily_ret) * 252
    ann_vol = np.std(daily_ret) * np.sqrt(252)
    sharpe = (ann_return - (risk_free / 100)) / ann_vol

    st.subheader("📊 Portfolio Metrics")
    st.write(f"**Annual Return:** {ann_return*100:.2f}%")
    st.write(f"**Annual Volatility:** {ann_vol*100:.2f}%")
    st.write(f"**Sharpe Ratio:** {sharpe:.2f}")

    # Benchmark comparison
    if "None" not in benchmark:
        bench_symbol = benchmark.split()[0]  # e.g. "^GSPC"
        bench_data = yf.download(bench_symbol, start=start_date, end=end_date)["Close"]
        bench_norm = bench_data / bench_data.iloc[0]
        bench_val = bench_norm * port_val.iloc[0]  # scale to same starting value

        # Benchmark metrics
        bench_ret = bench_val.pct_change().dropna()
        bench_ann_return = np.mean(bench_ret) * 252
        bench_ann_vol = np.std(bench_ret) * np.sqrt(252)
        bench_sharpe = (bench_ann_return - (risk_free / 100)) / bench_ann_vol

        st.subheader(f"📊 Benchmark ({benchmark}) Metrics")
        st.write(f"**Annual Return:** {bench_ann_return*100:.2f}%")
        st.write(f"**Annual Volatility:** {bench_ann_vol.iloc[0]*100:.2f}%")
        st.write(f"**Sharpe Ratio:** {bench_sharpe.iloc[0]:.2f}")

        # Plot with benchmark
        fig, ax = plt.subplots()
        port_val.plot(ax=ax, label="Portfolio")
        bench_val.plot(ax=ax, label=benchmark)
        ax.set_title("Portfolio vs Benchmark")
        ax.legend()
        st.pyplot(fig)
    else:
        # Plot portfolio only
        fig, ax = plt.subplots()
        port_val.plot(ax=ax, title="Portfolio Value Over Time")
        st.pyplot(fig)