"""Download and validate daily Yahoo Finance prices and returns."""

import argparse
from datetime import date, datetime, timedelta
from pathlib import Path
from tempfile import NamedTemporaryFile
from zoneinfo import ZoneInfo

import pandas as pd

TICKERS = ("ACWI", "IEF", "GLD")
START = date(2010, 1, 1)
OUTPUT = Path(__file__).resolve().parent / "data" / "prices_daily.csv"
KEY = ["date", "ticker"]
YAHOO = {"Close": "close", "Adj Close": "adj_close"}
COLUMNS = KEY + ["close", "adj_close", "currency", "return_1d"]


def download_yahoo(start, end):
    import yfinance as yf

    quotes = yf.download(
        list(TICKERS), start=start.isoformat(), end=(end + timedelta(days=1)).isoformat(),
        interval="1d", group_by="ticker", auto_adjust=False,
        ignore_tz=True, keepna=True, multi_level_index=True, progress=False,
        threads=False, timeout=30,
    )
    if quotes.empty:
        raise ValueError("Yahoo Finance returned no prices.")
    frames = []
    for ticker in TICKERS:
        if ticker not in quotes.columns.get_level_values("Ticker"):
            raise ValueError(f"{ticker}: missing Yahoo Finance data.")
        prices = quotes.xs(ticker, axis=1, level="Ticker")
        missing = YAHOO.keys() - set(prices.columns)
        if missing:
            raise ValueError(f"{ticker}: missing columns {sorted(missing)}.")
        prices = prices[list(YAHOO)].rename(columns=YAHOO)
        prices.columns.name = None
        prices.index = pd.DatetimeIndex(prices.index).normalize().rename("date")
        frames.append(prices.reset_index().assign(ticker=ticker))
    return pd.concat(frames, ignore_index=True)


def add_daily_returns(panel, sessions):
    panel = panel.sort_values(KEY)
    previous_session = pd.Series(sessions, index=sessions).shift()
    previous = panel.groupby("ticker", sort=False)[["date", "adj_close"]].shift()
    consecutive = previous["date"].eq(panel["date"].map(previous_session))
    returns = panel["adj_close"].div(previous["adj_close"]).sub(1)
    return panel.assign(return_1d=returns.where(consecutive))


def build_panel(panel, sessions):
    if sessions.empty or panel.empty:
        raise ValueError("No trading sessions or prices.")
    if panel.duplicated(KEY).any():
        raise ValueError("Duplicate date/ticker keys.")
    expected = pd.MultiIndex.from_product([sessions, TICKERS], names=KEY)
    observed = pd.MultiIndex.from_frame(panel[KEY])
    missing = expected.difference(observed)
    extra = observed.difference(expected)
    if len(missing) or len(extra):
        raise ValueError(f"Session mismatch: {len(missing)} missing, {len(extra)} unexpected. "
                         f"Examples: {list(missing[:3]) + list(extra[:3])}")
    panel = panel.copy()
    for field in YAHOO.values():
        values = pd.to_numeric(panel[field], errors="coerce")
        invalid = values.isna() | values.le(0) | values.ge(float("inf"))
        if invalid.any():
            rows = panel.loc[invalid, KEY].head(3).to_dict("records")
            raise ValueError(f"Invalid {field} in {invalid.sum()} rows. Examples: {rows}")
        panel[field] = values
    result = add_daily_returns(panel, sessions).assign(currency="USD")[COLUMNS]
    returns = result.loc[result["date"] != sessions[0], "return_1d"]
    if returns.isna().any() or returns.abs().eq(float("inf")).any():
        raise ValueError("Missing or non-finite return after the first session.")
    return result


def save_prices(panel, sessions, output=OUTPUT):
    result = build_panel(panel, sessions)
    output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=output.parent, delete=False) as tmp:
        path = Path(tmp.name)
    try:
        result.to_csv(path, index=False, date_format="%Y-%m-%d")
        path.replace(output)
    finally:
        path.unlink(missing_ok=True)
    valid = result["return_1d"].count()
    print(f"Saved {len(result):,} rows to {output}")
    print(f"{len(sessions):,} sessions per ticker, {valid:,} daily returns, "
          f"{len(result) - valid} initial blanks.")


def main():
    yesterday = datetime.now(ZoneInfo("America/New_York")).date() - timedelta(days=1)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", type=date.fromisoformat, default=START,
                        help="Inclusive start date (YYYY-MM-DD), default %(default)s")
    parser.add_argument("--end", type=date.fromisoformat, default=yesterday,
                        help="Inclusive end date, default yesterday in New York")
    args = parser.parse_args()
    if not args.start <= args.end <= yesterday:
        parser.error("Use start <= end <= yesterday in New York.")
    if args.start < date(2008, 3, 26):
        parser.error("ACWI launched on 2008-03-26. Choose a later common history.")
    import pandas_market_calendars as market_calendars

    calendar = market_calendars.get_calendar("NYSE")
    sessions = calendar.valid_days(args.start, args.end, tz=None)
    if sessions.empty:
        parser.error("No trading sessions in this range.")
    print(f"Checking {sessions[0]:%Y-%m-%d} through {sessions[-1]:%Y-%m-%d}")
    save_prices(download_yahoo(args.start, args.end), sessions)


if __name__ == "__main__":
    main()
