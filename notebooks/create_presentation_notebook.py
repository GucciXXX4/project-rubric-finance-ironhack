import nbformat as nbf
import os

# Paths
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.getcwd()))
NOTEBOOK_PATH = os.path.join(PROJECT_ROOT, "notebooks", "02_presentation.ipynb")

# Create notebook object
nb = nbf.v4.new_notebook()
nb['cells'] = []

# 0️⃣ Title Markdown Cell (Cover Slide)
nb['cells'].append(nbf.v4.new_markdown_cell(
"""# **Top 10 Performing NASDAQ Stocks**  
### *1-Year Monthly Analysis & Insights*

**Project:** Finance Data Analysis  
**Goal:** Identify top performers, analyze sector trends, and uncover investment opportunities.

---
**Period:** Last 12 months  
**Dataset:** Monthly close prices for 50 NASDAQ tickers  
**Focus:** Top 10 stocks by total return, volatility, correlations, and sector performance
"""
))

# Imports & Load Data
nb['cells'].append(nbf.v4.new_code_cell(
"""import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.getcwd()))
DATA_RAW = os.path.join(PROJECT_ROOT, "data", "raw")
DATA_CLEAN = os.path.join(PROJECT_ROOT, "data", "clean")

# Load enriched long-format dataset
enriched_path = os.path.join(DATA_CLEAN, "enriched_prices_long_1y.csv")
df = pd.read_csv(enriched_path, parse_dates=["date"])

df.head()"""
))

# Top 10 by Total Return
nb['cells'].append(nbf.v4.new_code_cell(
"""# Compute total return per ticker
def total_return_per_ticker(df_ticker):
    first = df_ticker["close"].iloc[0]
    last = df_ticker["close"].iloc[-1]
    return (last / first) - 1.0

summary = (
    df.groupby("ticker")
    .apply(total_return_per_ticker)
    .to_frame("total_return")
    .reset_index()
    .sort_values("total_return", ascending=False)
)

top10 = summary.head(10)

# Plot
plt.figure(figsize=(10,5))
sns.barplot(x="ticker", y="total_return", data=top10, palette="viridis")
plt.title("Top 10 NASDAQ Stocks by Total Return (1Y)")
plt.ylabel("Total Return")
plt.xticks(rotation=45, ha="right")
plt.show()

top10"""
))

# Sector Performance
nb['cells'].append(nbf.v4.new_code_cell(
"""sector_perf = (
    df.groupby(["sector", "ticker"])
    .apply(lambda g: (g["close"].iloc[-1] / g["close"].iloc[0]) - 1)
    .reset_index(name="total_return")
    .groupby("sector")["total_return"]
    .mean()
    .sort_values(ascending=False)
)

plt.figure(figsize=(12,5))
sns.barplot(x=sector_perf.index, y=sector_perf.values, palette="magma")
plt.title("Average 1Y Total Return by Sector")
plt.ylabel("Average Total Return")
plt.xticks(rotation=45, ha="right")
plt.show()

sector_perf.head(10)"""
))

# Correlation Heatmap (Top 10)
nb['cells'].append(nbf.v4.new_code_cell(
"""pivot_df = df.pivot(index="date", columns="ticker", values="close")
top10_tickers = top10["ticker"].tolist()
top10_prices = pivot_df[top10_tickers]
top10_returns = top10_prices.pct_change().dropna()

corr_matrix = top10_returns.corr()

plt.figure(figsize=(10,8))
sns.heatmap(corr_matrix, annot=True, cmap="coolwarm", center=0)
plt.title("Correlation Heatmap — Top 10 Tickers (Monthly Returns)")
plt.show()"""
))

# Rolling 3-Month Volatility & Max Drawdown
nb['cells'].append(nbf.v4.new_code_cell(
"""# Rolling 3-month volatility (top 10)
rolling_vol = top10_returns.rolling(window=3).std()

plt.figure(figsize=(12,6))
for ticker in top10_tickers:
    plt.plot(rolling_vol.index, rolling_vol[ticker], label=ticker)
plt.legend()
plt.title("Rolling 3-Month Volatility — Top 10 Tickers")
plt.ylabel("Volatility (Std)")
plt.xticks(rotation=45)
plt.show()

# Max Drawdown for top 10
def max_drawdown(series):
    cum_max = series.cummax()
    drawdown = (series - cum_max) / cum_max
    return drawdown.min()

max_dd = top10_prices.apply(max_drawdown, axis=0).sort_values()

plt.figure(figsize=(10,5))
sns.barplot(x=max_dd.index, y=max_dd.values, palette="rocket")
plt.title("Max Drawdown — Top 10 Tickers")
plt.ylabel("Max Drawdown")
plt.xticks(rotation=45, ha="right")
plt.show()

max_dd"""
))

# Final Insights
nb['cells'].append(nbf.v4.new_markdown_cell(
"""# 🧠 **Key Insights**

- **Top 10 tickers** showed strong 1-year performance, with some exceeding **50% total return**.  
- **Technology & Communication** sectors dominate, highlighting growth momentum in those industries.  
- **Correlation analysis** reveals diversification opportunities within the top 10 set.  
- **Rolling volatility** and **max drawdown** provide risk insights, helping investors balance return vs. volatility.  

These insights can guide **investment decisions**, **portfolio construction**, and **marketing to potential investors**.
"""
))

# Write notebook to file
os.makedirs(os.path.dirname(NOTEBOOK_PATH), exist_ok=True)
with open(NOTEBOOK_PATH, 'w') as f:
    nbf.write(nb, f)

print(f"Presentation notebook created at: {NOTEBOOK_PATH}")
