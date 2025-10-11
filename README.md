# 📈 Project Finance — Top 10 NASDAQ Stocks (1 Year Monthly Analysis)

## 📝 Introduction
This project analyzes the **top-performing NASDAQ stocks** over the last 12 months based on **monthly closing prices**.  
It demonstrates the use of:
- 🐍 **Python & Pandas** for data wrangling and analysis  
- 🌐 **Web scraping** to build a stock universe  
- 💾 **Automated pipelines** to collect & clean data  
- 📊 **Exploratory Data Analysis** to generate insights for investment decisions

We act as a **data team inside an investment firm**, tasked with identifying **potential investment opportunities** to present to investors.

---

## 🧰 Data Sources
We used **two main data sources** for this project:
1. **NASDAQ-100 tickers** — scraped from [Wikipedia](https://en.wikipedia.org/wiki/Nasdaq-100)  
2. **Historical stock price data** — collected via [Yahoo Finance](https://finance.yahoo.com/) using the `yfinance` Python library.

The dataset includes **monthly closing prices** for approximately **50 NASDAQ tickers**, spanning the **last 1 year**.

---

## ❓ Hypotheses / Questions
The project was guided by these main questions:

### Market Performance
- Which NASDAQ stocks achieved the **highest total return** over the past 12 months?
- Which **sectors** contributed the most to performance?

### Risk & Correlation
- What are the **volatility** and **max drawdown** levels of top performers?
- Are top stocks **highly correlated**, or can they offer **diversification**?

### Investor Narrative
- Can we identify **clusters of stocks** for concentrated strategies?  
- How can we present these insights to attract investors?

---

## 🧹 Methodology

### 1. Data Collection
- Scraped **NASDAQ-100 tickers** from Wikipedia.
- Used `yfinance` to download **monthly close prices** (1 year).
- Implemented rate limiting (25s between requests) to avoid Yahoo API throttling.
- Saved all raw CSVs into `data/raw`.

### 2. Data Wrangling & Cleaning
- Combined all CSVs into a **wide DataFrame**.
- Melted the data to **long format** for analysis.
- Added **sector mapping** to each ticker.
- Cleaned missing values and ensured consistent date indexing.

### 3. Analysis
- Computed:
  - **Total return** (1 year)
  - **Rolling 3-month volatility**
  - **Max drawdown**
  - **Top 10 tickers** by total return
- Sector performance averages.
- Correlation heatmap among top 10 stocks.

### 4. Presentation
- Created **02_presentation.ipynb**, an automated notebook with clean visuals and investor-focused storytelling.
- Designed visuals: bar charts, sector breakdown, heatmap.

---

## 📊 Key Insights

- **Technology & Communication sectors dominate** the top 10 performing tickers.  
- Some tickers show **>50% total return**, significantly outperforming the market.  
- Correlation analysis shows **clusters**, suggesting both concentrated bets and diversification plays.  
- Rolling volatility and max drawdown help contextualize **risk vs return**.

---

## 🧭 Project Structure

project-finance/
├── data/
│ ├── raw/ # Individual ticker CSVs
│ └── clean/ # Enriched long dataset (enriched_prices_long_1y.csv)
├── notebooks/
│ ├── 01_exploration.ipynb # Data wrangling & analysis
│ └── 02_presentation.ipynb # Automated presentation
├── src/
│ ├── top100_pipeline.py # Data collection & pipeline
│ └── utils.py # Helper functions (optional)
├── README.md # 📄 Project documentation
└── environment.yml # Conda environment file


---

## 🛠️ How to Run the Project

### 1. Create the Environment
```bash
conda env create -f environment.yml
conda activate Project_one

2. python src/top100_pipeline.py
This downloads data and saves raw CSV files into data/raw.

3. Run the Exploration Notebook
Open notebooks/01_exploration.ipynb and run all cells to:
Clean data
Generate enriched dataset
Compute metrics

4. Run the Presentation Notebook
Open notebooks/02_presentation.ipynb and run all cells to generate:
Top 10 visuals
Sector charts
Correlation heatmap



🧠 Further Questions

How stable are these top performers over longer horizons (3Y / 5Y)?

Could we apply factor models or clustering to segment tickers more intelligently?

How would the portfolio perform vs NASDAQ benchmark?



👤 Author

Dimitris Gkoutzouvelidis
IronHack Data Analytics Bootcamp



📎 License
This project uses public financial data. Please review and respect [Yahoo Finance Terms of Use](https://legal.yahoo.com/us/en/yahoo/terms/product-atos/yahoo-finance/index.html) and Wikipedia's scraping policies.  
Full license text is available in the [LICENSE](LICENSE) file.
