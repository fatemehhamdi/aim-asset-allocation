"""Download and validate the daily price panel for AIM Task 2."""

from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import pandas_market_calendars as market_calendars
import yfinance as yf


TICKERS = ("ACWI", "IEF", "GLD")
START = "2010-01-01"
END_EXCLUSIVE = "2026-01-01"
OUTPUT = Path(__file__).resolve().parent / "data" / "prices_daily.csv"
PRICE_COLUMNS = {"Close": "close", "Adj Close": "adj_close"}


def download_prices():
    quotes = yf.download(
        list(TICKERS),
        start=START,
        end=END_EXCLUSIVE,
        interval="1d",
        group_by="ticker",
        auto_adjust=False,
        ignore_tz=True,
        keepna=True,
        multi_level_index=True,
        progress=False,
        threads=False,
        timeout=30,
    )
    if quotes.empty:
        raise ValueError("Yahoo Finance returned no prices.")
    if quotes.index.has_duplicates:
        raise ValueError("Yahoo Finance returned duplicate trading dates.")

    frames = []
    available_tickers = quotes.columns.get_level_values("Ticker")
    for ticker in TICKERS:
        if ticker not in available_tickers:
            raise ValueError(f"{ticker}: no data returned.")
        prices = quotes.xs(ticker, axis=1, level="Ticker")
        missing_columns = PRICE_COLUMNS.keys() - set(prices.columns)
        if missing_columns:
            raise ValueError(f"{ticker}: missing columns {sorted(missing_columns)}.")
        prices = prices[list(PRICE_COLUMNS)].rename(columns=PRICE_COLUMNS)
        prices = prices.dropna(how="all")
        if prices.empty or prices.isna().all().any():
            raise ValueError(f"{ticker}: no usable Close or Adj Close series.")
        nonmissing = prices.stack().dropna()
        if not (nonmissing.gt(0) & nonmissing.lt(float("inf"))).all():
            raise ValueError(f"{ticker}: a price is nonpositive or nonfinite.")
        prices.index = pd.DatetimeIndex(prices.index).normalize().rename("date")
        prices.insert(0, "ticker", ticker)
        prices["currency"] = "USD"
        frames.append(prices.reset_index())

    panel = pd.concat(frames, ignore_index=True).sort_values(["date", "ticker"])
    if panel.duplicated(["date", "ticker"]).any():
        raise ValueError("The panel contains duplicate date/ticker pairs.")
    return panel


def report_coverage(panel, expected):
    common = expected
    print(f"Expected U.S. equity trading sessions: {len(expected):,}")

    for ticker, rows in panel.groupby("ticker"):
        observed = pd.DatetimeIndex(rows["date"])
        missing = expected.difference(observed)
        unexpected = observed.difference(expected)
        missing_close = rows.loc[rows["close"].isna(), "date"]
        missing_adjusted = rows.loc[rows["adj_close"].isna(), "date"]
        usable = observed[rows[["close", "adj_close"]].notna().all(axis=1)]
        common = common.intersection(usable)
        print(f"{ticker}: {observed.min():%Y-%m-%d} to {observed.max():%Y-%m-%d}, {len(rows):,} rows")
        for label, days in (
            ("missing sessions", missing),
            ("unexpected dates", unexpected),
            ("missing Close", missing_close),
            ("missing Adj Close", missing_adjusted),
        ):
            dates = ", ".join(day.strftime("%Y-%m-%d") for day in days)
            print(f"  {label}: {len(days):,}" + (f" ({dates})" if dates else ""))

    if common.empty:
        raise ValueError("There are no trading dates with both prices for every ticker.")
    print(f"Common complete range: {common.min():%Y-%m-%d} to {common.max():%Y-%m-%d}")
    print(f"Common complete sessions: {len(common):,} of {len(expected):,}")


def add_daily_returns(panel, sessions):
    previous_session = pd.Series(sessions, index=sessions).shift()
    previous = panel.groupby("ticker", sort=False)[["date", "adj_close"]].shift()
    consecutive = previous["date"].eq(panel["date"].map(previous_session))
    returns = panel["adj_close"].div(previous["adj_close"]).sub(1)
    return panel.assign(return_1d=returns.where(consecutive))


def main():
    panel = download_prices()
    last_requested_day = date.fromisoformat(END_EXCLUSIVE) - timedelta(days=1)
    calendar = market_calendars.get_calendar("NYSE")
    sessions = calendar.valid_days(START, last_requested_day, tz=None)
    report_coverage(panel, sessions)
    panel = add_daily_returns(panel, sessions)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    panel.to_csv(OUTPUT, index=False, date_format="%Y-%m-%d")
    print(f"Saved {len(panel):,} rows to {OUTPUT}")


if __name__ == "__main__":
    main()
