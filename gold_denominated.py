import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ------------------------------
# Parameters
# ------------------------------
ticker = "SAHOL.IS"   # Borsa Istanbul 100 Index
ticker_gold = "IAU"   # Gold ETF
# ticker_silver = "SLV" # silver ETF
period = "6y"
ticker_xrate = "TRY=X"
# ------------------------------
# Download Data
# ------------------------------
df = yf.download([ticker, ticker_gold,ticker_xrate], period=period, group_by="ticker")
df = df.dropna()
print(df.tail())
# Extract closes
close_stock = df[ticker]["Close"]
close_gold = df[ticker_gold]["Close"]
close_xrate = df[ticker_xrate]["Close"]
# close_silver = df[ticker_silver]["Close"]

# Drop NaNs
data = pd.DataFrame({
    "Stock": close_stock,
    "Gold": close_gold
    # "Silver":close_silver
}).dropna()
data["Gold"] = (close_xrate*data["Gold"])
data["Gold"] = data["Gold"] /data["Gold"].iloc[0]
data["Stock"]= data["Stock"]/data["Stock"].iloc[0]
# data["Silver"]= data["Silver"]/data["Silver"].iloc[0]
# Gold-denominated stock price
data["Ratio"] = data["Stock"] / data["Gold"]
# data["Ratio2"] = data["Stock"] / data["Silver"]
# Plot the ratio
# plt.figure(figsize=(14,6))
# plt.plot(data.index, data["Ratio2"], label="XU100 / Silver", color="blue")
# plt.title("Gold-Denominated-Like Ratio: XU100 / Silver")
# plt.xlabel("Date")
# plt.ylabel("Ratio")
# plt.grid(True)
# plt.legend()
# plt.xticks(rotation=45)
# plt.tight_layout()
# plt.show()

# ------------------------------
# Moving Averages on Ratio
# ------------------------------
data["MA9"] = data["Ratio"].rolling(4).mean()
data["MA50"] = data["Ratio"].rolling(50).mean()

# ------------------------------
# Bollinger Bands (20-day)
# ------------------------------
data["BB_Mid"] = data["Ratio"].rolling(20).mean()
data["BB_Upper"] = data["BB_Mid"] + 2 * data["Ratio"].rolling(20).std()
data["BB_Lower"] = data["BB_Mid"] - 2 * data["Ratio"].rolling(20).std()

# ------------------------------
# Overall average line
# ------------------------------
overall_avg = data["Ratio"].mean()

# ------------------------------
# RSI Calculation
# ------------------------------
def compute_rsi(series, period=22):
    delta = series.diff()
    gain = delta.where(delta > 0, 0.0)
    loss = -delta.where(delta < 0, 0.0)

    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()

    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

data["RSI"] = compute_rsi(data["Ratio"],50)

# ------------------------------
# Find extreme RSI points
# ------------------------------
lowest20_rsi = data.nsmallest(14, "RSI")
highest20_rsi = data.nlargest(14, "RSI")

# ------------------------------
# Z-Score Calculation
# ------------------------------
window = 60
mean = data["Ratio"].rolling(window).mean()
std = data["Ratio"].rolling(window).std()
data["ZScore"] = (data["Ratio"] - mean) / std

# # ------------------------------
# # Plotting
# # ------------------------------
# fig, axes = plt.subplots(3, 1, figsize=(14, 14), sharex=True)

# # 1. Ratio plot + moving averages + Bollinger Bands + overall average + buy/sell markers
# axes[0].plot(data.index, data["Ratio"], label="XU100 / Gold", color="blue")
# axes[0].plot(data.index, data["MA9"], label="MA 9d", color="orange", linestyle="--")
# axes[0].plot(data.index, data["MA50"], label="MA 50d", color="magenta", linestyle="--")

# # Bollinger Bands shaded
# axes[0].fill_between(data.index, data["BB_Upper"], data["BB_Lower"], color="gray", alpha=0.2, label="Bollinger Bands")

# # Overall average horizontal line
# axes[0].axhline(overall_avg, color="black", linestyle="--", label=f"Overall Avg ({overall_avg:.2f})")

# # RSI-based buy/sell markers
# axes[0].scatter(lowest20_rsi.index, lowest20_rsi["Ratio"], marker="^", color="green", s=100, label="Buy (RSI Low)")
# axes[0].scatter(highest20_rsi.index, highest20_rsi["Ratio"], marker="v", color="red", s=100, label="Sell (RSI High)")

# axes[0].set_title("Gold-Denominated BIST 100 (XU100 / IAU) with Bollinger Bands & RSI Buy/Sell")
# axes[0].legend()

# # 2. RSI plot
# axes[1].plot(data.index, data["RSI"], label="RSI (14)", color="purple")
# axes[1].axhline(30, color="green", linestyle="--", label="Buy Level (30)")
# axes[1].axhline(70, color="red", linestyle="--", label="Sell Level (70)")
# axes[1].set_title("RSI on XU100/Gold")
# axes[1].legend()

# # 3. Z-Score plot
# axes[2].plot(data.index, data["ZScore"], label="Z-Score (60d)", color="black")
# axes[2].axhline(-2, color="green", linestyle="--", label="Standard -2")
# axes[2].axhline(2, color="red", linestyle="--", label="Standard +2")
# axes[2].set_title("Z-Score on XU100/Gold")
# axes[2].legend()

# plt.tight_layout()
# plt.show()







import matplotlib.dates as mdates
# ------------------------------
# Plotting
# ------------------------------
fig, axes = plt.subplots(3, 1, figsize=(16, 14), sharex=True)

# 1. Ratio plot + moving averages + Bollinger Bands + overall average + buy/sell markers
axes[0].plot(data.index, data["Ratio"], label= ticker + "/ Gold", color="blue")
axes[0].plot(data.index, data["MA9"], label="MA 9d", color="orange", linestyle="--")
axes[0].plot(data.index, data["MA50"], label="MA 50d", color="magenta", linestyle="--")
axes[0].fill_between(data.index, data["BB_Upper"], data["BB_Lower"], color="gray", alpha=0.2, label="Bollinger Bands")
axes[0].axhline(overall_avg, color="black", linestyle="--", label=f"Overall Avg ({overall_avg:.2f})")
axes[0].scatter(lowest20_rsi.index, lowest20_rsi["Ratio"], marker="^", color="green", s=100, label="Buy (RSI Low)")
axes[0].scatter(highest20_rsi.index, highest20_rsi["Ratio"], marker="v", color="red", s=100, label="Sell (RSI High)")
axes[0].set_title("Gold-Denominated " + ticker + "(" + ticker +"/ IAU) with Bollinger Bands & RSI Buy/Sell")
axes[0].legend()
axes[0].grid(axis='y', linestyle='--', alpha=0.5)

# Add twin y-axis to show labels on both sides
axes0_right = axes[0].twinx()
axes0_right.set_yticks(axes[0].get_yticks())
axes0_right.set_ylim(axes[0].get_ylim())

# 2. RSI plot
axes[1].plot(data.index, data["RSI"], label="RSI (14)", color="purple")
axes[1].axhline(30, color="green", linestyle="--", label="Buy Level (30)")
axes[1].axhline(70, color="red", linestyle="--", label="Sell Level (70)")
axes[1].set_title("RSI on " + ticker + "/Gold")
axes[1].legend()

# Twin y-axis for RSI
axes1_right = axes[1].twinx()
axes1_right.set_yticks(axes[1].get_yticks())
axes1_right.set_ylim(axes[1].get_ylim())

# 3. Z-Score plot
axes[2].plot(data.index, data["ZScore"], label="Z-Score (60d)", color="black")
axes[2].axhline(-2, color="green", linestyle="--", label="Standard -2")
axes[2].axhline(2, color="red", linestyle="--", label="Standard +2")
axes[2].set_title("Z-Score")
axes[2].legend()

# Twin y-axis for Z-score
axes2_right = axes[2].twinx()
axes2_right.set_yticks(axes[2].get_yticks())
axes2_right.set_ylim(axes[2].get_ylim())

# ------------------------------
# Apply date formatting to all subplots
# ------------------------------
date_formatter = mdates.ConciseDateFormatter(mdates.AutoDateLocator())
for ax in axes:
    ax.xaxis.set_major_formatter(date_formatter)
    ax.tick_params(axis='x', rotation=45, labelbottom=True)

plt.tight_layout()
plt.show()
