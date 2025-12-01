import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
 
# ------------------------------
# App Title
# ------------------------------
st.title("📊 Gold-Denominated Turkish Stocks")

# ------------------------------
# User Input
# ------------------------------
ticker = st.text_input("Enter Borsa Istanbul stock ticker (e.g., SAHOL.IS):", "SAHOL.IS")
ticker_gold = "IAU"
ticker_xrate = "TRY=X"
period = "6y"

if st.button("Run Analysis"):
    # ------------------------------
    # Download Data
    # ------------------------------
    df = yf.download([ticker, ticker_gold, ticker_xrate], period=period, group_by="ticker")
    df = df.dropna()

    close_stock = df[ticker]["Close"]
    close_gold = df[ticker_gold]["Close"]
    close_xrate = df[ticker_xrate]["Close"]

    data = pd.DataFrame({
        "Stock": close_stock,
        "Gold": close_gold
    }).dropna()

    data["Gold"] = (close_xrate * data["Gold"])
    data["Gold"] = data["Gold"] / data["Gold"].iloc[0]
    data["Stock"] = data["Stock"] / data["Stock"].iloc[0]

    # Gold-denominated stock price
    data["Ratio"] = data["Stock"] / data["Gold"]

    # Moving averages
    data["MA9"] = data["Ratio"].rolling(4).mean()
    data["MA50"] = data["Ratio"].rolling(50).mean()

    # Bollinger Bands
    data["BB_Mid"] = data["Ratio"].rolling(20).mean()
    data["BB_Upper"] = data["BB_Mid"] + 2 * data["Ratio"].rolling(20).std()
    data["BB_Lower"] = data["BB_Mid"] - 2 * data["Ratio"].rolling(20).std()

    # RSI
    def compute_rsi(series, period=22):
        delta = series.diff()
        gain = delta.where(delta > 0, 0.0)
        loss = -delta.where(delta < 0, 0.0)
        avg_gain = gain.rolling(window=period).mean()
        avg_loss = loss.rolling(window=period).mean()
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    data["RSI"] = compute_rsi(data["Ratio"], 50)

    # Z-Score
    window = 60
    mean = data["Ratio"].rolling(window).mean()
    std = data["Ratio"].rolling(window).std()
    data["ZScore"] = (data["Ratio"] - mean) / std

    # ------------------------------
    # Plotting
    # ------------------------------
    fig, axes = plt.subplots(3, 1, figsize=(16, 14), sharex=True)

    # 1. Ratio plot
    overall_avg = data["Ratio"].mean()
    axes[0].plot(data.index, data["Ratio"], label=ticker + "/ Gold", color="blue")
    axes[0].plot(data.index, data["MA9"], label="MA 9d", color="orange", linestyle="--")
    axes[0].plot(data.index, data["MA50"], label="MA 50d", color="magenta", linestyle="--")
    axes[0].fill_between(data.index, data["BB_Upper"], data["BB_Lower"], color="gray", alpha=0.2, label="Bollinger Bands")
    axes[0].axhline(overall_avg, color="black", linestyle="--", label=f"Overall Avg ({overall_avg:.2f})")
    axes[0].set_title("Gold-Denominated " + ticker)
    axes[0].legend()
    axes[0].grid(axis='y', linestyle='--', alpha=0.5)

    # 2. RSI
    axes[1].plot(data.index, data["RSI"], label="RSI (50)", color="purple")
    axes[1].axhline(30, color="green", linestyle="--", label="Buy Level (30)")
    axes[1].axhline(70, color="red", linestyle="--", label="Sell Level (70)")
    axes[1].set_title("RSI")
    axes[1].legend()

    # 3. Z-Score
    axes[2].plot(data.index, data["ZScore"], label="Z-Score (60d)", color="black")
    axes[2].axhline(-2, color="green", linestyle="--", label="Standard -2")
    axes[2].axhline(2, color="red", linestyle="--", label="Standard +2")
    axes[2].set_title("Z-Score")
    axes[2].legend()

    date_formatter = mdates.ConciseDateFormatter(mdates.AutoDateLocator())
    for ax in axes:
        ax.xaxis.set_major_formatter(date_formatter)
        ax.tick_params(axis='x', rotation=45, labelbottom=True)

    st.pyplot(fig)
