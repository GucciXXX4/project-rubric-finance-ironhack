"""
top100_pipeline.py
- Fetch ~50 NASDAQ tickers
- Download 1 year of monthly close prices (1 ticker per request, cached locally)
- Compute return metrics (CAGR, volatility, max drawdown)
- Rank and save top 10 tickers
"""

import os
import time
import requests
from bs4 import BeautifulSoup
import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
from typing import List, Tuple
from tqdm import tqdm  # progress bar

# Config 
DATA_DIR = "data/raw"
PROCESSED_DIR = "data/clean"
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(PROCESSED_DIR, exist_ok=True)

YEARS = 1  # lookback period (1 year)
END_DATE = datetime.today().date()
START_DATE = END_DATE - timedelta(days=365)
SLEEP_BETWEEN_TICKERS = 25  # seconds between each ticker
FORCE_REFRESH = False  # set True to force download and ignore cache

# Utilities 
def get_nasdaq_tickers(limit: int = 50) -> Tuple[List[str], dict]:
    """Scrape NASDAQ-100 tickers from Wikipedia and return only the first `limit`."""
    url = "https://en.wikipedia.org/wiki/Nasdaq-100"
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/119.0.0.0 Safari/537.36"
        )
    }
    r = requests.get(url, headers=headers, timeout=20)
    r.raise_for_status()

    soup = BeautifulSoup(r.text, "lxml")
    table = soup.find("table", {"id": "constituents"}) or soup.find("table", {"class": "wikitable"})
    df = pd.read_html(str(table))[0]

    tickers = df['Ticker'].astype(str).str.replace('.', '-', regex=False).tolist()[:limit]
    sectors = {row['Ticker']: row.get('GICS Sector', 'Unknown') for _, row in df.iterrows()}
    return tickers, sectors


def fetch_monthly_prices(tickers: List[str], start: str, end: str) -> pd.DataFrame:
    """Download monthly close prices for each ticker individually with 25s delay and caching."""
    all_adj = pd.DataFrame()

    for ticker in tqdm(tickers, desc="Fetching monthly data"):
        file_path = os.path.join(DATA_DIR, f"{ticker}.csv")

        #Use cache if available
        if os.path.exists(file_path) and not FORCE_REFRESH:
            try:
                monthly_close = pd.read_csv(file_path, index_col=0, parse_dates=True)['Close']
                all_adj = pd.concat([all_adj, monthly_close.rename(ticker)], axis=1)
                continue
            except Exception:
                print(f"Cached file for {ticker} is corrupted, refetching...")

        #Download from yfinance
        try:
            data = yf.Ticker(ticker).history(start=start, end=end)
            if data.empty:
                print(f"No data for {ticker}, skipping.")
                continue

            # Resample to month-end closing price
            monthly_close = data['Close'].resample('ME').last()

            # Save to cache
            monthly_close.to_csv(file_path)

            # Add to combined DataFrame
            all_adj = pd.concat([all_adj, monthly_close.rename(ticker)], axis=1)
        except Exception as e:
            print(f"Error fetching {ticker}: {e}")

        #Sleep to avoid rate limit 
        time.sleep(SLEEP_BETWEEN_TICKERS)

    return all_adj

# Metrics 
def compute_metrics(adj: pd.Series, periods_per_year=12, years=YEARS) -> dict:
    """Compute return metrics (total_return, CAGR, volatility, max drawdown)."""
    adj = adj.dropna()
    if adj.empty:
        return {'total_return': np.nan, 'cagr': np.nan, 'ann_vol': np.nan, 'max_drawdown': np.nan}

    start_price = adj.iloc[0]
    end_price = adj.iloc[-1]
    total_return = (end_price / start_price) - 1.0
    cagr = (end_price / start_price) ** (1.0 / years) - 1.0

    monthly_ret = adj.pct_change().dropna()
    ann_vol = monthly_ret.std() * np.sqrt(periods_per_year)

    cum_max = adj.cummax()
    drawdown = (adj - cum_max) / cum_max
    max_dd = drawdown.min()

    return {'total_return': total_return, 'cagr': cagr, 'ann_vol': ann_vol, 'max_drawdown': max_dd}


#Pipeline 
def build_top_n_universe(n_top=10, start_date=None, end_date=None) -> pd.DataFrame:
    """Main pipeline: get tickers, fetch prices, compute metrics, return top n."""
    tickers, sectors = get_nasdaq_tickers(limit=50)

    if start_date is None:
        start_date = START_DATE.strftime("%Y-%m-%d")
    if end_date is None:
        end_date = END_DATE.strftime("%Y-%m-%d")

    print(f"\n Downloading 1 year of monthly close prices for {len(tickers)} tickers ...")
    adj_df = fetch_monthly_prices(tickers, start_date, end_date)
    print("Download complete. Computing metrics...")

    rows = []
    for ticker in adj_df.columns:
        series = adj_df[ticker].dropna()
        if series.shape[0] < 3:
            continue
        metrics = compute_metrics(series, years=YEARS)
        metrics['ticker'] = ticker
        metrics['sector'] = sectors.get(ticker, np.nan)
        rows.append(metrics)

    metrics_df = pd.DataFrame(rows).dropna(subset=['cagr'])
    metrics_df = metrics_df.sort_values(by='cagr', ascending=False).reset_index(drop=True)
    topn = metrics_df.head(n_top)

    output_path = os.path.join(PROCESSED_DIR, f"top_{n_top}_nasdaq1y_monthly.csv")
    topn.to_csv(output_path, index=False)
    print(f"\nTop {n_top} saved to {output_path}")
    return topn, adj_df, metrics_df


#Run 
if __name__ == "__main__":
    top10, adj_df_all, metrics_all = build_top_n_universe(n_top=10)
    print("\nTop 10 NASDAQ Stocks (1-Year Monthly CAGR):")
    print(top10.head(10))
