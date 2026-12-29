# AIM Task 2 — Daily multi-asset dataset

This dataset supports research on global asset allocation. It covers ACWI (global equities), IEF (7–10 year U.S. Treasury bonds) and GLD (gold). Yahoo Finance supplies the portfolio data.

## Verified coverage

The download checked on **2026-12-29** covers **2010-01-04 through 2026-12-28**. January 4 was the first NYSE session in the requested window starting January 1, 2010.

| Metric | Verified count |
| --- | ---: |
| Trading sessions per ticker | 4,272 |
| Price rows across all three tickers | 12,816 |
| Daily returns | 12,813 |
| Blank returns on the first session | 3 |
| Missing or unexpected sessions | 0 |
| Duplicate date/ticker pairs | 0 |
| Missing or invalid prices | 0 |

These counts describe the fixed window below. The default end date moves forward each day.

## How the dataset is built

![Yahoo Finance daily price workflow](docs/data-pipeline.svg)

[View the Mermaid source](docs/data-pipeline.mmd)

## Data structure

The long-format CSV has one row per ticker per U.S. trading session. The key is `(date, ticker)`.

| Column | Definition |
| --- | --- |
| `date` | U.S. trading-session date in ISO format (`YYYY-MM-DD`). |
| `ticker` | `ACWI`, `IEF` or `GLD`. |
| `close` | Closing price reported by Yahoo Finance, adjusted for splits. |
| `adj_close` | Closing price adjusted for splits and distributions. |
| `currency` | Quote currency (`USD`). Prices are nominal and exclude inflation adjustments. |
| `return_1d` | Current adjusted close divided by the previous session's adjusted close, minus 1. A value of `0.01` represents 1%. |

The first return for each ticker is blank. Friday and the following Monday count as consecutive sessions when the market is open on both days.

## Run locally

Run these commands from the repository root with Python 3.12.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python download_data.py
```

The default window starts on 2010-01-01 and runs through yesterday in New York. Both command-line boundaries are inclusive. [yfinance](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html) receives the following day as its exclusive end. The NYSE calendar determines the last expected trading session.

To repeat the verified date range, run the command below. Save a copy of the CSV before rerunning if you need the exact original values. In a repeat download, closing prices matched exactly, but some adjusted closes for ACWI and IEF differed by less than $0.00011. These differences also affect the calculated returns.

```sh
python download_data.py --start 2010-01-01 --end 2026-12-28
```

To include more of 2008, try `python download_data.py --start 2008-04-01`. ACWI launched on 2008-03-26.

## Data quality

The script checks for one row per ticker per NYSE session, unique keys and positive, finite prices. It computes returns from consecutive adjusted closes for each ticker and rejects missing or non-finite returns after the first session.

A successful run replaces `data/prices_daily.csv` with the selected date range. If the download, validation or CSV write fails, the previous file stays intact. The generated CSV is excluded from Git.
