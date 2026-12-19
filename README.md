# AIM Task 2 — Daily multi-asset dataset

The dataset contains daily USD prices and returns for ACWI (global equities), IEF (7–10 year U.S. Treasury bonds), and GLD (gold). It supports the asset allocation project described in Task 1.

## Data structure

The output is a long-format CSV with one row per ticker per U.S. trading session. The key is `(date, ticker)`.

| Column | Definition |
| --- | --- |
| `date` | U.S. trading-session date in ISO format (`YYYY-MM-DD`). |
| `ticker` | `ACWI`, `IEF`, or `GLD`. |
| `close` | Closing price reported by Yahoo Finance. |
| `adj_close` | Yahoo Finance closing price adjusted for splits and distributions. |
| `currency` | Quote currency (`USD`). |
| `return_1d` | Current adjusted close divided by the previous session's adjusted close, minus 1. Stored as a decimal, so `0.01` represents 1%. |

The first session for each ticker has a blank return. The script also leaves the return blank if either adjusted close is missing or if the previous price is from an earlier trading session.

## Reproduce the dataset

Run these commands from the repository root with Python 3.12. The script retrieves Yahoo Finance data through [yfinance](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html).

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python download_data.py
```

The script writes `data/prices_daily.csv` locally. The repository publishes the downloader and schema. The generated market data is excluded from Git.

## Coverage check

The request covers January 2010 through December 2025. The common trading range is 2010-01-04 through 2025-12-31. Each ticker has 4,024 observations, for 12,072 price rows in total. The initial download had zero missing NYSE trading sessions, duplicate keys, or missing adjusted closes. It produces 12,069 daily returns and three blanks at the start of the series.
